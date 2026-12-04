#!/usr/bin/env python3
"""Build a single reading copy: text, figures, tables and supplement in one file.

The submission package keeps figures, tables and supplementary files separate
because the journal requires it. That makes the package unusable for actually
reading the paper, so this script interleaves them: each figure and table lands
after the paragraph that first cites it, and the supplementary material is
appended at the end.

Word is the target because the equations are native OMML. The host has no
LibreOffice or LaTeX, so a PDF with correct maths cannot be produced here.

Run:  python3 bspc/build_reading_copy.py
Writes: bspc/submission/Reading_Copy.docx
"""
import csv
import os
import re
from pathlib import Path

import docx
import pypandoc
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SUB = HERE / "submission"
OUT = SUB / "Reading_Copy.docx"
REFDOC = ROOT / "manuscript" / "cmbp_reference.docx"
CSL = ROOT / "manuscript" / "elsevier-vancouver.csl"
BIB = HERE / "references_bspc.bib"

FIGDIR = SUB / "figures"
FIG_WIDTH = "16cm"


def split_tables():
    """Return {n: (caption, table_markdown, note)} from tables.md."""
    src = (HERE / "tables.md").read_text(encoding="utf-8")
    body = src.split("---", 2)[2]
    parts = re.split(r"^## Table (\d)\s*$", body, flags=re.M)
    out = {}
    for i in range(1, len(parts), 2):
        num = int(parts[i])
        lines = parts[i + 1].strip().splitlines()
        caption = lines[0].strip()
        rest = "\n".join(lines[1:]).strip()
        table, _, note = rest.partition("\n\nNote.")
        out[num] = (caption, table.strip(), ("Note." + note).strip() if note else "")
    return out


def csv_table(path, width=8):
    rows = list(csv.reader(open(path, encoding="utf-8")))
    header, body = rows[0], rows[1:]
    md = ["| " + " | ".join(header) + " |",
          "|" + "|".join(["---"] * len(header)) + "|"]
    md += ["| " + " | ".join(f"{c}" for c in r) + " |" for r in body]
    return "\n".join(md)


def build_source():
    src = (HERE / "manuscript_bspc.qmd").read_text(encoding="utf-8")
    cells = split_tables()

    # capture the figure captions before the caption section is dropped
    fig_caps = {}
    for line in src.splitlines():
        m = re.match(r"\*\*Figure ([1-4])\.\*\*", line.strip())
        if m and m.group(1) not in fig_caps:
            fig_caps[m.group(1)] = line.strip()

    # Drop the collected tables section and the caption list: both go inline.
    # Note the file order — References sits BEFORE these two sections, so cutting
    # to "# References" would duplicate the whole bibliography.
    start = src.index("# Tables {.unnumbered}")
    end = src.index("# Figure captions {.unnumbered}")
    src = src[:start] + src[end:]
    src = src[:src.index("# Figure captions {.unnumbered}")].rstrip() + "\n"

    blocks = [b for b in src.split("\n\n")]
    inserts = {}
    for n in (1, 2, 3, 4):
        pat = re.compile(rf"(?<![\w])Table {n}(?![\d])")
        for i, b in enumerate(blocks):
            if pat.search(b) and not b.lstrip().startswith("|"):
                cap, table, note = cells[n]
                block = f"{cap}\n\n{table}"
                if note:
                    block += f"\n\n{note}"
                inserts.setdefault(i, []).append(block)
                break

    for n in (1, 2, 3, 4):
        pat = re.compile(rf"(?<![\w])Figure {n}(?![\d])")
        for i, b in enumerate(blocks):
            if pat.search(b) and not b.startswith("!["):
                cap = fig_caps[str(n)]
                img = (f"![Figure {n}](figures/Figure_{n}.png)"
                       f"{{#fig{n} width={FIG_WIDTH}}}")
                inserts.setdefault(i, []).append(f"{img}\n\n{cap}")
                break

    out = []
    for i, b in enumerate(blocks):
        out.append(b)
        for extra in inserts.get(i, []):
            out.append(extra)
    src = "\n\n".join(out)

    supp = f"""
# Supplementary material {{.unnumbered}}

**Table S1.** Ruspini partition parameters fitted on the training partition.

{csv_table(SUB / "Table_S1.csv")}

The trapezoid [a, b, c, d] is the membership function for that category, with the core at
[b, c] held at the empirical P25 and P75 and shoulders set so adjacent functions are
complementary. Transition bands and 0.5 crossovers are geometric consequences of the
parameters; the calibrated label cut points are fitted separately and are not the crossovers.

**Table S2.** Threshold arrays for the four synthetic archetypes of Figure 4, with the
pure-tone average used by the severity rules.

{csv_table(SUB / "Table_S2.csv")}

Cases are synthetic illustrations, not records from the analysis cohort. Frequencies are those
recorded in the NHANES audiometry files; PTA-4 is the mean of 500, 1000, 2000 and 4000 Hz.
Case D is asymmetric and is listed per ear.

![Figure S1](Figure_S1.png){{#figs1 width={FIG_WIDTH}}}

**Figure S1.** Temporal tracking under ototoxic drift. Serial audiograms (a) and the
resulting FAI trajectory (b). Circles mark timepoints where the fuzzy-adapted ASHA shift
criteria flag a significant change. Illustrative only: the cohort is repeated cross-sectional,
so no longitudinal audiometric sub-cohort exists in these data.
"""
    return src.rstrip() + "\n" + supp


def add_page_number_footer(path):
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
        sec.left_margin = sec.right_margin = Cm(2.2)
        sec.top_margin = sec.bottom_margin = Cm(2.2)
    d.paragraphs[0].style = d.styles["Title"]
    d.core_properties.title = ("A Mamdani fuzzy inference framework for graded pure-tone "
                              "audiometric classification — reading copy")
    d.core_properties.author = "Sanyaolu Ameye"
    d.save(str(path))


def main():
    md = build_source()
    src = HERE / "_reading_copy.md"
    src.write_text(md, encoding="utf-8")

    os.chdir(SUB)
    pypandoc.convert_file(
        str(src), "docx", format="markdown+pipe_tables+raw_attribute",
        outputfile=str(OUT),
        extra_args=[
            f"--reference-doc={REFDOC}",
            "--citeproc", f"--bibliography={BIB}", f"--csl={CSL}",
            "--number-sections",
            "--resource-path=.:figures",
        ],
    )
    src.unlink()
    add_page_number_footer(OUT)

    d = docx.Document(str(OUT))
    print(f"  Reading_Copy.docx  {OUT.stat().st_size/1024:.0f} KB")
    print(f"  inline images: {len(d.inline_shapes)}  tables: {len(d.tables)}  "
          f"paragraphs: {len(d.paragraphs)}")


if __name__ == "__main__":
    main()
