import re, subprocess, sys, os
from docx.shared import Pt, Mm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from pypdf import PdfReader
from build_docx import (base_doc, cover, add_toc, add_static_toc, add_page_number_footer,
                        render_markdown, add_runs, set_cell_bg, NAVY, BLUE, GREY)

MD = "/Users/alce/projeto-integrador-4b/deliverables/_md"
OUT = "/Users/alce/projeto-integrador-4b/deliverables"
ASSETS = "/Users/alce/projeto-integrador-4b/assets"
SOFFICE = "/Users/alce/Library/Application Support/Claude/local-agent-mode-sessions/skills-plugin/87abeb1c-b264-4118-8f78-5f47151e505c/555403f2-a72b-481c-a215-bd6e1c855269/skills/docx/scripts/office/soffice.py"
ANEXO_A = "Anexo A — Evidências da Execução na AWS"
ANEXO_B = "Anexo B — Visualizações Complementares"

def clean(md): return "\n".join(l for l in md.split("\n") if l.strip() != "<br>")

def make_report_doc(body, toc_spec):
    doc = base_doc(); add_page_number_footer(doc.sections[0])
    cover(doc, "Plataforma de Inteligência Operacional: Descoberta de Temas "
               "Recorrentes em Service Desk com Big Data e IA (Infomach)")
    ps = doc.add_paragraph(); ps.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = ps.add_run("SUMÁRIO"); r.bold = True; r.font.size = Pt(14); r.font.color.rgb = NAVY
    ps.paragraph_format.space_after = Pt(10)
    if toc_spec is None: add_toc(doc)
    else: add_static_toc(doc, toc_spec)
    doc.paragraphs[-1].add_run().add_break(WD_BREAK.PAGE)
    render_markdown(doc, body, [0], [0], embed_figs=True)
    # ---- ANEXOS ----
    doc.paragraphs[-1].add_run().add_break(WD_BREAK.PAGE)
    doc.add_heading(ANEXO_A, level=1)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    add_runs(p, "A prova de conceito foi executada de forma real e oficial na AWS EMR Serverless, na "
                "conta do parceiro Infomach. Os artefatos abaixo comprovam a execução; os arquivos originais "
                "(JSON do job, stdout do Spark e listagem do S3) acompanham o material do projeto.")
    ev = [("Item","Valor"),("Serviço","AWS EMR Serverless (Apache Spark)"),
          ("Release / Spark","emr-7.5.0 / Spark 3.5"),("Job Run ID","00g6e5ttv8cfk80b"),
          ("Status","SUCCESS"),("Duração de execução","104 segundos"),("Modelo","LDA, k = 12 temas"),
          ("Cobertura","98% (42.027 de 42.895 chamados)"),
          ("logLikelihood / logPerplexity","−1.844.566 / 4,202"),("Custo da execução","< US$ 0,10"),
          ("Tear-down","S3, IAM role e aplicação EMR destruídos (custo remanescente zero)")]
    t = doc.add_table(rows=0, cols=2); t.style = "Table Grid"
    for k,(a,b) in enumerate(ev):
        cells = t.add_row().cells
        cells[0].paragraphs[0].text=""; ra=cells[0].paragraphs[0].add_run(a); ra.font.size=Pt(9.5)
        cells[1].paragraphs[0].text=""; rb=cells[1].paragraphs[0].add_run(b); rb.font.size=Pt(9.5)
        if k==0:
            ra.bold=rb.bold=True; ra.font.color.rgb=rb.font.color.rgb=RGBColor(0xFF,0xFF,0xFF)
            set_cell_bg(cells[0],"13558C"); set_cell_bg(cells[1],"13558C")
        else: ra.bold=True
    doc.add_paragraph()
    doc.add_heading(ANEXO_B, level=1)
    for path, cap, fign in [(f"{ASSETS}/06_automacao_donut.png","Oportunidade de automação no service desk.",5),
                            (f"{ASSETS}/05_equipes.png","Volume de chamados e horas de trabalho por equipe.",6)]:
        pp = doc.add_paragraph(); pp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        try: pp.add_run().add_picture(path, width=Mm(132))
        except Exception: pp.add_run("[imagem]")
        cp = doc.add_paragraph(); cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        rc = cp.add_run(f"Figura {fign} — {cap}"); rc.italic=True; rc.font.size=Pt(9); rc.font.color.rgb=GREY
    return doc

def titles_of(body):
    return [ln[3:].strip() for ln in body.splitlines() if ln.startswith("## ")] + [ANEXO_A, ANEXO_B]

def detect_pages(pdf, titles):
    pages = [re.sub(r"\s+"," ",(pg.extract_text() or "")).lower() for pg in PdfReader(pdf).pages]
    out = {}
    for t in titles:
        # usa o título COMPLETO (com número) — distintivo, não casa menções no corpo
        key = (t.split("—")[0].strip().lower() if t.lower().startswith("anexo")
               else re.sub(r"\s+"," ", t).lower()[:22])
        out[t] = next((i+1 for i,pt in enumerate(pages) if key in pt), "")
    return out, len(pages)

def build_report():
    body = clean(open(f"{MD}/relatorio.md").read()); body = body[body.find("## "):]
    titles = titles_of(body)
    # passada 1 — placeholder, para descobrir páginas
    tmp = f"{OUT}/_tmp_report.docx"
    make_report_doc(body, None).save(tmp)
    subprocess.run([sys.executable, SOFFICE, "--headless","--convert-to","pdf", tmp],
                   cwd=OUT, capture_output=True)
    pages, total = detect_pages(f"{OUT}/_tmp_report.pdf", titles)
    body_start = pages.get(titles[0]) or 3
    body_end = (pages.get(ANEXO_A) or total) - 1
    print(f"[diag] corpo: pág {body_start}–{body_end} = {body_end-body_start+1} págs | total {total}")
    # passada 2 — sumário estático com páginas reais
    toc = [(t, pages[t], 1) for t in titles]
    final = f"{OUT}/Relatorio_Tecnico_PI4B_Infomach.docx"
    make_report_doc(body, toc).save(final)
    for f in ("_tmp_report.docx","_tmp_report.pdf"):
        try: os.remove(f"{OUT}/{f}")
        except OSError: pass
    print("[ok]", final)
    return body_end - body_start + 1

def build_termo():
    md = clean(open(f"{MD}/termo_cessao.md").read())
    body = md[md.find("## "):] if "## " in md else md
    doc = base_doc(); add_page_number_footer(doc.sections[0])
    pt = doc.add_paragraph(); pt.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = pt.add_run("TERMO DE CESSÃO DE DADOS PARA FINS ACADÊMICOS")
    r.bold=True; r.font.size=Pt(15); r.font.color.rgb=NAVY
    for line in ["Projeto Integrador IV-B — Big Data e Inteligência Artificial",
                 "PUC Goiás — CEAD / Escola Politécnica e de Artes"]:
        sp = doc.add_paragraph(); sp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        rr = sp.add_run(line); rr.italic=True; rr.font.size=Pt(10); rr.font.color.rgb=GREY
    doc.add_paragraph()
    render_markdown(doc, body, [0], [0], embed_figs=False)
    doc.save(f"{OUT}/Termo_Cessao_Dados_Infomach.docx")
    print("[ok] Termo_Cessao_Dados_Infomach.docx")

if __name__ == "__main__":
    build_report(); build_termo()
