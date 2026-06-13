"""Diagrama de arquitetura (Lakehouse serverless AWS) + gráficos de equipe e automação."""
import glob, os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = "assets"; GOLD = "poc/out_aws/gold"
os.makedirs(OUT, exist_ok=True)
NAVY="#0B2545"; BLUE="#13558C"; TEAL="#1B9AAA"; AMBER="#F2A104"; RED="#D7263D"; GREEN="#2A9D8F"; GREY="#8D99AE"
plt.rcParams.update({"font.family":"DejaVu Sans","figure.facecolor":"white","axes.facecolor":"white"})

# ============================ DIAGRAMA DE ARQUITETURA ===================== #
fig, ax = plt.subplots(figsize=(15, 8))
ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
ax.text(50, 96, "Arquitetura proposta — Lakehouse Serverless na AWS",
        ha="center", fontsize=18, fontweight="bold", color=NAVY)
ax.text(50, 91.5, "O mesmo pipeline PySpark validado na PoC escala para produção, sem gestão de cluster",
        ha="center", fontsize=11, color=GREY)

layers = [
    ("1 · INGESTÃO", BLUE, ["Export do ITSM\n(CSV / JDBC)", "Amazon S3\n(Bronze / landing)", "EventBridge\n(agendamento batch)"]),
    ("2 · PROCESSAMENTO", TEAL, ["AWS EMR Serverless\nApache Spark", "Medallion\nbronze→silver→gold", "Spark MLlib\nLDA / Clustering"]),
    ("3 · ARMAZENAMENTO", NAVY, ["Data Lake S3\nDelta/Iceberg (Gold)", "AWS Glue\nData Catalog", "Amazon Athena\n(consulta ad-hoc)"]),
    ("4 · IA / SERVING", GREEN, ["Modelo de Temas\n& Triagem", "SageMaker / Lambda\n(endpoint tempo real)", "Re-treino\nagendado"]),
    ("5 · VISUALIZAÇÃO", AMBER, ["Amazon QuickSight\n/ Power BI", "Dashboards\noperacionais", "Alertas de\noportunidade"]),
]
n = len(layers); colw = 17; gap = (100 - n*colw) / (n+1)
box_h = 11; top = 80
centers = []
for i, (title, color, boxes) in enumerate(layers):
    x = gap + i*(colw+gap)
    cx = x + colw/2; centers.append(cx)
    ax.add_patch(FancyBboxPatch((x, top+2), colw, 5, boxstyle="round,pad=0.2,rounding_size=1.2",
                                fc=color, ec="none"))
    ax.text(cx, top+4.5, title, ha="center", va="center", color="white", fontsize=10.5, fontweight="bold")
    for j, b in enumerate(boxes):
        by = top - (j+1)*(box_h+3)
        ax.add_patch(FancyBboxPatch((x, by), colw, box_h, boxstyle="round,pad=0.2,rounding_size=1.0",
                                    fc="white", ec=color, lw=2))
        ax.text(cx, by+box_h/2, b, ha="center", va="center", fontsize=9, color=NAVY)

# setas entre camadas (no nível do 1º box)
arrow_y = top - (1)*(box_h+3) + box_h/2
for i in range(n-1):
    x0 = gap + i*(colw+gap) + colw
    x1 = gap + (i+1)*(colw+gap)
    ax.add_patch(FancyArrowPatch((x0+0.3, arrow_y), (x1-0.3, arrow_y),
                 arrowstyle="-|>", mutation_scale=20, color=GREY, lw=2))

# badge PoC validada (no espaço livre, abaixo da camada de processamento)
bw = colw + 10; bx = centers[1] - bw/2; by_badge = 22
ax.add_patch(FancyArrowPatch((centers[1], 36), (centers[1], 28.5),
             arrowstyle="-|>", mutation_scale=16, color=RED, lw=2))
ax.add_patch(FancyBboxPatch((bx, by_badge), bw, 6, boxstyle="round,pad=0.2,rounding_size=1.0",
             fc=RED, ec="none", alpha=.92))
ax.text(centers[1], by_badge+3, "✓ CAMADA VALIDADA NA PoC\n104 s  ·  custo < US$ 0,10",
        ha="center", va="center", color="white", fontsize=9.5, fontweight="bold")

# banda de governança
ax.add_patch(FancyBboxPatch((gap, 3), 100-2*gap, 7, boxstyle="round,pad=0.3,rounding_size=1.5",
             fc="#0B254510", ec=NAVY, lw=1.5, ls="--"))
ax.text(50, 6.5, "GOVERNANÇA & SEGURANÇA   ·   IAM least-privilege   ·   Criptografia S3 (SSE)   "
        "·   Mascaramento de PII no campo subject (LGPD)   ·   Glue Catalog (linhagem)",
        ha="center", va="center", fontsize=10, color=NAVY, fontweight="bold")
plt.tight_layout()
plt.savefig(f"{OUT}/04_arquitetura.png", dpi=160, bbox_inches="tight")
plt.close()

# ============================ EQUIPE + AUTOMAÇÃO ========================== #
tg = pd.read_csv(glob.glob(f"{GOLD}/tickets_gold_csv/*.csv")[0])
team = (tg.groupby("team").agg(chamados=("ticket_id","count"),
        horas=("work_min_total", lambda s: s.sum()/60)).reset_index()
        .sort_values("chamados", ascending=False).head(8))
NICE = {"seguranca rede e conectividade":"Segurança de Rede","backup":"Backup",
        "seguranca endpoint e protecao dados":"Endpoint & Dados","cloud e desenvolvimento":"Cloud & Dev",
        "infraestrutura":"Infraestrutura","cloud":"Cloud","monitoramento":"Monitoramento","soc":"SOC"}
team["lab"] = team["team"].map(lambda t: NICE.get(t, t[:18]))

fig, axes = plt.subplots(1, 2, figsize=(14, 6.2))
t1 = team.sort_values("chamados")
axes[0].barh(t1["lab"], t1["chamados"], color=BLUE)
axes[0].set_title("Chamados por equipe", loc="left", fontweight="bold", fontsize=13)
for i,v in enumerate(t1["chamados"]): axes[0].text(v+80,i,f"{v:,.0f}".replace(",","."),va="center",fontsize=9)
t2 = team.sort_values("horas")
axes[1].barh(t2["lab"], t2["horas"], color=TEAL)
axes[1].set_title("Horas de trabalho por equipe", loc="left", fontweight="bold", fontsize=13)
for i,v in enumerate(t2["horas"]): axes[1].text(v+150,i,f"{v:,.0f}h".replace(",","."),va="center",fontsize=9)
for a in axes: a.grid(axis="x", color="#9aa7b822"); a.set_axisbelow(True)
plt.tight_layout(); plt.savefig(f"{OUT}/05_equipes.png", dpi=160, bbox_inches="tight"); plt.close()

# Donut de oportunidade de automação
TOTAL_ALL = 42895
auto = tg[tg["topic"].isin([4,6,9])]["ticket_id"].count()
semi = tg[tg["topic"].isin([11])]["ticket_id"].count()
resto = TOTAL_ALL - auto - semi
fig, ax = plt.subplots(figsize=(7.5, 7))
vals=[auto,semi,resto]; labs=[f"Automação direta\n{auto:,.0f} ch".replace(",","."),
      f"Semi-automação\n{semi:,.0f} ch".replace(",","."), f"Demais chamados\n{resto:,.0f} ch".replace(",",".")]
w,_=ax.pie(vals, colors=[RED,AMBER,"#C9D3E0"], startangle=90, counterclock=False,
       wedgeprops=dict(width=.42, edgecolor="white", linewidth=3))[:2]
ax.text(0,0.16,f"{100*auto/TOTAL_ALL:.0f}%",ha="center",fontsize=36,fontweight="bold",color=NAVY)
ax.text(0,-0.20,"automação direta\n(+7% semi-automação)",ha="center",fontsize=11.5,color=GREY)
ax.legend(labs, loc="lower center", ncol=3, bbox_to_anchor=(.5,-.08), frameon=False, fontsize=9.5)
ax.set_title("Oportunidade de automação no Service Desk", fontsize=14, fontweight="bold", color=NAVY)
plt.tight_layout(); plt.savefig(f"{OUT}/06_automacao_donut.png", dpi=160, bbox_inches="tight"); plt.close()

print("[ok] gerados:")
for f in sorted(glob.glob(f"{OUT}/0[456]_*.png")): print("  ", f, f"{os.path.getsize(f)//1024} KB")
print(f"automatizáveis: {auto+semi} de {sum(vals)} ({100*(auto+semi)/sum(vals):.1f}%)")
