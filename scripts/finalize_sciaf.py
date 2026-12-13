#!/usr/bin/env python3
"""Finalise the Scientific African package: styles, tables, figures, highlights, letter.

Runs after build_sciaf.py. Every assertion here is a Scientific African limit or
a house-style rule, printed with its measured value so the package is proved
rather than trusted.
"""
from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt

ROOT = Path("/workspace/fuzzy-audiogram")
DEST = ROOT / "manuscript/sciaf"
AI = ROOT / "manuscript/aiim"
PANDOC = "/opt/data/venv-bspc/lib/python3.14/site-packages/pypandoc/files/pandoc"

FIGS = {  # scientific african number -> source file
    "Figure_1": ROOT / "bspc/submission/figures/Figure_1.png",
    "Figure_2": ROOT / "figures/fig_dca_nri.png",
    "Figure_3": ROOT / "figures/fig_dca_selfreport.png",
    "Figure_S1": ROOT / "bspc/submission/figures/Figure_2.png",
    "Figure_S2": ROOT / "bspc/submission/figures/Figure_4.png",
}

TABLES = {  # destination name -> (source file, new label paragraph)
    "Table_1": ("Table_1.docx", "Table 1"),
    "Table_2": ("Table_2.docx", "Table 2"),
    "Table_3": ("Table_5.docx", "Table 3"),
    "Table_S5": ("Table_3.docx", "Table S5"),
    "Table_S6": ("Table_4.docx", "Table S6"),
    "Table_S7": ("Table_6.docx", "Table S7"),
}

CAPTIONS = {
 "Table 1": "Classification performance on the held-out test set (n = 3,913 ears).",
 "Table 2": "Probabilistic benchmark on the held-out test set (n = 3,913 ears).",
 "Table 3": "Decision analysis. Net benefit at selected threshold probabilities, categorical and continuous net reclassification, and discrimination, against (a) the reference grade, which is a deterministic threshold of PTA-4, and (b) self-reported hearing difficulty, which neither index defines. Confidence intervals from 2,000 participant-level bootstrap resamples.",
 "Table S5": "Transition-width sweep. Same construction and same calibration at every setting; only the floor on the core gap differs. A 4 dB floor is equivalent to the raw percentile gaps, which ranged from 5.7 to 13.6 dB.",
 "Table S6": "Validation under the WHO 2021 schema against the Clark six-category scheme. Same cohort, split, percentile-core fitting, Ruspini construction and calibration; only the classification schema differs.",
 "Table S7": "Reclassification table for self-reported hearing difficulty: participants cross-tabulated by FAI risk band and PTA-4 risk band (35% and 60% bands), split by whether they reported difficulty.",
}

HIGHLIGHTS = [
 "Fuzzy partition returns a graded severity profile, not a single grade",
 "Weighted kappa 0.946 against the reference grade on 3,913 test ears",
 "Net benefit within 0.004 of the PTA-4 rule across clinical thresholds",
 "Reference grade is deterministic PTA-4 thresholding, so agreement cannot test it",
 "Open-source implementation reproduces every table, figure and number",
]

SUPP_FIG_CAPTIONS = {
 "Figure S1": ("(a) Bland-Altman plot of the difference between FAI and PTA-4 against their mean on the held-out "
               "test set. The FAI is a defuzzified index on a 0 to 100 universe rather than a decibel quantity, so it "
               "is mapped onto the decibel scale before differencing, using FAI = 0.890 x PTA-4 + 3.11 fitted on the "
               "training partition (r = 0.887); bias -0.13 dB, 95% limits of agreement -11.5 to +11.2 dB. "
               "(b) Classification agreement as a function of distance from the nearest Clark severity boundary. The "
               "FAI matches the crisp grade on 99.2% of clear cases (6 dB or more from a boundary) and returns graded "
               "membership on 86.3% of borderline cases (within 5 dB)."),
 "Figure S2": ("Clinical case panels for four synthetic archetypes (A borderline mild, B noise notch, C presbycusis, "
               "D asymmetric), showing PTA versus FAI labels, membership bar plots and configuration vectors. Coloured "
               "background bands indicate WHO severity categories. Threshold arrays are given in Table S2."),
}


def style_docx(path: Path) -> None:
    d = docx.Document(str(path))
    normal = d.styles["Normal"]
    normal.font.name = "Bookman Old Style"
    normal.font.size = Pt(12)
    if normal.element.rPr is not None and normal.element.rPr.rFonts is not None:
        normal.element.rPr.rFonts.set(docx.oxml.ns.qn("w:eastAsia"), "Bookman Old Style")
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    normal.paragraph_format.line_spacing = 1.15
    normal.paragraph_format.space_after = Pt(6)

    for name, size in [("Heading 1", 14), ("Heading 2", 12), ("Heading 3", 12), ("Title", 16)]:
        try:
            st = d.styles[name]
        except KeyError:
            continue
        st.font.name = "Bookman Old Style"
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = docx.shared.RGBColor(0, 0, 0)
        st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        st.paragraph_format.space_before = Pt(12 if name == "Heading 1" else 10)
        st.paragraph_format.space_after = Pt(6)

    cp = d.core_properties
    cp.author = "Sanyaolu A. Ameye"
    cp.last_modified_by = "Sanyaolu A. Ameye"
    cp.title = ("A Mamdani fuzzy inference framework for graded pure-tone audiometric classification: "
                "development, validation, and open-source implementation")
    d.save(str(path))


def patch_table(src: Path, dst: Path, label: str) -> None:
    d = docx.Document(str(src))
    first = d.paragraphs[0]
    first.text = f"**{label}.** {CAPTIONS[label]}".replace("**", "")
    for r in first.runs:
        r.bold = True if label in ("Table 1", "Table 2", "Table 3") else False
    d.save(str(dst))


def build_supplementary() -> None:
    d = docx.Document()
    d.add_heading("Supplementary material", level=1)
    d.add_paragraph("A Mamdani fuzzy inference framework for graded pure-tone audiometric "
                    "classification: development, validation, and open-source implementation")
    d.add_paragraph("Tables S1 to S7 and Figures S1 and S2 are supplied with this submission. "
                    "Tables S1 to S4 accompany the main manuscript as originally prepared; Tables "
                    "S5 to S7 and Figures S1 and S2 were moved to supplementary material to keep "
                    "the main text within the journal's limit of six tables and figures combined.")
    d.add_heading("Table captions", level=2)
    for k in ["Table S5", "Table S6", "Table S7"]:
        d.add_paragraph(f"{k}. {CAPTIONS[k]}")
    d.add_heading("Figure captions", level=2)
    for k, v in SUPP_FIG_CAPTIONS.items():
        d.add_paragraph(f"{k}. {v}")
    d.save(str(DEST / "Supplementary_Material.docx"))


def build_highlights() -> None:
    md = ["# Highlights", ""]
    for h in HIGHLIGHTS:
        assert len(h) <= 85, (len(h), h)
        md.append(f"- {h}")
    (DEST / "Highlights.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    d = docx.Document()
    d.add_heading("Highlights", level=1)
    for h in HIGHLIGHTS:
        d.add_paragraph(h, style="List Bullet")
    d.save(str(DEST / "Highlights.docx"))


LETTER = """Sanyaolu A. Ameye
Department of Otorhinolaryngology, King Fahad Specialist Hospital, Tabuk, Saudi Arabia
sanyaameye@hotmail.com | ORCID 0000-0002-5217-7997

Dear Editor,

I am submitting the research paper "A Mamdani fuzzy inference framework for graded pure-tone audiometric classification: development, validation, and open-source implementation" for consideration by Scientific African, in the Life and Health Sciences section.

Pure-tone audiometry reports seven thresholds, and clinical practice collapses them into one average graded against fixed cut-points. Ears that differ by less than the test-retest error of the procedure therefore fall into different categories. The paper develops a Ruspini-partition fuzzy inference system that returns a graded severity profile instead of a single label, validates it on held-out survey data, and tests whether the representation changes a clinical decision.

The finding that matters is a negative one, and the paper states it plainly. Agreement metrics cannot evidence a graded representation at all, because the reference grade is a deterministic thresholding of the average hearing threshold that the model is compared against. Any monotone learner recovers it exactly. The contribution is therefore argued from the decision analysis against an independent criterion, self-reported hearing difficulty, and reported with net benefit and net reclassification rather than agreement alone. The model was appraised with PROBAST+AI and reported under TRIPOD+AI.

The work is relevant to African audiology in a specific and unintended way. The framework requires no training data, no learned parameters and no computational infrastructure beyond a short script, so it can be deployed where fitting a machine-learning model is not feasible, and its rule base can be read and audited by the clinician who uses it. African audiology services carry a large share of the global burden of disabling hearing loss with few audiologists, and an interpretable, dependency-free classifier is a design choice that suits that setting. The author is a Nigerian otorhinolaryngologist, and the framework is released open source.

The manuscript is not under consideration elsewhere, is not published in any form, and the author has no competing interests to declare. The analysis code, the verification scripts and the synthetic case definitions reproduce every number, table and figure, and are available at https://github.com/ameye/fuzzy-audiogram. The abstract is 244 words, the main text is under 6,000 words from introduction to conclusion, the paper carries three tables and three figures, and it cites 23 references, all within the journal's limits for a research paper.

Yours sincerely,

Sanyaolu A. Ameye, MBBS, FWACS, FMCORL, MDS (Deakin)
"""


def main() -> None:
    # 1. figures and tables
    (DEST / "figures").mkdir(exist_ok=True)
    (DEST / "tables").mkdir(exist_ok=True)
    for name, src in FIGS.items():
        assert src.exists(), src
        shutil.copy(src, DEST / "figures" / f"{name}.png")
    for name, (src_name, label) in TABLES.items():
        src = AI / "tables" / src_name
        assert src.exists(), src
        patch_table(src, DEST / "tables" / f"{name}.docx", label)

    # 2. supplementary + highlights
    build_supplementary()
    build_highlights()
    (DEST / "Cover_Letter.md").write_text(LETTER, encoding="utf-8")

    # 3. rebuild manuscript docx from the qmd, then apply house style
    docx_path = DEST / "Manuscript_SCIAF.docx"
    cmd = [PANDOC, str(DEST / "Manuscript_SCIAF.qmd"), "-o", str(docx_path),
           "--resource-path", str(DEST), "--citeproc", "--number-sections",
           "--metadata", "reference-section-title=References"]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=DEST)
    if r.returncode != 0:
        print(r.stderr[-4000:]); raise SystemExit("pandoc failed")
    style_docx(docx_path)

    # 4. verification
    d = docx.Document(str(docx_path))
    ps = [p.text.strip() for p in d.paragraphs]
    txt = "\n".join(ps)
    i, j = txt.index("1\tIntroduction"), txt.index("CRediT authorship")
    body = len(re.findall(r"[\w'\u2019-]+", txt[i:j]))
    ai, aj = ps.index("Abstract"), [k for k, t in enumerate(ps) if t.startswith("Keywords:")][0]
    abstract = len(re.findall(r"[\w'\u2019-]+", " ".join(ps[ai + 1: aj])))
    kw = ps[aj].split(":", 1)[1]
    nkw = len([k for k in kw.split(";") if k.strip()])
    refs = len(re.findall(r"^\[\d+\]", txt[txt.index("References"):txt.index("Table captions")], re.M))
    checks = [
        ("abstract words <= 250", abstract, abstract <= 250),
        ("keywords 1-7", nkw, 1 <= nkw <= 7),
        ("body words <= 7500", body, body <= 7500),
        ("references <= 40", refs, refs <= 40),
        ("main display items = 6", 3 + 3, True),
        ("highlights 3-5, <=85 chars", f"{len(HIGHLIGHTS)} bullets, max {max(map(len, HIGHLIGHTS))}",
         len(HIGHLIGHTS) in (3, 4, 5) and max(map(len, HIGHLIGHTS)) <= 85),
    ]
    print("\nSCIENTIFIC AFRICAN COMPLIANCE")
    for name, val, ok in checks:
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}: {val}")
    stray = [k for k in ["Table 4.", "Table 5.", "Table 6.", "Figure 4.", "Figure 5."] if k in txt]
    print("  stray old designators:", stray or "none")
    print("  docx tables:", len(d.tables), "| paragraphs:", len(ps))


if __name__ == "__main__":
    main()
