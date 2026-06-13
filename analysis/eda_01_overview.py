"""
EDA 01 - Visão geral da base de tickets Infomach.
Objetivo: entender estrutura, granularidade, qualidade e dimensões-chave
para fundamentar a definição do problema do Projeto Integrador IV-B.
"""
import pandas as pd
import numpy as np

pd.set_option("display.width", 180)
pd.set_option("display.max_columns", 40)

CSV = "tickets-ml-mask.csv"

# leitura com tipos como string primeiro para inspecionar qualidade
df = pd.read_csv(CSV, dtype=str, keep_default_na=False)

print("=" * 80)
print("1. SHAPE / COLUNAS")
print("=" * 80)
print(f"Linhas: {len(df):,}  |  Colunas: {df.shape[1]}")
print("\nColunas:", list(df.columns))

print("\n" + "=" * 80)
print("2. CARDINALIDADE E VAZIOS POR COLUNA")
print("=" * 80)
rep = []
for c in df.columns:
    n_unique = df[c].nunique(dropna=False)
    n_empty = (df[c].str.strip() == "").sum()
    rep.append((c, n_unique, n_empty, round(100 * n_empty / len(df), 1)))
rep_df = pd.DataFrame(rep, columns=["coluna", "n_unico", "n_vazio", "%vazio"])
print(rep_df.to_string(index=False))

print("\n" + "=" * 80)
print("3. GRANULARIDADE: ticket_id x linhas (uma linha = um apontamento de tempo)")
print("=" * 80)
print(f"ticket_id únicos: {df['ticket_id'].nunique():,}")
print(f"time_appointment_id únicos: {df['time_appointment_id'].nunique():,}")
print(f"action_id únicos: {df['action_id'].nunique():,}")
lines_per_ticket = df.groupby("ticket_id").size()
print(f"\nLinhas por ticket -> média {lines_per_ticket.mean():.2f}, "
      f"mediana {lines_per_ticket.median():.0f}, max {lines_per_ticket.max()}")

print("\n" + "=" * 80)
print("4. DISTRIBUICOES CATEGORICAS PRINCIPAIS")
print("=" * 80)
for c in ["urgency", "status", "owner_team", "category", "service_first_level",
          "activity", "workTypeName", "status.1"]:
    print(f"\n--- {c} ({df[c].nunique()} valores) ---")
    print(df[c].value_counts(dropna=False).head(15).to_string())

print("\n" + "=" * 80)
print("5. CLIENTES E AGENTES")
print("=" * 80)
print(f"Clientes (business_name) únicos: {df['business_name'].nunique():,}")
print(f"client_id únicos: {df['client_id'].nunique():,}")
print(f"Agentes (create_by_name) únicos: {df['create_by_name'].nunique():,}")
print(f"owner_name únicos: {df['owner_name'].nunique():,}")
print(f"created_by_name (humano) únicos: {df['created_by_name'].nunique():,}")
print("\nTop 10 clientes por nº de linhas:")
print(df["business_name"].value_counts().head(10).to_string())

df.to_parquet("analysis/tickets_raw.parquet", index=False)
print("\n[ok] salvo analysis/tickets_raw.parquet para próximos passos")
