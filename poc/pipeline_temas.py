"""
PoC Projeto Integrador IV-B — Infomach
Plataforma de Inteligência Operacional: Descoberta de Temas Recorrentes

Pipeline PySpark (arquitetura medallion bronze -> silver -> gold) + Topic Modeling (LDA).
O MESMO script roda local (file://) e na AWS (s3://) — caminhos via argumentos.

Uso:
  spark-submit pipeline_temas.py <input_csv> <output_dir> [n_topics]

Saídas (Parquet + CSV) em <output_dir>/gold/:
  - tickets_silver         : base limpa a nível de apontamento
  - tickets_gold           : 1 linha por chamado (esforço, ciclo, tema dominante)
  - temas_resumo           : por tema -> termos, nº chamados, horas, equipe, urgência
  - tema_por_mes           : série temporal de cada tema
  - qualidade_dados        : métricas de qualidade encontradas
"""
import sys
import unicodedata

from pyspark.sql import SparkSession, functions as F, types as T
from pyspark.ml.feature import (
    RegexTokenizer, StopWordsRemover, CountVectorizer, IDF, CountVectorizerModel
)
from pyspark.ml.clustering import LDA


# ----------------------------------------------------------------------------- #
# Configuração de termos a ignorar (stopwords de domínio, além das do português)
# ----------------------------------------------------------------------------- #
DOMAIN_STOPWORDS = [
    "cliente", "clientes", "sistema", "sistemas", "favor", "solicito", "solicitacao",
    "solicitacoes", "referente", "ref", "sobre", "obs", "atencao", "prezados", "prezado",
    "bom", "dia", "boa", "tarde", "noite", "ola", "informacao", "informacoes", "verificar",
    "verificacao", "ticket", "chamado", "abertura", "abrir", "aberto", "para", "pra",
    "fazer", "feito", "realizar", "realizado", "necessario", "necessidade", "ainda",
    "agente", "agente_1", "infomach", "sr", "sra", "etc", "nao", "sim",
]


def strip_accents(col):
    """Remove acentos via translate aproximado (Spark não tem unicode normalize nativo)."""
    src = "áàâãäéèêëíìîïóòôõöúùûüçñ"
    dst = "aaaaaeeeeiiiiooooouuuucn"
    return F.translate(F.lower(col), src, dst)


def normalize_team(col):
    """Unifica equipes duplicadas por acento/grafia/&."""
    c = strip_accents(col)
    c = F.regexp_replace(c, r"\s*&\s*", " e ")
    c = F.regexp_replace(c, r"\b(de|da|do|dos|das)\b", " ")
    c = F.regexp_replace(c, r"\s+", " ")
    c = F.trim(c)
    return c


def main(input_path, output_dir, n_topics=12):
    spark = (
        SparkSession.builder.appName("infomach-pi4b-temas-recorrentes")
        .config("spark.sql.shuffle.partitions", "16")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("WARN")
    gold = output_dir.rstrip("/") + "/gold"

    # ----------------------------- BRONZE ----------------------------------- #
    bronze = (
        spark.read.option("header", True).option("multiLine", True)
        .option("escape", '"').csv(input_path)
    )
    n_bronze = bronze.count()

    # ----------------------------- SILVER ----------------------------------- #
    silver = (
        bronze
        .withColumn("work_min",
            F.when(F.col("workTime").rlike(r"^\d+:\d+:\d+$"),
                   F.split("workTime", ":")[0].cast("int") * 60
                   + F.split("workTime", ":")[1].cast("int")
                   + F.split("workTime", ":")[2].cast("int") / 60.0))
        .withColumn("created_ts", F.to_timestamp("created_date", "dd/MM/yyyy HH:mm"))
        .withColumn("pstart_ts", F.to_timestamp("periodStart", "dd/MM/yyyy HH:mm"))
        .withColumn("pend_ts", F.to_timestamp("periodEnd", "dd/MM/yyyy HH:mm"))
        .withColumn("team_norm", normalize_team(F.col("owner_team")))
        .withColumn("urgency_lvl",
            F.regexp_extract(F.col("urgency"), r"\((\d)\)", 1).cast("int"))
        .withColumn("category_clean",
            F.initcap(F.trim(strip_accents(F.col("category")))))
        # texto do assunto limpo p/ NLP
        .withColumn("subj_clean",
            F.regexp_replace(strip_accents(F.col("subject")), r"[^a-z\s]", " "))
        .withColumn("subj_clean", F.regexp_replace("subj_clean", r"\s+", " "))
        .withColumn("month", F.date_format("created_ts", "yyyy-MM"))
    )
    silver = silver.cache()
    n_silver = silver.count()

    # ----------------------------- TOPIC MODELING --------------------------- #
    # Trabalha a nível de chamado único (texto do assunto), não de apontamento.
    docs = (
        silver.groupBy("ticket_id")
        .agg(F.first("subj_clean").alias("text"),
             F.first("team_norm").alias("team"),
             F.first("urgency_lvl").alias("urgency_lvl"),
             F.first("category_clean").alias("category"),
             F.first("business_name").alias("client"),
             F.first("month").alias("month"),
             F.sum("work_min").alias("work_min"))
        .filter(F.length("text") > 3)
    )

    tokenizer = RegexTokenizer(inputCol="text", outputCol="tokens",
                               pattern=r"\W+", minTokenLength=3)
    pt_stops = StopWordsRemover.loadDefaultStopWords("portuguese")
    remover = StopWordsRemover(inputCol="tokens", outputCol="terms",
                               stopWords=list(set(pt_stops + DOMAIN_STOPWORDS)))

    toks = tokenizer.transform(docs)
    terms = remover.transform(toks).filter(F.size("terms") > 0).cache()

    # Vocabulário OPERACIONAL: mantém termos presentes em >= MIN_CLIENTS clientes
    # distintos. Remove nomes próprios de cliente/sistema/pessoa que vazaram no
    # texto livre do assunto (achado de governança/LGPD) e que poluiriam os temas.
    MIN_CLIENTS = 10
    term_client = (terms.select(F.explode("terms").alias("term"), "client")
                   .groupBy("term")
                   .agg(F.countDistinct("client").alias("n_clientes"),
                        F.count("*").alias("freq"))
                   .filter((F.col("n_clientes") >= MIN_CLIENTS) & (F.length("term") >= 3)))
    good_vocab = [r["term"] for r in
                  term_client.orderBy(F.desc("freq")).limit(2000).collect()]

    cv_model = CountVectorizerModel.from_vocabulary(
        good_vocab, inputCol="terms", outputCol="tf")
    nnz_udf = F.udf(lambda v: int(v.numNonzeros()), T.IntegerType())
    tf = cv_model.transform(terms).filter(nnz_udf("tf") > 0)
    idf = IDF(inputCol="tf", outputCol="features").fit(tf)
    feats = idf.transform(tf).cache()

    lda = LDA(k=int(n_topics), maxIter=30, seed=42, optimizer="online",
              featuresCol="features", topicDistributionCol="topic_dist")
    lda_model = lda.fit(feats)
    ll = lda_model.logLikelihood(feats)
    perplexity = lda_model.logPerplexity(feats)

    # termos por tópico
    vocab = cv_model.vocabulary
    topics = lda_model.describeTopics(maxTermsPerTopic=12)

    def terms_for(indices):
        return [vocab[i] for i in indices]
    terms_udf = F.udf(terms_for, T.ArrayType(T.StringType()))
    topics_named = topics.withColumn("top_terms", terms_udf(F.col("termIndices")))

    # tema dominante por chamado
    argmax_udf = F.udf(lambda v: int(max(range(len(v)), key=lambda i: v[i])), T.IntegerType())
    scored = lda_model.transform(feats).withColumn("topic", argmax_udf("topic_dist"))

    # ----------------------------- GOLD ------------------------------------- #
    # ticket-level
    cycle = (
        silver.groupBy("ticket_id")
        .agg(F.min("pstart_ts").alias("ini"), F.max("pend_ts").alias("fim"),
             F.sum("work_min").alias("work_min_total"),
             F.countDistinct("time_appointment_id").alias("n_apont"))
        .withColumn("cycle_h",
            (F.col("fim").cast("long") - F.col("ini").cast("long")) / 3600.0)
    )
    tickets_gold = (
        scored.select("ticket_id", "team", "urgency_lvl", "category", "month", "topic")
        .join(cycle, "ticket_id", "left")
    )

    # resumo por tema
    topic_terms_map = {r["topic"]: " | ".join(r["top_terms"])
                       for r in topics_named.select("topic", "top_terms").collect()}
    terms_lookup = F.create_map(
        *sum([[F.lit(k), F.lit(v)] for k, v in topic_terms_map.items()], []))

    temas_resumo = (
        tickets_gold.groupBy("topic")
        .agg(F.count("*").alias("n_chamados"),
             F.round(F.sum("work_min_total") / 60.0, 1).alias("horas_total"),
             F.round(F.avg("work_min_total"), 1).alias("min_medio_chamado"),
             F.round(F.avg("urgency_lvl"), 2).alias("urgencia_media"),
             F.round(F.avg("cycle_h"), 1).alias("ciclo_h_medio"))
        .withColumn("top_terms", terms_lookup[F.col("topic")])
        .orderBy(F.desc("n_chamados"))
    )

    # equipe dominante por tema
    team_per_topic = (
        tickets_gold.groupBy("topic", "team").count()
        .withColumn("rn", F.row_number().over(
            __import__("pyspark.sql.window", fromlist=["Window"]).Window
            .partitionBy("topic").orderBy(F.desc("count"))))
        .filter(F.col("rn") == 1).select("topic", F.col("team").alias("equipe_top"))
    )
    temas_resumo = temas_resumo.join(team_per_topic, "topic", "left")

    # série temporal por tema
    tema_por_mes = (tickets_gold.groupBy("month", "topic").count()
                    .orderBy("month", "topic"))

    # qualidade de dados
    qualidade = spark.createDataFrame([
        ("linhas_bronze", float(n_bronze)),
        ("linhas_silver", float(n_silver)),
        ("chamados_unicos", float(silver.select("ticket_id").distinct().count())),
        ("equipes_brutas", float(silver.select("owner_team").distinct().count())),
        ("equipes_normalizadas", float(silver.select("team_norm").distinct().count())),
        ("lda_log_likelihood", float(ll)),
        ("lda_log_perplexity", float(perplexity)),
        ("n_topics", float(n_topics)),
    ], ["metrica", "valor"])

    # ----------------------------- ESCRITA ---------------------------------- #
    def dump(dfx, name):
        dfx.coalesce(1).write.mode("overwrite").option("header", True).csv(f"{gold}/{name}_csv")
        dfx.write.mode("overwrite").parquet(f"{gold}/{name}")

    dump(temas_resumo, "temas_resumo")
    dump(tema_por_mes, "tema_por_mes")
    dump(tickets_gold.drop("ini", "fim"), "tickets_gold")
    dump(qualidade, "qualidade_dados")
    dump(topics_named.select("topic",
         F.concat_ws(" | ", F.col("top_terms")).alias("top_terms")), "topicos_termos")

    print("\n================= TEMAS RECORRENTES DESCOBERTOS =================")
    temas_resumo.show(int(n_topics), truncate=80)
    print(f"LDA logLikelihood={ll:,.0f}  logPerplexity={perplexity:.3f}")
    print("[ok] pipeline concluído ->", gold)
    spark.stop()


if __name__ == "__main__":
    inp = sys.argv[1] if len(sys.argv) > 1 else "tickets-ml-mask.csv"
    out = sys.argv[2] if len(sys.argv) > 2 else "poc/out_local"
    k = sys.argv[3] if len(sys.argv) > 3 else 12
    main(inp, out, k)
