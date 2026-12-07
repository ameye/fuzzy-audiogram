#!/usr/bin/env python3
"""Build a reading copy of the AIIM manuscript: text, figures, tables, supplement.

The submission package keeps artwork and tables separate because the journal
requires it, which makes it useless for actually reading the paper. This interleaves
them: each figure and table lands immediately after the paragraph that first cites
it, and the supplementary material is appended at the end. Not a word of the
manuscript changes.

    python scripts/build_reading_copy_aiim.py

Writes manuscript/aiim/Reading_Copy.{md,docx,pdf}
"""
from __future__ import annotations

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
AIIM = ROOT / "manuscript" / "aiim"
SRC = AIIM / "manuscript_aiim.qmd"
REFDOC = ROOT / "manuscript" / "cmbp_reference.docx"
CSL = AIIM / "elsevier-vancouver.csl"
BIB = AIIM / "references_bspc.bib"
FIG_WIDTH = "16cm"

# Figure 2 is the two-panel Bland-Altman + borderline composite from the typeset
# artwork; figures 3 and 5 are the decision curves generated for this version.
FIGURES = {
    1: ROOT / "bspc/submission/figures/Figure_1.png",
    2: ROOT / "bspc/submission/figures/Figure_2.png",
    3: ROOT / "figures/fig_dca_nri.png",
    4: ROOT / "bspc/submission/figures/Figure_4.png",
    5: ROOT / "figures/fig_dca_selfreport.png",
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


def csv_table(path: Path) -> str:
    import csv

    rows = list(csv.reader(open(path, encoding="utf-8")))
    md = ["| " + " | ".join(rows[0]) + " |",
          "|" + "|".join(["---"] * len(rows[0])) + "|"]
    md += ["| " + " | ".join(r) + " |" for r in rows[1:]]
    return "\n".join(md)



def table5_compact() -> str:
    """Table 5 with the same numbers in eight columns.

    Twelve columns cannot be set on an A4 text measure without breaking words; the
    submitted Table 5 keeps one column per statistic, and this is the same data with
    the confidence intervals folded into the point-estimate cells. Nothing is
    dropped except the separate prevalence column, which is shown beside the count.
    """
    import csv

    rows = list(csv.DictReader(open(AIIM / "Table_5.csv", encoding="utf-8")))
    short = {
        "Reference grade, ears: any loss (PTA-4 > 25 dB)": "Reference grade: any loss",
        "Reference grade, ears: moderate or worse (PTA-4 > 40 dB)": "Reference grade: moderate or worse",
        "Self-reported difficulty, persons (AUQ054/AUQ130 ≥ 3)": "Self-reported difficulty",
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
    md.append("*Confidence intervals in parentheses. The submitted Table 5 carries one column "
              "per statistic; this is the same data set to the page width. p_t is the threshold "
              "probability at which net benefit is reported.*")
    return "\n".join(md)



def supp_section(name: str) -> str:
    """Return the lead-in prose and the pipe table of one supplementary section.

    Splitting on the heading, as an earlier version did, cut the section at the
    first '---' row separator of the markdown table, which left the header row
    orphaned and printed the rest as literal pipes.
    """
    text = (AIIM / "Supplementary_Tables_S3_S4.md").read_text()
    start = text.index(f"## Table {name}")
    nxt = text.find("\n## ", start + 1)
    section = text[start: nxt if nxt != -1 else len(text)]
    lines = section.splitlines()
    lead = [ln for ln in lines[1:] if ln.strip() and not ln.startswith("|")]
    tbl = [ln for ln in lines if ln.startswith("|")]
    if not tbl:
        raise SystemExit(f"no table found for supplementary section {name}")
    # Lead-in lines are hard-wrapped in the source; join them so the paragraph sets
    # as one block rather than as ragged half-lines.
    return "\n\n".join([" ".join(lead), "\n".join(tbl)])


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

    # The collected tables and caption list go inline, so drop both sections. They
    # sit after the reference list, so the section end is the next top-level heading,
    # not the References heading.
    for start_marker in ("# Tables {.unnumbered}", "# Figure captions {.unnumbered}"):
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

    for n in range(1, 7):
        tbl = table5_compact() if n == 5 else docx_table(AIIM / "tables" / f"Table_{n}.docx")
        attach(f"Table {n}", f"{caps[f'Table {n}']}\n\n{tbl}\n")

    for n, path in FIGURES.items():
        if not path.exists():
            raise SystemExit(f"missing artwork for Figure {n}: {path}")
        # Empty alt text: pandoc turns a non-empty alt into its own caption
        # paragraph, which breaks the keep-with-next chain and prints a stray label.
        img = f"![]({path}){{#fig{n} width={FIG_WIDTH}}}"
        attach(f"Figure {n}", f"{img}\n\n{caps[f'Figure {n}']}\n", skip_prefix="![")

    out: list[str] = []
    for i, b in enumerate(blocks):
        out.append(b)
        out.extend(inserts.get(i, []))
    src = "\n\n".join(out)

    s3 = supp_section("S3")
    s4 = supp_section("S4")

    supp = f"""
# Supplementary material {{.unnumbered}}

**Table S1.** Ruspini partition parameters fitted on the training partition.

{csv_table(AIIM / "Table_S1.csv")}

The trapezoid [a, b, c, d] is the membership function for that category, with the core at
[b, c] held at the empirical P25 and P75 and shoulders set so adjacent functions are
complementary. Transition bands and 0.5 crossovers are geometric consequences of the
parameters; the calibrated label cut points are fitted separately and are not the crossovers.

**Table S2.** Threshold arrays for the four synthetic archetypes of Figure 4, with the
pure-tone average used by the severity rules.

{csv_table(AIIM / "Table_S2.csv")}

Cases are synthetic illustrations, not records from the analysis cohort. Frequencies are
those recorded in the NHANES audiometry files; PTA-4 is the mean of 500, 1000, 2000 and 4000 Hz.
Case D is asymmetric and is listed per ear.

**Table S3.** TRIPOD+AI checklist, with the location of every item in the manuscript.

{s3}

**Table S4.** PROBAST+AI appraisal of this model, as a reader would apply it.

{s4}
"""
    return src.rstrip() + "\n" + supp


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

    # A figure that ends one page with its caption at the top of the next is worse
    # than no figure, so the image paragraph keeps the caption with it.
    # keepNext binds a paragraph to the one that follows it, and pandoc leaves a
    # blank paragraph between the image and its caption, so the blank has to carry
    # the binding as well or the pair splits across a page break.
    paras = d.paragraphs
    for i, p in enumerate(paras):
        if p._p.findall(".//" + qn("w:drawing")):
            p.paragraph_format.keep_with_next = True
            j = i + 1
            while j < len(paras) and not paras[j].text.strip() and j <= i + 2:
                paras[j].paragraph_format.keep_with_next = True
                j += 1
            # The caption itself must not split across the page break either: keeping
            # the image with only the caption's first line still truncates the sentence.
            if j < len(paras):
                paras[j].paragraph_format.keep_together = True

    # Keep each table caption with its table rather than leaving the caption alone at
    # the foot of a page.
    from docx.text.paragraph import Paragraph

    last_par = None
    for child in d.element.body.iterchildren():
        if child.tag == qn("w:p"):
            # Skip pandoc's empty spacer paragraphs: binding one of those to the
            # table leaves the caption stranded on the previous page.
            if Paragraph(child, d).text.strip():
                last_par = child
        elif child.tag == qn("w:tbl") and last_par is not None:
            Paragraph(last_par, d).paragraph_format.keep_with_next = True
            last_par = None

    # Repeat the header row when a long table (S3, S4) runs over a page.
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

    # The PROBAST+AI table is longer than a page remainder, so LibreOffice will not
    # honour keep-with-next for it; start the caption on a fresh page instead.
    for par in d.paragraphs:
        if par.text.strip().startswith("Table S4."):
            par.paragraph_format.page_break_before = True

    if d.paragraphs:
        d.paragraphs[0].style = d.styles["Title"]
    d.core_properties.title = ("A Mamdani fuzzy inference framework for graded pure-tone "
                              "audiometric classification — reading copy")
    d.core_properties.author = "Sanyaolu Ameye"
    d.save(str(path))


def main() -> int:
    md = build_source()
    src = AIIM / "_reading_copy.md"
    src.write_text(md)

    pypandoc.convert_file(
        str(src), "docx", format="markdown+pipe_tables+raw_attribute",
        outputfile=str(AIIM / "Reading_Copy.docx"),
        extra_args=[f"--reference-doc={REFDOC}", "--citeproc",
                    f"--bibliography={BIB}", f"--csl={CSL}",
                    f"--resource-path={ROOT}:{AIIM}"],
    )
    src.rename(AIIM / "Reading_Copy.md")
    style_docx(AIIM / "Reading_Copy.docx")

    d = docx.Document(str(AIIM / "Reading_Copy.docx"))
    print(f"Reading_Copy.docx  {(AIIM / 'Reading_Copy.docx').stat().st_size/1024:.0f} KB | "
          f"images {len(d.inline_shapes)} | tables {len(d.tables)}")

    env = {"LD_LIBRARY_PATH": "/opt/data/lo/opt/libreoffice25.8/program:"
                             "/opt/data/lo/usr/lib/x86_64-linux-gnu",
           "HOME": "/tmp", "PATH": "/usr/local/bin:/usr/bin:/bin"}
    subprocess.run(["/opt/data/lo/opt/libreoffice25.8/program/soffice", "--headless",
                    "--convert-to", "pdf", "Reading_Copy.docx", "--outdir", "."],
                   cwd=AIIM, env=env, check=True,
                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=600)
    print("Reading_Copy.pdf written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
