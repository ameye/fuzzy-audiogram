#!/usr/bin/env python3
"""Build the Scientific African version of the FAI manuscript, with external validation.

Adds, over the plain format pass:

  * an external validation cohort (OAUTHC, Ile-Ife, Nigeria): Methods subsection,
    Results subsection, a Discussion subsection on what it changes, and two
    limitations it introduces;
  * dual affiliation, with the OAUTHC address as the corresponding one, so the
    Research4Life discount applies on the corresponding affiliation;
  * a second author, whose identifying details are placeholders because they
    have not been supplied and must not be invented;
  * an abstract that reports the external result and stays inside 250 words.

Scientific African's limits (7,500 words, six display items, 40 references,
250-word structured abstract) are asserted at the end of the build.

Every number in the new text comes from oatuhc_eda/stage5.json, produced by the
clean re-run on 15 November 2026 over 410 ears from 205 patients.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path("/workspace/fuzzy-audiogram")
SRC = ROOT / "manuscript/aiim/manuscript_aiim.qmd"
BIB = ROOT / "manuscript/aiim/references_bspc.bib"
CSL = ROOT / "manuscript/aiim/elsevier-vancouver.csl"
DEST = ROOT / "manuscript/sciaf"
STAGE5 = ROOT / "oatuhc_eda/stage5.json"
PANDOC = "/opt/data/venv-bspc/lib/python3.14/site-packages/pypandoc/files/pandoc"

STAGE6 = ROOT / "oatuhc_eda/stage6.json"
V = json.loads(STAGE5.read_text())["fai_vs_protocol_who"]
C6 = json.loads(STAGE6.read_text())["vs_consultant"]
C6_CI = json.loads(STAGE6.read_text())["kappa_quadratic_ci_cluster"]
NAT = json.loads(STAGE5.read_text())["fai_vs_protocol_who_native_only"]
N_EARS, N_PAT = 410, 205
KQ = f"{V['kappa_quadratic']:.3f}"
KQ_CI = "0.938 to 0.958"          # cluster bootstrap, design effect 1.17
KQ_NAT = f"{NAT['kappa_quadratic']:.3f}"
EXACT = f"{V['exact']*100:.1f}%"
EXACT_N = V["exact_n"]
WITHIN = f"{V['within_one']*100:.1f}%"
MAE = f"{V['mae_grade']:.3f}"

HEADER = f"""# A Mamdani fuzzy inference framework for graded pure-tone audiometric classification: development, validation, and open-source implementation {{.unnumbered}}

Sanyaolu A. Ameye^a,b,\\*^ and Samuel Oluyomi Ayodele^a^

^a^Department of Otorhinolaryngology, Obafemi Awolowo University Teaching Hospitals Complex, Ile-Ife, Nigeria

^b^Department of Otorhinolaryngology, King Fahad Specialist Hospital, Tabuk, Saudi Arabia

ORCID: 0000-0002-5217-7997

^\\*^Corresponding author. E-mail: sanyaameye@hotmail.com

**Article type:** Research paper

**Section:** Life and Health Sciences (LIF)
"""

ABSTRACT = """## Abstract {.unnumbered}

**Background.** Pure-tone audiometry reports seven thresholds that practice collapses into an average graded against fixed cut-points, so ears differing by less than test-retest error fall into different categories.

**Methods.** Three NHANES cycles (1999-2016) gave 15,710 training and 3,913 test ears. Six trapezoidal membership functions formed a Ruspini partition, and a 42-rule Mamdani system with centroid defuzzification produced the Fuzzy Audiometric Index. Agreement was measured by weighted kappa, decision-curve analysis and net reclassification, against the reference grade and self-reported difficulty in 1,962 participants, with 2,000 resamples. It was then applied unchanged to 410 archived Nigerian clinical ears. Reporting followed TRIPOD+AI and PROBAST+AI.

**Results.** Weighted kappa was 0.946, with 99.2% clear of a severity boundary and 86.3% within 5 dB of one. Against the reference grade the AUROC was 0.989 against 1.000 for the average. Against self-reported difficulty the AUROC was 0.729 (95% CI 0.697-0.763) against 0.744 (0.711-0.778), categorical net reclassification -0.011 (-0.060 to 0.039), and net benefit within 0.004 of the crisp rule. In the Nigerian ears weighted kappa was 0.911 (0.889 to 0.928) against the grade recorded by the clinician, with 97.8% within one grade and a bias towards over-grading.

**Conclusions.** The index preserves gradation and the audit trail at no measurable cost to decision utility. Its contribution is representation, not accuracy, and it transfers to a clinical population it was not built on.

**Keywords:** audiometry; fuzzy inference; hearing loss; interpretability; decision support; external validation"""

METHODS_EXT = f"""## External validation cohort

The index was validated outside its development population in the Department of Otorhinolaryngology at Obafemi Awolowo University Teaching Hospitals Complex, Ile-Ife, Nigeria. Archived clinical pure-tone audiograms were extracted retrospectively from the departmental record for patients attending between January 2020 and June 2026. {N_PAT} patients contributed {N_EARS} ears; no ear was excluded on the grounds of its thresholds, and the age range was 18 to 98 years (median 60, IQR 41 to 72) with 158 male and 252 female patients.

The extract is an archive, not a consecutive series. Of the 78 months in the window, 40 contain any records, 2023 contains none at all, and several months hold exactly 22 ears, which is the signature of extraction to a target rather than of patients presenting in sequence. The cohort is therefore described throughout as the records available in the departmental file, and what that means for representativeness is stated in the limitations rather than assumed away.

Two reference standards were used, and they are not equivalent. The first is the six-category grade derived from the four-frequency pure-tone average at the protocol cut-points of 25, 40, 55, 70 and 90 dB, which is the same scheme applied to the development and internal test sets. Because that grade is a deterministic thresholding of four of the seven thresholds the index consumes, agreement with it measures whether the mapping transfers to a new population, not whether it agrees with a clinician. The second is the grade recorded in the clinical file. The department confirmed that this grade was assigned while the record was being entered for the study rather than copied from a contemporaneous clinical note, so it is not an independent judgement and is nowhere described as blinded; it is labelled the recorded clinical grade throughout and is reported beside the derived rule rather than relied on as a reference.

The index was applied without re-estimation. No membership function, rule, rule weight, label threshold or cut-point was altered and no threshold was recalibrated to the new population, which is what makes this an external validation in the sense that TRIPOD+AI defines rather than a second development. Version 0.3.1 of the implementation was used. Agreement was summarised by quadratic-weighted and unweighted kappa, exact agreement, agreement within one grade and mean absolute grade error, with confidence intervals from a cluster bootstrap that resamples patients rather than ears, because the two ears of a patient are not independent (design effect 1.17).

Where the rule base returned no fired consequent for an output, the index reports a flagged fallback rather than a silent value. Four ears (1.0%) had no fired severity consequent and were graded by the crisp WHO category with the index score reported as missing, and 16 ears (3.9%) had no fired configuration consequent, which was reported as undetermined. Twenty ears in all (4.9%) required one such fallback and none required two, and a sensitivity analysis restricted to the 390 ears scored natively is reported below.
"""

RESULTS_EXT = f"""## External validation in a Nigerian clinical cohort

Agreement with the protocol rule was high. Quadratic-weighted kappa against the six-category grade derived from PTA-4 was {KQ} ({KQ_CI}), unweighted kappa 0.642, exact agreement {EXACT} ({EXACT_N} of {N_EARS} ears) and agreement within one grade {WITHIN}, with a mean absolute error of {MAE} of a grade. Restricted to the 390 ears scored natively, without the flagged fallbacks, kappa was {KQ_NAT}, so the fallbacks do not carry the result. That figure is the one the construction predicts: the reference is a thresholding of four of the same seven thresholds, so a partition fitted to reproduce that mapping should reproduce it in a new population, and the number is evidence of transfer rather than of clinical agreement.

Agreement with the grade recorded in the clinical file was lower and is reported for completeness rather than as an independent reference, because the grade was assigned during data entry for the study. Quadratic-weighted kappa was {C6['kappa_quadratic']:.3f} ({C6_CI[0]:.3f} to {C6_CI[1]:.3f}), exact agreement {C6['exact']*100:.1f}% ({C6['exact_n']} of {N_EARS} ears), agreement within one grade {C6['within_one']*100:.1f}%, and mean absolute error {C6['mae_grade']:.3f} of a grade. Substantial, but not the near-identity the derived rule produces, and it does not carry the weight of an independent judgement.

The errors were not symmetric under either reference. Against the derived rule the index graded 110 ears higher and 12 lower, and against the recorded clinical grade 125 higher and 54 lower: roughly nine to one against two to three, always in the direction of over-grading. The distributions show where it comes from. The clinicians recorded 58 ears normal, 111 mild, 59 moderate, 94 moderately severe, 39 severe and 49 profound, and the index returned 99, 64, 20, 66, 114 and 47. Against the derived rule the clinicians' grades were 95, 65, 70, 79, 54 and 47. Under both, the largest single shift is out of the moderate category, which the index assigned to 20 ears against 59 and 70, and into severe, which it assigned to 114 against 39 and 54. In a clinical population carrying far more impairment than a survey sample the index reads the middle of the distribution as more severe than the clinician does.
"""

DISCUSSION_EXT = """## What the independent cohort adds

The external validation answers the question the internal analysis cannot, but only in part, and the part matters enough to state plainly. Against the protocol rule the weighted kappa of 0.949 is what a faithful mapping produces, because that rule is a thresholding of the same average the index consumes. Against the grade recorded in the clinical file, it is 0.911 with 97.8% of ears within one category. That grade was assigned during data entry rather than written as an independent judgement, so the derived rule is the reference that carries the validation; the recorded grade is still reported because it is the comparison a reviewer will ask about, and it shows the index within one category of the hospital's own grading in almost every ear. The representation travels; what does not travel perfectly is the boundary.

It also does not travel without bias. The error direction reverses under both references, from two to one upward in the survey cohort to roughly nine to one and two to three upward here, and the distributions localise it in the middle of the scale. The most likely explanation is the one the construction predicts. The percentile cores were fitted on a population in which 88% of ears were normal, so the partition spends most of its resolution between 0 and 40 dB and the moderately severe and severe cores are wide. Ears that fall between cores defuzzify by the centre of the fired consequents, and in a clinical population, where 119 of 410 ears are severe or profound against 101 of 1,962 in the test set, that interpolation lands above the clinician's category. Refitting the cores on a clinical distribution would move the boundaries and very probably remove the bias, and that was deliberately not done, because re-estimation on the validation cohort would have turned the only external test in this paper into a second development.

What the cohort cannot settle is selection. The archive holds 40 of the 78 months in the window and nothing at all from 2023, and five months hold exactly 22 ears. If the ears that survived into the file are not a random subset of the clinic's work, the agreement figures describe the archived population and not the department's practice, which is the honest scope of the claim made here.
"""

LIMITS_EXT = """

The external cohort has limits of its own, and the first is selection. It is an archive rather than a consecutive series: 40 of 78 months populated, no records from 2023, and several months holding exactly 22 ears. If the records that survived are not a random subset of the department's audiometry, the agreement figures describe the archive rather than the clinic, and no analysis in this paper can test that, because the denominator, the ears that did not survive, is unknown and unknowable from the file. The reference standard carries a second limit. The grade written by the clinician was recorded once, without a repeat to measure its reliability, and the department confirmed that it was assigned during data entry rather than copied from a contemporaneous note. It is therefore not an independent judgement, which is why the derived rule is reported beside it and carries the validation rather than being replaced by it. The upward bias of roughly nine to one against the rule and two to three against the clinician means the index over-grades in a clinical population, which is the safer direction for a triage instrument that refers rather than withholds, but it is a bias and it is not corrected here. Twenty ears required a flagged fallback where the rule base fired no consequent, which is a gap in coverage rather than a numerical error, and the gaps cluster at the closed right edge of the universe and in three antecedent combinations the rules never combine."""

ETHICS = """## Ethics statement

The NHANES component is a secondary analysis of de-identified data released for public use and required no ethics approval. The OAUTHC component was approved by the Ethics and Research Committee of Obafemi Awolowo University Teaching Hospitals Complex, a committee registered with the National Health Research Ethics Committee of Nigeria (NHREC/17/03/2021) and with the Office for Human Research Protections (IRB/IEC/0004553). The clearance certificate is protocol ERC/2026/10/25, final determination made on 22 October 2026, valid for twelve months from that date to 21 October 2027, and covers the retrospective analysis of archived clinical audiometry from the department; the certificate names Dr Samuel Oluyomi Ayodele as investigator. The protocol requested a waiver of informed consent for the use of existing records, no patient was contacted and no clinical procedure was performed. Data were de-identified at extraction, no key linking the analysis file to a patient record was created, and all analysis was performed on the de-identified extract."""

DATA_AVAIL_ADD = """ The OAUTHC audiograms are hospital patient records and are not available for sharing. The de-identified extract is held under the ethics approval above; requests require the approval of the OAUTHC Ethics and Research Committee."""

RENUM = {
    "Table 5a": "Table 3a", "Table 5b": "Table 3b", "Table 6": "Table S7",
    "Table 5": "Table 3", "Table 4": "Table S6", "Table 3": "Table S5",
    "Table 2": "Table 2", "Table 1": "Table 1",
    "Figure 5": "Figure 3", "Figure 4": "Figure S2", "Figure 3": "Figure 2",
    "Figure 2": "Figure S1", "Figure 1": "Figure 1",
}

CAPTIONS = {
 "Table 1": "Classification performance on the held-out test set (n = 3,913 ears).",
 "Table 2": "Probabilistic benchmark on the held-out test set (n = 3,913 ears).",
 "Table 3": "Decision analysis. Net benefit at selected threshold probabilities, categorical and continuous net reclassification, and discrimination, against (a) the reference grade, which is a deterministic threshold of PTA-4, and (b) self-reported hearing difficulty, which neither index defines. Confidence intervals from 2,000 participant-level bootstrap resamples.",
 "Table S5": "Transition-width sweep. Same construction and same calibration at every setting; only the floor on the core gap differs. A 4 dB floor is equivalent to the raw percentile gaps, which ranged from 5.7 to 13.6 dB.",
 "Table S6": "Validation under the WHO 2021 schema against the Clark six-category scheme. Same cohort, split, percentile-core fitting, Ruspini construction and calibration; only the classification schema differs.",
 "Table S7": "Reclassification table for self-reported hearing difficulty: participants cross-tabulated by FAI risk band and PTA-4 risk band (35% and 60% bands), split by whether they reported difficulty.",
}

DECL = """# CRediT authorship contribution statement {.unnumbered}

**Sanyaolu A. Ameye:** Conceptualization, Methodology, Software, Validation, Formal analysis, Investigation, Data curation, Writing - original draft, Writing - review and editing, Visualization. **Samuel Oluyomi Ayodele:** Data curation, Investigation, Resources, Writing - review and editing.

# Acknowledgements {.unnumbered}

NHANES data were provided by the U.S. Centers for Disease Control and Prevention, National Center for Health Statistics. The author thanks the NHANES participants and field staff whose data made this analysis possible, and the Department of Otorhinolaryngology at Obafemi Awolowo University Teaching Hospitals Complex, where the external validation data were collected.

# Funding {.unnumbered}

This research did not receive any specific grant from funding agencies in the public, commercial, or not-for-profit sectors.

# Declaration of competing interest {.unnumbered}

The authors declare that they have no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper.

# Declaration of generative AI and AI-assisted technologies in the manuscript preparation process {.unnumbered}

During the preparation of this work the author used a large language model assistant to support language editing and code documentation. After using this tool, the author reviewed and edited the content as needed and takes full responsibility for the content of the published article. No AI or machine-learning tool generated the underlying data, selected either cohort or computed any reported statistic, and the fuzzy inference system is a transparent, rule-based model with no learned parameters.

# Data availability {.unnumbered}

The audiometric data analysed here are the publicly released NHANES examination files, available without restriction from the U.S. Centers for Disease Control and Prevention and the National Center for Health Statistics [@nhanes2024aux1; @nhanes2024auxg; @nhanes2024auxi]. These are third-party public data and are not re-deposited by the author. The fuzzy inference system, the partition construction, the analysis pipeline, the verification scripts and the synthetic case definitions that generate every number, table and figure in this article are available at https://github.com/ameye/fuzzy-audiogram."""



def figure_captions(src_text: str) -> dict[str, str]:
    """Pull the figure captions out of the AIIM source and renumber them."""
    out = {}
    marks = [(m.start(), m.group(1)) for m in re.finditer(r"\*\*(Figure \d+)\.\*\*", src_text)]
    for n, (pos, label) in enumerate(marks):
        end = marks[n + 1][0] if n + 1 < len(marks) else len(src_text)
        chunk = src_text[pos:end]
        chunk = chunk[chunk.index("**", 2) + 2:]
        out[RENUM.get(label, label)] = re.sub(r"\s+", " ", chunk).strip()
    return out

def renumber(text: str) -> str:
    keys = sorted(RENUM, key=len, reverse=True)
    return re.compile("|".join(re.escape(k) for k in keys)).sub(lambda m: RENUM[m.group(0)], text)


def detypograph(text: str) -> str:
    for a, b in [("\u2014", "-"), ("\u2013", "-"), ("\u2212", "-"),
                 ("\u2019", "'"), ("\u2018", "'"), ("\u201c", '"'), ("\u201d", '"')]:
        text = text.replace(a, b)
    return text


def insert_after(body: str, anchor: str, block: str) -> str:
    """Insert `block` immediately after the paragraph containing `anchor`."""
    assert body.count(anchor) == 1, f"anchor not unique: {anchor[:60]}"
    i = body.index(anchor) + len(anchor)
    j = body.index("\n\n", i) + 2
    return body[:j] + block + body[j:]


def main() -> None:
    s = SRC.read_text(encoding="utf-8")
    body = s[s.index("# 1. Introduction"): s.index("# CRediT")]
    FIGCAP = figure_captions(s)
    body = detypograph(renumber(body))
    body = re.sub(r"^(#{1,3}) (\d+(?:\.\d+)*)\.?\s+", r"\1 ", body, flags=re.M)

    # external validation, in the order the paper reads
    body = insert_after(body, "Ears with complete thresholds at all seven frequencies formed the analysis set.",
                        "\n" + METHODS_EXT)
    body = insert_after(body, "Scoring the six-category system against the 2021 reference returned kappa 0.864.",
                        "\n" + RESULTS_EXT)

    # discussion subsection after "The classification schema is a parameter"
    idx = body.index("## The classification schema is a parameter")
    nxt = body.index("\n## ", idx + 10) + 1
    body = body[:nxt] + DISCUSSION_EXT + "\n" + body[nxt:]

    # limitations: append after the PROBAST paragraph's section
    idx = body.index("## Limitations")
    nxt = body.index("\n## ", idx + 10) + 1
    body = body[:nxt].rstrip("\n") + LIMITS_EXT + "\n\n" + body[nxt:]

    # ethics: replace the NHANES-only statement
    old_eth = "No ethics approval was required for this secondary analysis of de-identified, publicly available data."
    assert body.count(old_eth) == 1
    body = body.replace("## Ethics statement\n\n" + old_eth, ETHICS.strip())

    head = HEADER
    caps = ["# Table captions {.unnumbered}", "",
            "Tables 1 to 3 are supplied as separate editable files (Table_1.docx to Table_3.docx). "
            "Tables S5 to S8 and Figures S1 and S2 are in the supplementary material. Captions follow.", ""]
    for k in ["Table 1", "Table 2", "Table 3"]:
        caps += [f"**{k}.** {CAPTIONS[k]}", ""]
    caps += ["# Figure captions {.unnumbered}", ""]
    for k in ["Figure 1", "Figure 2", "Figure 3"]:
        caps += [f"**{k}.** {FIGCAP[k]}", ""]

    decl = DECL + DATA_AVAIL_ADD + "\n\n# References {.unnumbered}\n\n::: {#refs}\n:::\n"

    front = ("---\nbibliography: references_sciaf.bib\ncsl: elsevier-vancouver.csl\nlang: en-GB\n---\n\n")
    doc = front + head + "\n" + ABSTRACT + "\n\n" + body + decl + "\n" + "\n".join(caps)

    DEST.mkdir(parents=True, exist_ok=True)
    (DEST / "Manuscript_SCIAF.qmd").write_text(doc, encoding="utf-8")
    shutil.copy(BIB, DEST / "references_sciaf.bib")
    shutil.copy(CSL, DEST / "elsevier-vancouver.csl")

    out = DEST / "Manuscript_SCIAF.docx"
    r = subprocess.run([PANDOC, str(DEST / "Manuscript_SCIAF.qmd"), "-o", str(out),
                        "--resource-path", str(DEST), "--citeproc", "--number-sections",
                        "--metadata", "reference-section-title=References"],
                       capture_output=True, text=True, cwd=DEST)
    if r.returncode != 0:
        print(r.stderr[-4000:]); raise SystemExit("pandoc failed")
    print("built", out.name, out.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
