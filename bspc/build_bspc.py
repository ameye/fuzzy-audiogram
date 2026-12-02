#!/usr/bin/env python3
"""Build the BSPC submission DOCX files.

BSPC (Biomedical Signal Processing and Control) wants editable Word sources in a
single-column layout, numbered sections (1, 1.1, 1.1.1), numeric citations in
square brackets, no figures embedded in the manuscript, and highlights as a
separate file whose name contains "highlights".

Run:  python3 bspc/build_bspc.py
Writes: bspc/submission/{Manuscript_BSPC.docx,Highlights.docx,Cover_Letter.docx}
"""
import os
import shutil
from pathlib import Path

import docx
import pypandoc
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "submission"
REFDOC = ROOT / "manuscript" / "cmbp_reference.docx"
CSL = ROOT / "manuscript" / "elsevier-vancouver.csl"
BIB = HERE / "references_bspc.bib"

# pandoc resolves the YAML bibliography and the CSL relative to its working dir
os.chdir(HERE)

COMMON = [
    f"--reference-doc={REFDOC}",
    "--citeproc",
    f"--bibliography={BIB}",
    f"--csl={CSL}",
]


def build(src: Path, dst: Path, numbered: bool):
    args = list(COMMON)
    if numbered:
        args.append("--number-sections")
    pypandoc.convert_file(
        str(src), "docx", format="markdown+pipe_tables+raw_attribute",
        outputfile=str(dst), extra_args=args,
    )
    print(f"  built {dst.name}  ({dst.stat().st_size / 1024:.0f} KB)")


def build_highlights(dst: Path):
    """Highlights as real bulleted points.

    Pandoc drops list formatting for a bare list under a heading, and the Word
    style template carries no list styles, so the file is written directly: a
    bulleted paragraph is what the journal screenshots into the article page,
    not a plain line of text.
    """
    src = (HERE / "highlights.md").read_text(encoding="utf-8")
    points = [ln.lstrip("- ").strip()
              for ln in src.splitlines() if ln.strip().startswith("-")]
    if not 3 <= len(points) <= 5:
        raise SystemExit(f"highlights: {len(points)} bullets, journal allows 3-5")
    for pt in points:
        if len(pt) > 85:
            raise SystemExit(f"highlight exceeds 85 characters ({len(pt)}): {pt}")

    d = docx.Document(str(REFDOC))
    d.add_heading("Highlights", level=1)
    for pt in points:
        para = d.add_paragraph(f"\u2022\t{pt}")
        para.paragraph_format.left_indent = Cm(0.75)
        para.paragraph_format.first_line_indent = Cm(-0.75)
        para.paragraph_format.space_after = Cm(0.4)

    props = d.core_properties
    props.title = "Highlights"
    props.author = "Sanyaolu Ameye"
    d.save(str(dst))
    print(f"  built {dst.name}  ({len(points)} bullets, longest {max(len(p) for p in points)} chars)")


def normalise_manuscript(path: Path):
    """A4, 2.5 cm margins, title styled, page break before the abstract."""
    d = docx.Document(str(path))
    for s in d.sections:
        s.page_width, s.page_height = Cm(21.0), Cm(29.7)
        s.left_margin = s.right_margin = Cm(2.5)
        s.top_margin = s.bottom_margin = Cm(2.5)

    # the first paragraph is the article title
    title = d.paragraphs[0]
    title.style = d.styles["Title"]
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT

    # the title page stands alone: break before the Abstract heading
    for p in d.paragraphs:
        if p.text.strip() == "Abstract" and p.style.name.startswith("Heading"):
            p.paragraph_format.page_break_before = True
            break

    props = d.core_properties
    props.title = ("A Mamdani fuzzy inference framework for graded pure-tone "
                   "audiometric classification")
    props.author = "Sanyaolu Ameye"
    props.subject = "Biomedical Signal Processing and Control"
    props.keywords = ("audiometry; fuzzy inference; Ruspini partition; hearing loss; "
                      "interpretable classification; clinical decision support; NHANES")
    d.save(str(path))


def main():
    OUT.mkdir(parents=True, exist_ok=True)

    build(HERE / "manuscript_bspc.qmd", OUT / "Manuscript_BSPC.docx", numbered=True)
    normalise_manuscript(OUT / "Manuscript_BSPC.docx")

    build_highlights(OUT / "Highlights.docx")
    build(HERE / "cover_letter.md", OUT / "Cover_Letter.docx", numbered=False)

    shutil.copy2(BIB, OUT / "references_bspc.bib")
    print("  copied references_bspc.bib")


if __name__ == "__main__":
    main()
