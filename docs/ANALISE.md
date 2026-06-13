# PI-4B Infomach — Fonte Única de Fatos (source of truth)

> Todos os números abaixo são **reais**, extraídos da base cedida pela Infomach e da
> execução da PoC. Resultados de modelo = **execução oficial na AWS EMR Serverless**
> (Spark 3.5 / emr-7.5.0, job `00g6e5ttv8cfk80b`, SUCCESS em 104s, 13/06/2026).

## 1. Organização parceira
- **Infomach** — provedor de serviços gerenciados de TI e Segurança (MSSP), Goiânia/GO.
- Evidenciado pelos dados: equipes de Segurança de Rede, Backup, Endpoint, Cloud, SOC,
  Monitoramento, LGPD, AntiSpam; serviços Firewall/SD-WAN, CloudBackup, McAfee, SonicWALL,
  Veeam, RapidRecovery.
- Opera na **AWS** (conta <AWS_ACCOUNT_ID>) — a PoC rodou no próprio ecossistema do parceiro.

## 2. A base de dados (diagnóstico — EDA)
- **95.291** apontamentos de tempo (1 linha = 1 trabalho técnico registrado)
- **42.895** chamados únicos | **334** clientes | **53** agentes
- Janela: **jun/2020 → jun/2022** (~24 meses; ~2.000 chamados/mês)
- **52.582 horas** de trabalho técnico registradas (~26 mil h/ano)
- Tempo médio: 33 min/apontamento | 73,6 min/chamado (mediana 18 min)
- Campo `subject`: **21.259 assuntos distintos** (texto livre → NLP)
- 23 colunas; `justification` 81,9% vazia

### Achados de qualidade/governança (mostram rigor)
- Equipes duplicadas por grafia/acento: 17 → **16** após normalização
  (ex.: "Segurança Endpoint & Proteção de Dados" = "Seguranca Endpoint e Protecao Dados",
  ~15 mil registros unificados).
- Categorias com erro de digitação: "Relátorio", "Apredizagem".
- **PII vazando no texto livre `subject`** (nomes de cliente/sistema/pessoa não
  anonimizados) — risco LGPD; tratado na camada silver via filtro de vocabulário
  operacional (termos presentes em ≥10 clientes distintos).

## 3. Problema (ótica de dados)
A triagem/roteamento de ~2.000 chamados/mês é **manual** e depende de conhecimento tácito.
Não há visão sistemática dos **temas recorrentes** que dominam a operação — logo, decisões
de automação, autoatendimento e dimensionamento são tomadas "no escuro", sobre uma operação
que consome ~26 mil horas/ano.

## 4. Solução
**Plataforma de Inteligência Operacional** ancorada em **descoberta automática de temas
recorrentes** (NLP/topic modeling) sobre o histórico de chamados, classificando cada tema
por volume, esforço e equipe — para direcionar automação, autoatendimento e prevenção.

## 5. Resultados da PoC (AWS — OFICIAIS) — LDA k=12, 98% de cobertura (42.027 chamados)
LDA logLikelihood = −1.844.566 | logPerplexity = 4,202

| # | Tema | Chamados | Horas | min/ch | Urg.méd | Equipe | Classe |
|--|------|---------:|------:|-------:|:-------:|--------|--------|
|4|Alertas antivírus & backup (McAfee/Veeam)|6.626|2.794,7|25,3|2,22|Endpoint|**Automação**|
|6|Alertas de backup & cloud|6.605|2.571,8|23,4|2,94|Backup|**Automação**|
|10|Atividades gerenciadas recorrentes (Cloud/AWS)|4.452|14.825,6|199,8|4,54|Cloud&Dev|**Otimização**|
|7|VPN & conectividade (acesso remoto)|3.045|3.825,3|75,4|2,54|Rede|Autoatendimento|
|5|Liberação de acesso & regras de firewall|3.026|2.683,9|53,2|2,68|Rede|Autoatendimento|
|9|Backup/cloud — setor cartório/financeiro|3.006|1.456,8|29,1|3,01|Backup|**Automação**|
|1|Relatórios & endpoint (McAfee)|2.971|4.234,3|85,5|3,91|Endpoint|Padronização|
|0|Bloqueio/liberação de sites & Wi-Fi|2.758|3.421,4|74,4|2,54|Rede|Autoatendimento|
|11|Alertas de monitoramento (Zabbix/proxy)|2.732|2.498,9|54,9|2,77|Rede|Semi-automação|
|2|Configuração & instalação (Firewall/EPO)|2.556|6.126,5|143,8|3,11|Rede|Otimização (ciclo 219h)|
|3|Reuniões & monitoramento de infra|2.357|3.218,9|81,9|3,05|Rede|—|
|8|Falhas de backup (Rapid Recovery)|1.893|2.723,8|86,3|3,22|Backup|Otimização|

**Insights-chave:**
- **Automação (temas 4+6+9):** 16.237 chamados (**38% do total**) e **6.823 horas** em
  alertas repetitivos de baixo esforço (23–29 min) → candidatos diretos a auto-resolução.
- **Maior sumidouro de esforço (tema 10):** 14.825 h em atividades gerenciadas recorrentes
  (urgência "Planejada" 4,54) → padronização/automação de rotinas.
- **Maior gargalo de ciclo (tema 2):** 219 h de ciclo médio em configuração/instalação.
- Total temático: 42.027 chamados / ~50.382 h.

## 6. Arquitetura (produção) — Lakehouse serverless AWS
- **Ingestão:** export do ITSM → S3 (bronze), batch agendado (EventBridge); evolução p/
  near-real-time via Kinesis/API.
- **Processamento:** Apache Spark em **EMR Serverless** (validado) — medallion
  bronze→silver→gold + Spark MLlib (LDA/clustering). Sem gestão de cluster, paga por uso.
- **Armazenamento:** Data Lake S3 + tabelas Delta/Iceberg (gold); **Glue Data Catalog**;
  consulta ad-hoc via **Athena**.
- **IA/Serving:** modelo de triagem/tema servido via SageMaker/Lambda p/ classificar novos
  chamados; re-treino agendado.
- **Visualização:** **QuickSight** (ou Power BI) sobre o gold.
- **Governança:** IAM least-privilege, SSE no S3, **mascaramento de PII no `subject`** (LGPD).

### Justificativas
- **EMR Serverless vs EMR on EC2:** serverless elimina custo ocioso; ideal p/ batch
  intermitente. (PoC: 104s, custo < US$ 0,10.)
- **AWS vs Databricks/GCP/Azure:** Infomach já opera na AWS → aproveita ecossistema, reduz
  egress e curva de aprendizado; Databricks agrega custo de plataforma não justificado aqui.
- **Spark vs single-node:** mesmo código rodou local e em cluster sem alteração; escala p/
  anos de histórico + multi-cliente conforme o volume cresce (~2k chamados/mês).

## 7. Business Case (números)
- **Custo PoC AWS:** < **US$ 0,10** (job de 104s, ~14 vCPU/32GB; S3 desprezível) — comprovado.
- **Custo produção (estimativa):** EMR Serverless batch diário + S3 + Glue + Athena +
  QuickSight ≈ **US$ 200–500/mês** (~R$ 1,1–2,7 mil/mês). [estimativa]
- **Benefício (cenário conservador, premissas explícitas):**
  - Automação de alertas (temas 4+6+9, 60% de 3.412 h/ano) ≈ **2.050 h/ano**
  - Semi-automação monitoramento (tema 11, 50%) ≈ **625 h/ano**
  - Triagem assistida (1,5 min × 42.895 ch / 2 anos) ≈ **536 h/ano**
  - **Total ≈ 3.200 h/ano** → a R$ 60/h (custo-empresa) ≈ **R$ 192 mil/ano** (faixa R$ 160–270 mil)
- **ROI:** custo anual de produção (~R$ 13–32 mil) << benefício → payback em semanas. [estimativa]
- **Riscos:** PII no texto (LGPD) → mascaramento; deriva do modelo → re-treino; adoção →
  gestão de mudança; dependência de export do ITSM → integração via API.

## 8. Evidência de extensão
A própria **cessão da base operacional real** (95.291 registros, anonimizada em
client_id/business_name/agentes) pela Infomach para fins acadêmicos constitui o vínculo
extensionista. Documento: *Termo/Declaração de Cessão de Dados*.

## 9. Evidências técnicas da PoC (anexos)
- `poc/aws/job_run_evidence.json` — job EMR Serverless SUCCESS, 104s, emr-7.5.0
- `poc/aws/spark_driver_stdout.txt` — stdout real do Spark com a tabela de temas
- `poc/aws/s3_output_listing.txt` — 54 artefatos gold gravados no S3
- `poc/pipeline_temas.py` — pipeline (mesmo código local e AWS)
- `assets/*.png` — visualizações
- Recursos AWS **destruídos** após coleta (custo zero remanescente).

## 10. Cronograma (disciplina)
20/04 início · 16/06/2026 23:59 **entrega final** · hoje 13/06.

## Identidade visual / formatação
- Instituição: PUC Goiás — CEAD — Escola Politécnica e de Artes — Big Data e IA.
- Projeto Integrador IV-B. Goiânia, 2026.
- Paleta: navy #0B2545, azul #13558C, teal #1B9AAA, âmbar #F2A104, vermelho #D7263D.
