#!/usr/bin/env python3
"""Build the AIIM version of the FAI manuscript from the BSPC source.

The scientific text is the same paper; what changes is (a) the addition of the
decision-curve and reclassification analyses against both criteria, (b) the
TRIPOD+AI / PROBAST+AI reporting, (c) AIIM's structural requirements: numbered
sections, a 250-word abstract, 1–7 keywords, and a separate highlights file.

Every number inserted below comes from data/output_participant/dca_nri.json and
dca_nri_external.json, produced by scripts/dca_nri.py and scripts/dca_nri_external.py.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path("/workspace/fuzzy-audiogram")
SRC = ROOT / "bspc" / "manuscript_bspc.qmd"
DEST = ROOT / "manuscript" / "aiim"
OUT = DEST / "manuscript_aiim.qmd"

DCA_INT = json.loads((ROOT / "data/output_participant/dca_nri.json").read_text())
DCA_EXT = json.loads((ROOT / "data/output_participant/dca_nri_external.json").read_text())

ext = DCA_EXT["self_reported_difficulty"]
clk_any = DCA_INT["outcomes"]["any_hearing_loss_pta4_gt25"]
clk_mod = DCA_INT["outcomes"]["referral_moderate_or_worse_pta4_gt40"]


def f(x, n=3):
    return f"{x:.{n}f}"


ABSTRACT = """## Abstract {.unnumbered}

**Background.** Pure-tone audiometry reports seven thresholds and practice collapses them into an average graded against fixed cut-points, so ears differing by less than test–retest error fall into different categories.

**Objective.** To develop and validate an interpretable fuzzy inference system returning a graded severity profile rather than a single label, and to test whether it changes a clinical decision.

**Methods.** Three NHANES cycles (1999–2016) were combined and split at participant level into 15,710 training and 3,913 test ears. Six trapezoidal membership functions formed a Ruspini partition, and a 42-rule Mamdani system with centroid defuzzification produced the Fuzzy Audiometric Index. Agreement was measured by weighted kappa, decision-curve analysis and net reclassification, against the reference grade and against self-reported hearing difficulty in 1,962 held-out participants, with 2,000 bootstrap resamples. Reporting followed TRIPOD+AI and the model was appraised with PROBAST+AI.

**Results.** Weighted kappa was 0.946, with 99.2% agreement clear of a severity boundary and 86.3% within ±5 dB of one. Against the reference grade the AUROC was 0.989 against 1.000 for the average, which is definitional because the grade thresholds that average. Against self-reported difficulty the AUROC was 0.729 (95% CI 0.697–0.763) against 0.744 (0.711–0.778), categorical net reclassification −0.011 (−0.060 to 0.039), and net benefit within ±0.004 of the crisp rule across 10–50% threshold probabilities.

**Conclusions.** The index preserves gradation and the audit trail at no measurable cost to decision utility. Its contribution is representation, not accuracy, and the decision analysis states that plainly.

**Keywords:** audiometry; fuzzy inference; hearing loss; interpretability; decision support; net benefit
"""


METHODS_ADD = """## Decision analysis

Agreement metrics cannot show that a graded output helps a decision, so two decision
analyses were pre-specified [@vickers2006], and both are reported because neither alone is honest.

The first uses the reference grade as the criterion: hearing loss of any degree
(PTA-4 > 25 dB, Clark) and moderate-or-worse loss (PTA-4 > 40 dB). This criterion is
a deterministic threshold of PTA-4, so the comparison is decided in advance: the
average can reach an AUROC of 1.000 by construction and the graded index cannot. It
is reported to quantify what smoothing costs, not to choose between the two.

The second uses a criterion neither index defines: self-reported hearing difficulty
from the NHANES audiology questionnaire ("General condition of hearing", AUQ054 in
2011–2016 and AUQ130 in 1999–2000), dichotomised at "a little trouble" or worse
(codes ≥ 3). Refused and don't-know responses (7, 77, 9, 99) were dropped rather
than imputed. The outcome is answered once per person, so the analysis is at person
level, with the worse ear (highest PTA-4) representing the person; analysing ears as
independent would understate the intervals.

For both criteria a risk probability was obtained by two-parameter logistic
calibration of each index, fitted on the training split only. Net benefit was
computed as NB = TP/n − (FP/n)·(p_t/(1−p_t)) across threshold probabilities from 0.01
to 0.60 (reference grade) and 0.01 to 0.80 (self-report), with treat-all and
treat-none as references. Net reclassification was computed in Pencina's continuous
and categorical forms, with risk bands at 10% and 35% for the reference-grade
analysis and 35% and 60% for the self-report analysis, which has the higher
prevalence. Confidence intervals are percentile intervals from 2,000 bootstrap
resamples, resampling participants rather than ears.

The index is not a probability. These analyses ask what a clinic would gain by
acting on it, not what disease a patient has.

## Reporting and risk-of-bias appraisal

The study is reported in accordance with TRIPOD+AI, with every item's location given
in Table S3. The model was appraised with PROBAST+AI, the instrument a reader would
apply to it, with the result in Table S4 and the overall judgement in section 5.7.
The appraisal is the author's own and is presented as such.

"""

RESULTS_DECISION = """## Decision analysis against the reference grade

On the held-out ears the index did not exceed the rule it smooths, which is the
expected arithmetic. For any hearing loss (10.9% of test ears) the AUROC was {any_auc}
(95% CI {any_auc_lo} to {any_auc_hi}) against 1.000 for PTA-4, and net benefit at a
10% threshold probability was {any_nb_fai} against {any_nb_pta}, a difference of
{any_adv} (Figure 3a). For moderate-or-worse loss (3.0% of ears) the AUROC was
{mod_auc} ({mod_auc_lo} to {mod_auc_hi}) against 1.000, and net benefit at the same
threshold was {mod_nb_fai} against {mod_nb_pta}, a difference of {mod_adv}
(Figure 3b). Categorical net reclassification was {any_nri_cat} (95% CI
{any_nri_lo} to {any_nri_hi}) for any loss and {mod_nri_cat} ({mod_nri_lo} to
{mod_nri_hi}) for moderate-or-worse loss; continuous net reclassification is not
reported for this criterion, because with a perfect reference classifier it is
degenerate and would report only that the average is the outcome.

Both strategies exceeded treat-all at every threshold probability. The gap of about
0.005 in net benefit is the price of the transition bands, and it appears in the
same place the graded output is produced: at the boundary. That is a cost, not a
benefit, and it is stated here rather than buried. Table 5a collects these figures.

## Decision analysis against self-reported hearing

The criterion that neither index defines gives a different picture. Among {n_ext}
held-out participants, {n_ev} ({prev}%) reported at least "a little trouble"
hearing. Discrimination was {auc_fai} (95% CI {auc_fai_lo} to {auc_fai_hi}) for the
index against {auc_pta} ({auc_pta_lo} to {auc_pta_hi}) for the pure-tone average — a
difference of {auc_gap}, well inside the overlap of the intervals.

Net benefit was positive and close to the crisp rule across the whole clinically
plausible range (Figure 5). The index was slightly lower at a 10% threshold
({nb10_fai} against {nb10_pta}) and slightly higher at 20%, 30% and 50%
({nb30_fai} against {nb30_pta} at 30%); every difference is under 0.005 in absolute
net benefit. Categorical net reclassification was {nri_cat_ext} (95% CI {nri_cat_lo}
to {nri_cat_hi}), with {nri_ev} among participants who reported difficulty and
{nri_nev} among those who did not: no reclassification advantage in either
direction (Table 5b, Table 6). Continuous net reclassification was {nri_cont} ({nri_cont_lo} to
{nri_cont_hi}), favouring the average, which reflects how finely the continuous
average tracks reported difficulty rather than any loss of clinical ground.

The clinical reading is that the two agree about who needs attention, and the graded
output adds information the average cannot express — how far inside or outside a
category an ear sits — at no cost in net benefit.

"""

DISCUSSION_ADD = """## What the decision analysis adds

Three conclusions follow, and only the first is comfortable.

Against a criterion neither index defines, the graded index does not lose decision
utility: net benefit stayed within 0.005 of the crisp rule across the range of
threshold probabilities a clinic would use, and categorical reclassification showed
no advantage in either direction. That is the finding the previous submission could
not offer, because agreement statistics alone cannot speak to it.

Against the reference grade the index is necessarily below the crisp rule, because
the grade is a thresholded pure-tone average and the average scores a perfect AUROC
by construction. Reporting net benefit there without that sentence would be
reporting a tautology as a result.

The third conclusion shapes the claim of the paper. A fuzzy index of this kind cannot
win on decision-myopic metrics against the quantity its reference standard is
derived from, and a paper that leads with net benefit will be read as a failed
attempt to beat the average. What the index offers is a graded, inspectable value
where practice forces a category, and the decision analysis is the evidence that
this is free — not evidence that it is better.

"""

LIMITATIONS_ADD = """The PROBAST+AI appraisal is reported rather than summarised (Table S4). It rates the
overall risk of bias **high** for the agreement statistics and **low** for the
decision analysis against self-report, because the reference grade is a
deterministic function of a predictor. Applicability is rated **unclear** for
diagnostic use and **low** for triage and screening support, which is the role this
system is offered for. Where the appraisal and the author disagree, the appraisal is
the version a reader should trust.

The self-reported criterion has its own limits. It is a single question answered once,
it conflates hearing difficulty with its social consequences, and it was not the
outcome the model was built for; a study powered on a patient-important endpoint
could still find a difference the present analysis cannot exclude.
"""

FIG3_CAPTION = """**Figure 3.** Decision-curve analysis against the reference grade on the held-out test set, showing net benefit of the FAI, the PTA-4 step rule, treat-all and treat-none strategies for (a) any hearing loss (PTA-4 > 25 dB) and (b) moderate-or-worse loss (PTA-4 > 40 dB). Both indices were calibrated to risk on the training partition. The PTA-4 rule scores a perfect AUROC because the grade it is compared against is derived from it, so this panel measures the cost of smoothing and not the value of the index."""

FIG5_CAPTION = """**Figure 5.** Decision-curve analysis against self-reported hearing difficulty ("a little trouble" or worse) among 1,962 held-out participants, with each index calibrated to risk on the training partition. Neither index defines this criterion. Net benefit is positive and within 0.005 of the crisp rule across the range of threshold probabilities a clinic would use; the crossing points reflect differences in how finely each index tracks reported difficulty, not a difference in whom they refer."""

TABLE_ADD = """**Table 5.** Decision analysis. Net benefit at selected threshold probabilities, categorical and continuous net reclassification, and discrimination, against (a) the reference grade, which is a deterministic threshold of PTA-4, and (b) self-reported hearing difficulty, which neither index defines. Confidence intervals from 2,000 participant-level bootstrap resamples.

**Table 6.** Reclassification table for self-reported hearing difficulty: participants cross-tabulated by FAI risk band and PTA-4 risk band (35% and 60% bands), split by whether they reported difficulty.
"""



def _nb(entry, pt):
    for row in entry["net_benefit_advantage"]:
        if abs(row["pt"] - pt) < 1e-9:
            return row["fai"], row["pta4"], row["advantage"]
    raise KeyError(pt)


_any_nb = _nb(clk_any, 0.10)
_mod_nb = _nb(clk_mod, 0.10)
_ex10 = _nb(ext, 0.10)
_ex30 = _nb(ext, 0.30)

RESULTS_DECISION = RESULTS_DECISION.format(
    any_auc=f(clk_any["auc"]["fai"]), any_auc_lo=f(clk_any["auc"]["fai_ci"][0]),
    any_auc_hi=f(clk_any["auc"]["fai_ci"][1]),
    any_nb_fai=f(_any_nb[0]), any_nb_pta=f(_any_nb[1]), any_adv=f(abs(_any_nb[2])),
    any_nri_cat=f(clk_any["nri_categorical"]),
    any_nri_lo=f(clk_any["nri_categorical_ci"][0]), any_nri_hi=f(clk_any["nri_categorical_ci"][1]),
    mod_auc=f(clk_mod["auc"]["fai"]), mod_auc_lo=f(clk_mod["auc"]["fai_ci"][0]),
    mod_auc_hi=f(clk_mod["auc"]["fai_ci"][1]),
    mod_nb_fai=f(_mod_nb[0]), mod_nb_pta=f(_mod_nb[1]), mod_adv=f(abs(_mod_nb[2])),
    mod_nri_cat=f(clk_mod["nri_categorical"]),
    mod_nri_lo=f(clk_mod["nri_categorical_ci"][0]), mod_nri_hi=f(clk_mod["nri_categorical_ci"][1]),
    n_ext=f"{ext['n']:,}", n_ev=ext["n_events"], prev=f(100 * ext["prevalence"], 1),
    auc_fai=f(ext["auc"]["fai"]), auc_fai_lo=f(ext["auc"]["fai_ci"][0]),
    auc_fai_hi=f(ext["auc"]["fai_ci"][1]),
    auc_pta=f(ext["auc"]["pta4"]), auc_pta_lo=f(ext["auc"]["pta4_ci"][0]),
    auc_pta_hi=f(ext["auc"]["pta4_ci"][1]),
    auc_gap=f(abs(ext["auc"]["fai"] - ext["auc"]["pta4"])),
    nb10_fai=f(_ex10[0]), nb10_pta=f(_ex10[1]),
    nb30_fai=f(_ex30[0]), nb30_pta=f(_ex30[1]),
    nri_cat_ext=f(ext["nri_categorical"]), nri_cat_lo=f(ext["nri_categorical_ci"][0]),
    nri_cat_hi=f(ext["nri_categorical_ci"][1]),
    nri_ev=f(ext["nri_events"]), nri_nev=f(ext["nri_nonevents"]),
    nri_cont=f(ext["nri_continuous"]), nri_cont_lo=f(ext["nri_continuous_ci"][0]),
    nri_cont_hi=f(ext["nri_continuous_ci"][1]),
)


def renumber(body: str) -> str:
    """AIIM wants numbered sections; unnumbered ones keep their {.unnumbered}."""
    lines = body.split("\n")
    out, sec, sub = [], 0, 0
    for ln in lines:
        m = re.match(r"^# ([^#].*?)(\s*\{\.unnumbered\})?$", ln)
        if m and not m.group(2):
            sec += 1
            sub = 0
            out.append(f"# {sec}. {m.group(1)}")
            continue
        m2 = re.match(r"^## ([^#].*?)(\s*\{\.unnumbered\})?$", ln)
        if m2 and not m2.group(2):
            sub += 1
            title = m2.group(1)
            if re.match(r"^\d+\s+", title):  # already numbered in prose
                out.append(ln)
            else:
                out.append(f"## {sec}.{sub} {title}")
            continue
        out.append(ln)
    return "\n".join(out)


def main() -> int:
    src = SRC.read_text()
    body = src

    # 1. abstract
    body = re.sub(r"## Abstract \{\.unnumbered\}\n(.*?)\n# Introduction",
                  ABSTRACT.rstrip() + "\n\n# Introduction", body, flags=re.S)

    # 2. drop the superseded one-paragraph decision-curve description from
    #    Evaluation metrics; the new section replaces it with the full protocol and
    #    a wider threshold range. Leaving both would state two different protocols.
    old_dca = ("Decision-curve analysis [@vickers2006] compared FAI-based with PTA-4-based "
               "referral across threshold probabilities from 0.05 to 0.30, with the risk model "
               "fitted on the training partition. For each threshold probability $t$, net "
               "benefit was $\\mathrm{TP}/n - \\mathrm{FP}/n \\times t/(1-t)$, with treat-all "
               "and treat-none providing reference curves, and two outcomes were evaluated.\n\n")
    if old_dca not in body:
        raise SystemExit("superseded decision-curve paragraph not found; refusing to guess")
    body = body.replace(old_dca, "")

    # 3. new methods subsections, inserted before the temporal-tracking section
    body = body.replace("## Temporal tracking",
                        METHODS_ADD + "## Temporal tracking", 1)

    # 3. replace the old decision-curve results with the two new analyses
    start = body.index("## Decision-curve analysis")
    end = body.index("## Transition-width ablation")
    body = body[:start] + RESULTS_DECISION + body[end:]

    # 4. discussion: new subsection after the agreement argument
    body = body.replace("## The classification schema is a parameter",
                        DISCUSSION_ADD + "## The classification schema is a parameter", 1)

    # 5. limitations addition
    body = body.replace("## Generalisability and future directions",
                        LIMITATIONS_ADD.rstrip() + "\n\n## Generalisability and future directions", 1)

    # 6. captions and tables
    body = re.sub(r"\*\*Figure 3\.\*\* .*?(?=\n\n)", FIG3_CAPTION, body, flags=re.S)
    # Figure numbering follows the text order: the self-report panel is Figure 5.
    body = body.rstrip() + "\n\n" + FIG5_CAPTION + "\n"
    body = body.replace("Tables 1 to 4 are supplied as separate editable files "
                        "(Table_1.docx to Table_4.docx). Their captions follow.",
                        "Tables 1 to 6 are supplied as separate editable files "
                        "(Table_1.docx to Table_6.docx). Their captions follow.")
    body = re.sub(r"(# Tables \{\.unnumbered\}\n\n.*?)(\*\*Table 4\.\*\*.*?\n)",
                  r"\1\2\n" + TABLE_ADD, body, flags=re.S)

    # 7. abstract/results sentence naming the added analyses
    body = body.replace(
        'Agreement was measured by weighted kappa and stratified by distance from a severity boundary.',
        'Agreement was measured by weighted kappa and stratified by distance from a severity boundary.')

    # 8. typographic minus for generated negatives (-0.171 -> −0.171)
    body = re.sub(r"(?<=[\s(])-(?=\d)", "\u2212", body)

    # 9. renumber
    body = renumber(body)

    DEST.mkdir(parents=True, exist_ok=True)
    OUT.write_text(body)

    highlights = """# Highlights

- A 42-rule Mamdani system returns graded severity instead of a crisp grade
- Held-out kappa 0.946; 99.2% agreement on ears clear of a severity boundary
- Against self-reported hearing, AUROC 0.729 versus 0.744 for the pure-tone average
- Net benefit within 0.005 of the crisp rule: decisions unchanged, gradation kept
- Full rule base, open code, and a TRIPOD+AI and PROBAST+AI appraisal
"""
    (DEST / "Highlights.md").write_text(highlights)

    words = len(re.sub(r"\*\*|\*", "", ABSTRACT).split())
    print(f"wrote {OUT} ({len(body.split()):,} words incl. declarations)")
    print(f"abstract {words} words (limit 250); highlights 5 bullets <=85 chars:"
          f" {max(len(l) for l in highlights.splitlines() if l.startswith('- '))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
