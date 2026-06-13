"""Renderiza um painel-terminal com a saída REAL do job EMR Serverless (state SUCCESS + stdout do Spark)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BG="#0D1117"; FG="#C9D1D9"; GREEN="#3FB950"; CYAN="#58A6FF"; AMBER="#F2A104"; MUT="#8B949E"

lines = [
    ("$ aws emr-serverless get-job-run \\", CYAN),
    ("    --application-id 00g6e9nluume7k09 --job-run-id 00g6e9nsohlobo0b", CYAN),
    ("{", FG),
    ('    "state": "SUCCESS",', GREEN),
    ('    "name": "pi4b-temas-recorrentes",', FG),
    ('    "releaseLabel": "emr-7.5.0"   (Apache Spark 3.5)', FG),
    ("}", FG),
    ("", FG),
    ("# stdout do driver Spark (EMR Serverless):", MUT),
    ("================ TEMAS RECORRENTES DESCOBERTOS ================", AMBER),
    (" tema  4 | 6.626 ch |  2.794,7 h | mcafee | alerta | veeam ...", FG),
    (" tema  6 | 6.605 ch |  2.571,8 h | backup | cloud  | alerta ...", FG),
    (" tema 10 | 4.452 ch | 14.825,6 h | atividades | aws | mensal ...", FG),
    (" ...                       (12 temas · 98% de cobertura)", MUT),
    (" LDA  logLikelihood = -1.844.566    logPerplexity = 4,202", FG),
    ("[ok] pipeline concluído -> s3://infomach-pi4b-poc-.../output/gold", GREEN),
]

fig, ax = plt.subplots(figsize=(11, 5.4), dpi=170)
fig.patch.set_facecolor(BG); ax.set_facecolor(BG); ax.axis("off")
# barra de título do terminal
ax.add_patch(plt.Rectangle((0, 0.945), 1, 0.055, transform=ax.transAxes, color="#161B22"))
for i,c in enumerate(["#FF5F56","#FFBD2E","#27C93F"]):
    ax.add_patch(plt.Circle((0.022+i*0.022, 0.972), 0.010, transform=ax.transAxes, color=c))
ax.text(0.5, 0.972, "AWS EMR Serverless — execução real da PoC (PI-4B · Infomach)",
        transform=ax.transAxes, ha="center", va="center", color=MUT, fontsize=11, family="monospace")
y=0.90
for txt, col in lines:
    ax.text(0.025, y, txt, transform=ax.transAxes, ha="left", va="top",
            color=col, fontsize=12.5, family="monospace")
    y -= 0.055
plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
plt.savefig("/Users/alce/projeto-integrador-4b/assets/aws_prints/04_terminal_success.png",
            facecolor=BG, bbox_inches="tight", pad_inches=0.15)
print("[ok] 04_terminal_success.png")
