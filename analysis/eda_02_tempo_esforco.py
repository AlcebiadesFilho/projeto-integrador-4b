"""
EDA 02 - Tempo, esforço e séries temporais.
Gera os números que sustentam o Business Case.
"""
import pandas as pd
import numpy as np

df = pd.read_parquet("analysis/tickets_raw.parquet")

def to_minutes(hms):
    try:
        h, m, s = str(hms).split(":")
        return int(h) * 60 + int(m) + int(s) / 60
    except Exception:
        return np.nan

df["work_min"] = df["workTime"].map(to_minutes)
df["created_dt"] = pd.to_datetime(df["created_date"], format="%d/%m/%Y %H:%M", errors="coerce")
df["pstart"] = pd.to_datetime(df["periodStart"], format="%d/%m/%Y %H:%M", errors="coerce")
df["pend"] = pd.to_datetime(df["periodEnd"], format="%d/%m/%Y %H:%M", errors="coerce")

print("=" * 80)
print("1. JANELA TEMPORAL")
print("=" * 80)
print("created_date:", df["created_dt"].min(), "->", df["created_dt"].max())
print("periodStart :", df["pstart"].min(), "->", df["pstart"].max())

print("\n" + "=" * 80)
print("2. ESFORÇO (workTime)")
print("=" * 80)
print(f"Total horas apontadas: {df['work_min'].sum()/60:,.0f} h")
print(f"Apontamento médio: {df['work_min'].mean():.1f} min | mediana: {df['work_min'].median():.1f} min")
print(df["work_min"].describe().to_string())

# esforço por ticket
g = df.groupby("ticket_id").agg(
    work_min=("work_min", "sum"),
    n_apont=("time_appointment_id", "nunique"),
    urgency=("urgency", "first"),
    team=("owner_team", "first"),
    category=("category", "first"),
)
print(f"\nEsforço total por ticket -> média {g['work_min'].mean():.1f} min, "
      f"mediana {g['work_min'].median():.1f} min, p90 {g['work_min'].quantile(.9):.0f} min")

print("\n" + "=" * 80)
print("3. TEMPO DE CICLO DO TICKET (1º ao último apontamento, em horas)")
print("=" * 80)
cyc = df.groupby("ticket_id").agg(ini=("pstart", "min"), fim=("pend", "max"))
cyc["horas"] = (cyc["fim"] - cyc["ini"]).dt.total_seconds() / 3600
cyc = cyc[cyc["horas"].between(0, 24 * 90)]
print(cyc["horas"].describe().to_string())

print("\n" + "=" * 80)
print("4. VOLUME DE TICKETS POR MÊS")
print("=" * 80)
firstseen = df.groupby("ticket_id")["created_dt"].min()
vol = firstseen.dt.to_period("M").value_counts().sort_index()
print(vol.to_string())

print("\n" + "=" * 80)
print("5. ESFORÇO MÉDIO POR EQUIPE (top) e POR URGÊNCIA")
print("=" * 80)
print("\n-- por equipe (min/ticket) --")
print(g.groupby("team")["work_min"].agg(["mean", "count"]).sort_values("count", ascending=False).head(12).round(1).to_string())
print("\n-- por urgência (min/ticket) --")
print(g.groupby("urgency")["work_min"].agg(["mean", "median", "count"]).round(1).to_string())

print("\n" + "=" * 80)
print("6. QUALIDADE: equipes duplicadas por acento/grafia")
print("=" * 80)
import unicodedata
def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return s.replace("&", "e").replace("  ", " ").strip()
df["team_norm"] = df["owner_team"].map(norm)
dup = df.groupby("team_norm")["owner_team"].unique()
for k, v in dup.items():
    if len(v) > 1:
        print(f"  '{k}' <- {list(v)}")
