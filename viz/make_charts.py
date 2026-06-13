"""
Gera as visualizações profissionais do PI-4B a partir do gold (local = definitivo).
Saídas em assets/*.png
"""
import glob, os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

GOLD = "poc/out_aws/gold"   # resultados OFICIAIS (execução real na AWS EMR Serverless)
OUT = "assets"
os.makedirs(OUT, exist_ok=True)

# Paleta profissional
NAVY = "#0B2545"; BLUE = "#13558C"; TEAL = "#1B9AAA"; AMBER = "#F2A104"
RED = "#D7263D"; GREEN = "#2A9D8F"; GREY = "#8D99AE"; LIGHT = "#EEF2F7"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11,
    "axes.titlesize": 14, "axes.titleweight": "bold",
    "axes.edgecolor": "#33415544", "axes.grid": True,
    "grid.color": "#9aa7b822", "grid.linewidth": 1,
    "figure.facecolor": "white", "axes.facecolor": "white",
})

# Rótulos humanos para cada tópico do LDA (a partir dos top_terms)
LABELS = {
    0: "Bloqueio/liberação de sites & Wi-Fi",
    1: "Relatórios & endpoint (McAfee)",
    2: "Configuração & instalação (Firewall/EPO)",
    3: "Reuniões & monitoramento de infra",
    4: "Alertas de antivírus & backup (McAfee/Veeam)",
    5: "Liberação de acesso & regras de firewall",
    6: "Alertas de backup & cloud",
    7: "VPN & conectividade (acesso remoto)",
    8: "Falhas de backup (Rapid Recovery)",
    9: "Backup/cloud — setor cartório/financeiro",
    10: "Atividades gerenciadas recorrentes (Cloud/AWS)",
    11: "Alertas de monitoramento (Zabbix/proxy)",
}

def read_csv_dir(name):
    f = glob.glob(f"{GOLD}/{name}_csv/*.csv")[0]
    return pd.read_csv(f)

temas = read_csv_dir("temas_resumo")
temas["label"] = temas["topic"].map(LABELS)
temas = temas.sort_values("n_chamados", ascending=False).reset_index(drop=True)

# Classificação de oportunidade (para cores)
def classify(r):
    if r["min_medio_chamado"] <= 40 and r["n_chamados"] >= 3000:
        return "Automação (alto volume, baixo esforço)"
    if r["min_medio_chamado"] >= 100:
        return "Otimização de processo (alto esforço)"
    return "Autoatendimento / padronização"
temas["classe"] = temas.apply(classify, axis=1)
CLR = {"Automação (alto volume, baixo esforço)": RED,
       "Otimização de processo (alto esforço)": AMBER,
       "Autoatendimento / padronização": BLUE}

# ============================ CHART 1 — MAPA DE OPORTUNIDADES ============== #
from adjustText import adjust_text
temas = temas.reset_index(drop=True)
temas["tag"] = (temas.index + 1)  # 1..12, ordem de volume
fig, ax = plt.subplots(figsize=(13.5, 8))
sizes = temas["horas_total"] / temas["horas_total"].max() * 2600 + 160
for i, r in temas.iterrows():
    ax.scatter(r["n_chamados"], r["min_medio_chamado"], s=sizes[i],
               color=CLR[r["classe"]], alpha=.70, edgecolor="white", linewidth=1.8, zorder=3)
    ax.text(r["n_chamados"], r["min_medio_chamado"], str(r["tag"]), ha="center", va="center",
            fontsize=10, fontweight="bold", color="white", zorder=5)
ax.axhline(40, ls="--", color=GREY, lw=1); ax.axvline(3000, ls="--", color=GREY, lw=1)
ax.set_xlabel("Volume de chamados no tema", fontweight="bold", fontsize=12)
ax.set_ylabel("Esforço médio por chamado (min)", fontweight="bold", fontsize=12)
ax.set_title("Mapa de Oportunidades — Temas Recorrentes no Service Desk da Infomach\n"
             "(número = tema; tamanho da bolha = horas totais de trabalho)", loc="left", fontsize=14)
ax.set_xlim(1400, 7400); ax.set_ylim(0, 230)
# legenda-chave: número -> tema (canto, em coluna)
key = "\n".join(f"{int(r['tag'])}. {r['label']}" for _, r in temas.iterrows())
ax.text(1.02, 1.0, key, transform=ax.transAxes, va="top", ha="left", fontsize=9.2,
        color=NAVY, family="DejaVu Sans",
        bbox=dict(boxstyle="round,pad=0.5", fc="#F4F7FB", ec="#cdd6e0"))
handles = [plt.Line2D([0],[0], marker="o", ls="", mfc=c, mec="white", ms=13, label=k)
           for k, c in CLR.items()]
ax.legend(handles=handles, loc="upper center", frameon=True, fontsize=9.5, ncol=1)
fig.text(0.012, 0.012, "Fonte: 95.291 apontamentos / 42.895 chamados (jun/2020–jun/2022) · LDA k=12 · Apache Spark (AWS EMR Serverless)",
         fontsize=8.5, color=GREY)
plt.subplots_adjust(left=0.07, right=0.74, top=0.9, bottom=0.09)
plt.savefig(f"{OUT}/01_mapa_oportunidades.png", dpi=160)
plt.close()

# ============================ CHART 2 — VOLUME x ESFORÇO TOTAL ============= #
fig, axes = plt.subplots(1, 2, figsize=(14, 7))
t1 = temas.sort_values("n_chamados")
axes[0].barh(t1["label"], t1["n_chamados"], color=BLUE)
axes[0].set_title("Volume de chamados por tema", loc="left")
for i, v in enumerate(t1["n_chamados"]):
    axes[0].text(v + 50, i, f"{v:,.0f}".replace(",", "."), va="center", fontsize=9, color=NAVY)
t2 = temas.sort_values("horas_total")
axes[1].barh(t2["label"], t2["horas_total"], color=TEAL)
axes[1].set_title("Esforço total por tema (horas)", loc="left")
for i, v in enumerate(t2["horas_total"]):
    axes[1].text(v + 60, i, f"{v:,.0f}h".replace(",", "."), va="center", fontsize=9, color=NAVY)
for a in axes:
    a.tick_params(labelsize=9)
plt.suptitle("Onde estão os chamados e onde está o trabalho", fontsize=15, fontweight="bold", x=.02, ha="left")
plt.tight_layout()
plt.savefig(f"{OUT}/02_volume_esforco.png", dpi=160, bbox_inches="tight")
plt.close()

# ============================ CHART 3 — EVOLUÇÃO TEMPORAL ================== #
mes = read_csv_dir("tema_por_mes")
mes["label"] = mes["topic"].map(LABELS)
mes = mes[mes["month"].notna()]
piv = mes.pivot_table(index="month", columns="label", values="count", aggfunc="sum").fillna(0)
piv = piv.sort_index()
top5 = temas.head(5)["label"].tolist()
fig, ax = plt.subplots(figsize=(13, 6.5))
colors = [RED, AMBER, BLUE, TEAL, GREEN]
for c, lab in zip(colors, top5):
    if lab in piv.columns:
        ax.plot(piv.index, piv[lab], marker="o", ms=3, lw=2, color=c, label=lab)
ax.set_title("Evolução mensal dos 5 maiores temas — recorrência ao longo do tempo", loc="left")
ax.set_ylabel("Chamados no mês")
step = max(1, len(piv.index)//12)
ax.set_xticks(range(0, len(piv.index), step))
ax.set_xticklabels(piv.index[::step], rotation=45, ha="right", fontsize=8)
ax.legend(fontsize=8.5, ncol=2)
plt.tight_layout()
plt.savefig(f"{OUT}/03_evolucao_temporal.png", dpi=160, bbox_inches="tight")
plt.close()

print("[ok] gráficos gerados:")
for f in sorted(glob.glob(f"{OUT}/*.png")):
    print("  ", f, f"{os.path.getsize(f)//1024} KB")
print("\nResumo dos temas (para conferência):")
print(temas[["topic","label","n_chamados","horas_total","min_medio_chamado","classe"]].to_string(index=False))
