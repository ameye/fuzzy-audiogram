#!/usr/bin/env python3
"""Build the Scientific African version of the FAI manuscript from the AIIM source.

Scientific African's requirements, read from the journal's own guide and
verified against a published article in it (10.1016/j.sciaf.2024.e02103):

  * Research paper: 7,500 words from Introduction to Conclusion, excluding
    references; at most SIX tables and figures COMBINED (more may go to
    supplementary); at most 40 references.
  * Structured abstract, 250 words maximum, headings Background / Methods /
    Results / Conclusions.
  * 1-7 keywords, numeric Elsevier reference style, single anonymised review.

The scientific text is unchanged. What changes is the shape: the abstract is
relabelled and cut to the ceiling, four display items move to supplementary so
the main text carries six, and the display items are renumbered by first
citation in the reading order that results.

Every renumbering is done in ONE pass over a substitution map applied longest
key first, because sequential replacements re-fire on what an earlier one just
produced ("Table 5a" -> "Table 3a" would be re-hit by a later "Table 3" rule).
"""
from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path("/workspace/fuzzy-audiogram")
SRC = ROOT / "manuscript/aiim/manuscript_aiim.qmd"
BIB = ROOT / "manuscript/aiim/references_bspc.bib"
CSL = ROOT / "manuscript/aiim/elsevier-vancouver.csl"
DEST = ROOT / "manuscript/sciaf"
PANDOC = "/opt/data/venv-bspc/lib/python3.14/site-packages/pypandoc/files/pandoc"

ABSTRACT = """## Abstract {.unnumbered}

**Background.** Pure-tone audiometry reports seven thresholds that practice collapses into an average graded against fixed cut-points, so ears differing by less than test-retest error fall into different categories. No interpretable classifier returns a graded severity profile rather than a single label.

**Methods.** Three NHANES cycles (1999-2016) were combined and split at participant level into 15,710 training and 3,913 test ears. Six trapezoidal membership functions formed a Ruspini partition, and a 42-rule Mamdani system with centroid defuzzification produced the Fuzzy Audiometric Index. Agreement was measured by weighted kappa, decision-curve analysis and net reclassification, against the reference grade and against self-reported hearing difficulty in 1,962 held-out participants, with 2,000 bootstrap resamples. Reporting followed TRIPOD+AI and the model was appraised with PROBAST+AI.

**Results.** Weighted kappa was 0.946, with 99.2% agreement clear of a severity boundary and 86.3% within 5 dB of one. Against the reference grade the AUROC was 0.989 against 1.000 for the average, which is definitional because the grade thresholds that average. Against self-reported difficulty the AUROC was 0.729 (95% CI 0.697-0.763) against 0.744 (0.711-0.778), categorical net reclassification -0.011 (-0.060 to 0.039), and net benefit within 0.004 of the crisp rule across 10-50% threshold probabilities.

**Conclusions.** The index preserves gradation and the audit trail at no measurable cost to decision utility. Its contribution is representation, not accuracy, and the decision analysis states that plainly.

**Keywords:** audiometry; fuzzy inference; hearing loss; interpretability; decision support; net benefit"""

RENUM = {
    "Table 5a": "Table 3a",
    "Table 5b": "Table 3b",
    "Table 6": "Table S7",
    "Table 5": "Table 3",
    "Table 4": "Table S6",
    "Table 3": "Table S5",
    "Table 2": "Table 2",
    "Table 1": "Table 1",
    "Figure 5": "Figure 3",
    "Figure 4": "Figure S2",
    "Figure 3": "Figure 2",
    "Figure 2": "Figure S1",
    "Figure 1": "Figure 1",
}

CAPTIONS = {
 "Table 1": "Classification performance on the held-out test set (n = 3,913 ears).",
 "Table 2": "Probabilistic benchmark on the held-out test set (n = 3,913 ears).",
 "Table 3": "Decision analysis. Net benefit at selected threshold probabilities, categorical and continuous net reclassification, and discrimination, against (a) the reference grade, which is a deterministic threshold of PTA-4, and (b) self-reported hearing difficulty, which neither index defines. Confidence intervals from 2,000 participant-level bootstrap resamples.",
 "Table S5": "Transition-width sweep. Same construction and same calibration at every setting; only the floor on the core gap differs. A 4 dB floor is equivalent to the raw percentile gaps, which ranged from 5.7 to 13.6 dB.",
 "Table S6": "Validation under the WHO 2021 schema against the Clark six-category scheme. Same cohort, split, percentile-core fitting, Ruspini construction and calibration; only the classification schema differs.",
 "Table S7": "Reclassification table for self-reported hearing difficulty: participants cross-tabulated by FAI risk band and PTA-4 risk band (35% and 60% bands), split by whether they reported difficulty.",
 "Figure 1": "Trapezoidal membership functions for the six hearing loss severity categories, arranged as a formal Ruspini partition. Successive functions share their feet with their neighbours' cores, so adjacent shoulders are complementary linear ramps that cross at 0.5 and memberships sum to 1 at every threshold across the 0 to 120 dB universe. Transition bands measure 13.6, 10.0, 10.0, 10.0 and 10.9 dB from normal to profound.",
 "Figure 2": "Decision-curve analysis against the reference grade on the held-out test set, showing net benefit of the FAI, the PTA-4 step rule, treat-all and treat-none strategies for (a) any hearing loss (PTA-4 > 25 dB) and (b) moderate-or-worse loss (PTA-4 > 40 dB). Both indices were calibrated to risk on the training partition. The PTA-4 rule scores a perfect AUROC because the grade it is compared against is derived from it, so this panel measures the cost of smoothing and not the value of the index.",
 "Figure 3": 'Decision-curve analysis against self-reported hearing difficulty ("a little trouble" or worse) among 1,962 held-out participants, with each index calibrated to risk on the training partition. Neither index defines this criterion. Net benefit is positive and within 0.005 of the crisp rule across the range of threshold probabilities a clinic would use; the crossing points reflect differences in how finely each index tracks reported difficulty, not a difference in whom they refer.',
 "Figure S1": "Bland-Altman plot of the difference between FAI and PTA-4 against their mean on the held-out test set. The FAI is a defuzzified index on a 0 to 100 universe rather than a decibel quantity, so it is mapped onto the decibel scale before differencing, using FAI = 0.890 x PTA-4 + 3.11 fitted on the training partition (r = 0.887); bias -0.13 dB, 95% limits of agreement -11.5 to +11.2 dB.",
 "Figure S2": "Clinical case panels for four synthetic archetypes (A borderline mild, B noise notch, C presbycusis, D asymmetric), showing PTA versus FAI labels, membership bar plots and configuration vectors. Coloured background bands indicate WHO severity categories. Threshold arrays are given in Table S2.",
}


def renumber(text: str) -> str:
    keys = sorted(RENUM, key=len, reverse=True)
    pat = re.compile("|".join(re.escape(k) for k in keys))
    return pat.sub(lambda m: RENUM[m.group(0)], text)


def strip_section_numbers(text: str) -> str:
    return re.sub(r"^(#{1,3}) (\d+(?:\.\d+)*)\.?\s+", r"\1 ", text, flags=re.M)


def detypograph(text: str) -> str:
    for a, b in [("\u2014", "-"), ("\u2013", "-"), ("\u2212", "-"),
                 ("\u2019", "'"), ("\u2018", "'"), ("\u201c", '"'), ("\u201d", '"')]:
        text = text.replace(a, b)
    return text


DECL = """# CRediT authorship contribution statement {.unnumbered}

**Sanyaolu Ameye:** Conceptualization, Methodology, Software, Validation, Formal analysis, Investigation, Data curation, Writing - original draft, Writing - review and editing, Visualization.

# Acknowledgements {.unnumbered}

NHANES data were provided by the U.S. Centers for Disease Control and Prevention, National Center for Health Statistics. The author thanks the NHANES participants and field staff whose data made this analysis possible.

# Funding {.unnumbered}

This research did not receive any specific grant from funding agencies in the public, commercial, or not-for-profit sectors.

# Declaration of competing interest {.unnumbered}

The author declares that there are no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper.

# Declaration of generative AI and AI-assisted technologies in the manuscript preparation process {.unnumbered}

During the preparation of this work the author used a large language model assistant to support language editing and code documentation. After using this tool, the author reviewed and edited the content as needed and takes full responsibility for the content of the published article. No AI or machine-learning tool generated the underlying data, selected the cohort or computed any reported statistic, and the fuzzy inference system is a transparent, rule-based model with no learned parameters.

# Data availability {.unnumbered}

The audiometric data analysed here are the publicly released NHANES examination files, available without restriction from the U.S. Centers for Disease Control and Prevention and the National Center for Health Statistics [@nhanes2024aux1; @nhanes2024auxg; @nhanes2024auxi]. These are third-party public data and are not re-deposited by the author. The fuzzy inference system, the partition construction, the analysis pipeline, the verification scripts and the synthetic case definitions that generate every number, table and figure in this article are available at https://github.com/ameye/fuzzy-audiogram.

# References {.unnumbered}

::: {#refs}
:::
"""


def main() -> None:
    s = SRC.read_text(encoding="utf-8")
    head = s[: s.index("## Abstract")]
    head = head.split("---\n", 2)[2].lstrip("\n")          # drop YAML block
    head = head.replace("**Article type:** Full paper",
                        "**Article type:** Research paper\n\n**Section:** Life and Health Sciences (LIF)")

    body = s[s.index("# 1. Introduction"): s.index("# CRediT")]
    body = detypograph(renumber(strip_section_numbers(body)))

    caps = ["# Table captions {.unnumbered}", "",
            "Tables 1 to 3 are supplied as separate editable files (Table_1.docx to "
            "Table_3.docx). The four further tables are in the supplementary material. "
            "Captions follow.", ""]
    for k in ["Table 1", "Table 2", "Table 3"]:
        caps += [f"**{k}.** {CAPTIONS[k]}", ""]
    caps += ["# Figure captions {.unnumbered}", ""]
    for k in ["Figure 1", "Figure 2", "Figure 3"]:
        caps += [f"**{k}.** {CAPTIONS[k]}", ""]

    front = ("---\nbibliography: references_sciaf.bib\ncsl: elsevier-vancouver.csl\n"
             "lang: en-GB\n---\n\n")
    doc = front + head + ABSTRACT + "\n\n" + body + DECL + "\n" + "\n".join(caps)

    DEST.mkdir(parents=True, exist_ok=True)
    (DEST / "Manuscript_SCIAF.qmd").write_text(doc, encoding="utf-8")
    shutil.copy(BIB, DEST / "references_sciaf.bib")
    shutil.copy(CSL, DEST / "elsevier-vancouver.csl")

    out = DEST / "Manuscript_SCIAF.docx"
    cmd = [PANDOC, str(DEST / "Manuscript_SCIAF.qmd"), "-o", str(out),
           "--resource-path", str(DEST), "--citeproc", "--number-sections",
           "--metadata", "reference-section-title=References"]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=DEST)
    if r.returncode != 0:
        print(r.stdout[-3000:]); print(r.stderr[-5000:])
        raise SystemExit("pandoc failed")
    print("built", out.name, out.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
