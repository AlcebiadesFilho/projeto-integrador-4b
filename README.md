# Projeto Integrador IV-B — Descoberta de Temas Recorrentes em Service Desk (Big Data + IA)

Pipeline de **Big Data e IA** que descobre automaticamente os **temas recorrentes** em uma
operação de service desk de um provedor de serviços gerenciados de segurança (MSSP), a
partir do texto livre dos chamados — para direcionar **automação, autoatendimento e
prevenção**.

Desenvolvido como Projeto Integrador IV-B do curso de **Big Data e Inteligência Artificial
da PUC Goiás (CEAD)**, em parceria extensionista com a empresa **Infomach**. É a continuação
do PI-4A, que estruturou o Data Lake; o PI-4B acrescenta a **camada de inteligência** (NLP).

## O que faz

- **Engenharia de dados (PySpark / arquitetura medallion):** ingestão → *bronze* → *silver*
  (parsing de datas, conversão de tempo de trabalho, normalização de equipes, limpeza de
  categorias, **mascaramento de PII** no texto via filtro de vocabulário operacional) →
  *gold* (agregações por tema/equipe/tempo).
- **Descoberta de temas (Spark MLlib):** Tokenização + *stopwords* (PT) + CountVectorizer +
  IDF + **LDA (k=12)** sobre os assuntos dos chamados; rotulagem e cruzamento com volume,
  esforço e equipe.
- **Execução em nuvem:** o mesmo código roda local e em **AWS EMR Serverless** (Apache
  Spark), lendo/gravando no S3. Scripts de provisionamento e *tear-down* incluídos.
- **Visualizações:** mapa de oportunidades (volume × esforço), séries temporais, arquitetura.

## Resultados (execução real na AWS EMR Serverless)

- 95.291 apontamentos / 42.895 chamados processados; **12 temas** cobrindo **98%**.
- **~38% dos chamados** são alertas repetitivos de baixo esforço → candidatos a automação.
- Job concluído em ~100 s, custo < US$ 0,10; recursos destruídos após a coleta.

## Estrutura

```
analysis/   EDA (visão geral; tempo & esforço)
poc/        pipeline_temas.py (pipeline PySpark + LDA, roda local e na AWS)
poc/aws/    IAM (trust/policy), script de provisionamento e logs sanitizados
viz/        geração dos gráficos e do diagrama de arquitetura
build/       geração dos entregáveis (.docx / .pptx)
docs/       ANALISE.md (fonte de fatos / números do projeto)
```

## Como rodar (local)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt          # requer Java 17+ para o Spark
python poc/pipeline_temas.py tickets.csv poc/out_local 12
python viz/make_charts.py
```

## Como rodar na AWS

Edite as variáveis no topo de `poc/aws/run_poc_aws.sh` (perfil, região, account id) e:

```bash
bash poc/aws/run_poc_aws.sh provision   # cria bucket, role, app EMR e roda o job
bash poc/aws/run_poc_aws.sh teardown    # destrói tudo (custo zero remanescente)
```

## Dados

A base de chamados é **confidencial e não é distribuída** neste repositório. Os dados
utilizados foram cedidos pela organização parceira de forma **anonimizada** (identificadores
de cliente, razão social, agentes e e-mails mascarados), exclusivamente para fins acadêmicos.

## Licença / uso

Trabalho acadêmico (PUC Goiás). Código disponibilizado para fins educacionais.
