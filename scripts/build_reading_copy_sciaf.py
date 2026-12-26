#!/usr/bin/env python3
"""Build a reading copy of the Scientific African manuscript: text, figures, tables, supplement.

The submission package keeps artwork and tables separate because the journal requires it, which
makes it useless for actually reading the paper. This interleaves them: each figure and table
lands immediately after the paragraph that first cites it, and the supplementary material is
appended at the end. Not a word of the manuscript changes.

    /opt/data/venv-bspc/bin/python scripts/build_reading_copy_sciaf.py

Writes manuscript/sciaf/Reading_Copy.{md,docx,pdf}
"""
from __future__ import annotations

import csv
import re
import subprocess
from pathlib import Path

import docx
import pypandoc
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

ROOT = Path(__file__).resolve().parents[1]
SCIAF = ROOT / "manuscript" / "sciaf"
AIIM = ROOT / "manuscript" / "aiim"
SRC = SCIAF / "Manuscript_SCIAF.qmd"
REFDOC = ROOT / "manuscript" / "cmbp_reference.docx"
CSL = SCIAF / "elsevier-vancouver.csl"
BIB = SCIAF / "references_sciaf.bib"
FIG_WIDTH = "16cm"

# Main display items, in reading order. Figure/table numbers are the Scientific African ones.
FIGURES = {
    1: ROOT / "bspc/submission/figures/Figure_1.png",
    2: ROOT / "figures/fig_dca_nri.png",
    3: ROOT / "figures/fig_dca_selfreport.png",
}
SUPP_FIGURES = {
    "S1": ROOT / "bspc/submission/figures/Figure_2.png",
    "S2": ROOT / "bspc/submission/figures/Figure_4.png",
}

SUPP_CAPTIONS = {
    "Table S5": "Transition-width sweep. Same construction and same calibration at every setting; "
                "only the floor on the core gap differs. A 4 dB floor is equivalent to the raw "
                "percentile gaps, which ranged from 5.7 to 13.6 dB.",
    "Table S6": "Validation under the WHO 2021 schema against the Clark six-category scheme. Same "
                "cohort, split, percentile-core fitting, Ruspini construction and calibration; only "
                "the classification schema differs.",
    "Table S7": "Reclassification table for self-reported hearing difficulty: participants "
                "cross-tabulated by FAI risk band and PTA-4 risk band (35% and 60% bands), split by "
                "whether they reported difficulty.",
    "Table S8": "External validation in the OAUTHC clinical cohort: agreement between the Fuzzy "
                "Audiometric Index (version 0.3.1, applied without re-estimation) and the "
                "six-category Clark grade assigned by the attending clinician. 410 ears from 205 "
                "patients; confidence intervals from a cluster bootstrap resampling patients "
                "(design effect 1.17).",
    "Figure S1": "(a) Bland-Altman plot of the difference between FAI and PTA-4 against their mean "
                 "on the held-out test set. The FAI is a defuzzified index on a 0 to 100 universe "
                 "rather than a decibel quantity, so it is mapped onto the decibel scale before "
                 "differencing, using FAI = 0.890 x PTA-4 + 3.11 fitted on the training partition "
                 "(r = 0.887); bias -0.13 dB, 95% limits of agreement -11.5 to +11.2 dB. "
                 "(b) Classification agreement as a function of distance from the nearest Clark "
                 "severity boundary. The FAI matches the crisp grade on 99.2% of clear cases (6 dB "
                 "or more from a boundary) and returns graded membership on 86.3% of borderline "
                 "cases (within 5 dB).",
    "Figure S2": "Clinical case panels for four synthetic archetypes (A borderline mild, B noise "
                 "notch, C presbycusis, D asymmetric), showing PTA versus FAI labels, membership bar "
                 "plots and configuration vectors. Coloured background bands indicate WHO severity "
                 "categories. Threshold arrays are given in Table S2.",
}


def docx_table(path: Path) -> str:
    """Render the first table of a .docx as a markdown pipe table."""
    doc = docx.Document(str(path))
    if not doc.tables:
        raise SystemExit(f"{path} has no table")
    rows = []
    for tr in doc.tables[0].rows:
        cells = [c.text.strip().replace("\n", " ").replace("|", "/") for c in tr.cells]
        rows.append(cells)
    width = max(len(r) for r in rows)
    rows = [r + [""] * (width - len(r)) for r in rows]
    md = ["| " + " | ".join(rows[0]) + " |",
          "|" + "|".join(["---"] * width) + "|"]
    md += ["| " + " | ".join(r) + " |" for r in rows[1:]]
    return "\n".join(md)


def docx_tables(path: Path) -> str:
    """Render every table in a .docx as markdown, blank-line separated."""
    doc = docx.Document(str(path))
    parts = []
    for t in doc.tables:
        rows = []
        for tr in t.rows:
            cells = [c.text.strip().replace("\n", " ").replace("|", "/") for c in tr.cells]
            rows.append(cells)
        width = max(len(r) for r in rows)
        rows = [r + [""] * (width - len(r)) for r in rows]
        md = ["| " + " | ".join(rows[0]) + " |",
              "|" + "|".join(["---"] * width) + "|"]
        md += ["| " + " | ".join(r) + " |" for r in rows[1:]]
        parts.append("\n".join(md))
    return "\n\n".join(parts)


def table3_compact() -> str:
    """Table 3 (decision analysis) folded to eight columns for an A4 text measure.

    The submitted table keeps one column per statistic; this is the same data with the
    confidence intervals folded into the point-estimate cells. Nothing is dropped except the
    separate prevalence column, which is shown beside the count.
    """
    rows = list(csv.DictReader(open(AIIM / "Table_5.csv", encoding="utf-8")))
    short = {
        "Reference grade, ears: any loss (PTA-4 > 25 dB)": "Reference grade: any loss",
        "Reference grade, ears: moderate or worse (PTA-4 > 40 dB)": "Reference grade: moderate or worse",
        "Self-reported difficulty, persons (AUQ054/AUQ130 \u2265 3)": "Self-reported difficulty",
    }
    head = ["Criterion", "N (events, %)", "AUROC FAI (95% CI)", "AUROC PTA-4",
            "NRI categorical (95% CI)", "NB FAI", "NB PTA-4", "p_t"]
    md = ["| " + " | ".join(head) + " |", "|" + "|".join(["---"] * len(head)) + "|"]
    for r in rows:
        md.append("| " + " | ".join([
            short.get(r["Criterion"], r["Criterion"]),
            f'{int(r["N"]):,} ({r["Events"]}, {100 * float(r["Prevalence"]):.1f}%)',
            f'{float(r["AUROC FAI"]):.3f} ({r["AUROC FAI 95% CI"]})',
            f'{float(r["AUROC PTA-4"]):.3f}',
            f'{float(r["NRI categorical"]):.3f} ({r["NRI 95% CI"].replace("-", "\u2212")})',
            f'{float(r["NB FAI"]):.4f}', f'{float(r["NB PTA-4"]):.4f}',
            f'{float(r["Threshold"]):.2f}',
        ]) + " |")
    md.append("")
    md.append("*Confidence intervals in parentheses. The submitted Table 3 carries one column "
              "per statistic; this is the same data set to the page width. p_t is the threshold "
              "probability at which net benefit is reported.*")
    return "\n".join(md)


def captions(src: str) -> dict[str, str]:
    out = {}
    for pat in (r"^\*\*Table (\d)\.\*\* .*?(?=\n\n|\Z)",
                r"^\*\*Figure (\d)\.\*\* .*?(?=\n\n|\Z)"):
        for m in re.finditer(pat, src, re.S | re.M):
            kind = "Table" if m.group(0).startswith("**Table") else "Figure"
            out[f"{kind} {m.group(1)}"] = m.group(0).strip()
    return out


def build_source() -> str:
    src = SRC.read_text()
    caps = captions(src)

    for start_marker in ("# Table captions {.unnumbered}", "# Figure captions {.unnumbered}"):
        start = src.index(start_marker)
        nxt = src.find("\n# ", start + 1)
        end = len(src) if nxt == -1 else nxt + 1
        src = src[:start] + src[end:]

    blocks = src.split("\n\n")
    inserts: dict[int, list[str]] = {}

    def attach(label: str, payload: str, skip_prefix: str = "") -> None:
        pat = re.compile(rf"(?<![\w]){label}(?![\d])")
        for i, b in enumerate(blocks):
            if pat.search(b) and not b.lstrip().startswith(skip_prefix or "|"):
                inserts.setdefault(i, []).append(payload)
                return
        raise SystemExit(f"no citing paragraph found for {label}")

    for n in range(1, 4):
        tbl = table3_compact() if n == 3 else docx_table(SCIAF / "tables" / f"Table_{n}.docx")
        attach(f"Table {n}", f"{caps[f'Table {n}']}\n\n{tbl}\n")

    for n, path in FIGURES.items():
        if not path.exists():
            raise SystemExit(f"missing artwork for Figure {n}: {path}")
        img = f"![]({path}){{#fig{n} width={FIG_WIDTH}}}"
        attach(f"Figure {n}", f"{img}\n\n{caps[f'Figure {n}']}\n", skip_prefix="![")

    out: list[str] = []
    for i, b in enumerate(blocks):
        out.append(b)
        out.extend(inserts.get(i, []))
    src = "\n\n".join(out)

    supp = [
        "# Supplementary material {.unnumbered}", "",
        "Tables S5 to S7 and Figures S1 and S2 were moved to supplementary material to keep the "
        "main text within the journal's limit of six tables and figures combined; Table S8 reports "
        "the external validation in the OAUTHC clinical cohort and is the supplementary item the "
        "main text relies on most.", "",
    ]
    for label in ("Table S5", "Table S6", "Table S7"):
        supp += [f"**{label}.** {SUPP_CAPTIONS[label]}", "",
                 docx_table(SCIAF / "tables" / f"{label.replace(' ', '_')}.docx"), ""]
    supp += [f"**Table S8.** {SUPP_CAPTIONS['Table S8']}", "",
             docx_tables(SCIAF / "tables" / "Table_S8.docx"), ""]
    for label in ("Figure S1", "Figure S2"):
        path = SUPP_FIGURES[label[7:]]
        if not path.exists():
            raise SystemExit(f"missing artwork for {label}: {path}")
        supp += [f"**{label}.** {SUPP_CAPTIONS[label]}", "",
                 f"![]({path}){{#fig{label[7:]} width={FIG_WIDTH}}}", ""]

    return src.rstrip() + "\n" + "\n".join(supp)


def style_docx(path: Path) -> None:
    d = docx.Document(str(path))
    for sec in d.sections:
        p = sec.footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        fld = OxmlElement("w:fldSimple")
        fld.set(qn("w:instr"), "PAGE")
        run._r.addnext(fld)
        p.style.font.size = Pt(9)
        sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
        sec.left_margin = sec.right_margin = Cm(2.0)
        sec.top_margin = sec.bottom_margin = Cm(2.0)

    paras = d.paragraphs
    for i, p in enumerate(paras):
        if p._p.findall(".//" + qn("w:drawing")):
            p.paragraph_format.keep_with_next = True
            j = i + 1
            while j < len(paras) and not paras[j].text.strip() and j <= i + 2:
                paras[j].paragraph_format.keep_with_next = True
                j += 1
            if j < len(paras):
                paras[j].paragraph_format.keep_together = True

    from docx.text.paragraph import Paragraph

    last_par = None
    for child in d.element.body.iterchildren():
        if child.tag == qn("w:p"):
            if Paragraph(child, d).text.strip():
                last_par = child
        elif child.tag == qn("w:tbl") and last_par is not None:
            Paragraph(last_par, d).paragraph_format.keep_with_next = True
            last_par = None

    for tbl in d.tables:
        if tbl.rows:
            tr = tbl.rows[0]._tr
            trPr = tr.get_or_add_trPr()
            el = OxmlElement("w:tblHeader")
            el.set(qn("w:val"), "true")
            trPr.append(el)

    for tbl in d.tables:
        ncols = max(len(r.cells) for r in tbl.rows)
        size = 8.0 if ncols >= 8 else 8.5
        for row in tbl.rows:
            for cell in row.cells:
                for par in cell.paragraphs:
                    par.paragraph_format.space_after = Pt(0)
                    for run in par.runs:
                        run.font.size = Pt(size)

    if d.paragraphs:
        d.paragraphs[0].style = d.styles["Title"]
    d.core_properties.title = ("A Mamdani fuzzy inference framework for graded pure-tone "
                              "audiometric classification \u2014 Scientific African reading copy")
    d.core_properties.author = "Sanyaolu Ameye"
    d.save(str(path))


def main() -> int:
    md = build_source()
    src = SCIAF / "_reading_copy.md"
    src.write_text(md)

    pypandoc.convert_file(
        str(src), "docx", format="markdown+pipe_tables+raw_attribute",
        outputfile=str(SCIAF / "Reading_Copy.docx"),
        extra_args=[f"--reference-doc={REFDOC}", "--citeproc",
                    f"--bibliography={BIB}", f"--csl={CSL}",
                    f"--resource-path={ROOT}:{SCIAF}"],
    )
    src.rename(SCIAF / "Reading_Copy.md")
    style_docx(SCIAF / "Reading_Copy.docx")

    d = docx.Document(str(SCIAF / "Reading_Copy.docx"))
    print(f"Reading_Copy.docx  {(SCIAF / 'Reading_Copy.docx').stat().st_size/1024:.0f} KB | "
          f"images {len(d.inline_shapes)} | tables {len(d.tables)}")

    subprocess.run(["/opt/data/lo/soffice.sh", "--headless", "--convert-to", "pdf",
                    "Reading_Copy.docx", "--outdir", "."],
                   cwd=SCIAF, check=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                   timeout=600)
    print("Reading_Copy.pdf written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
