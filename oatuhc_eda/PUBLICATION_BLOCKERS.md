# Publication blockers: OAUTHC fuzzy audiogram validation

**Written:** 13 December 2026 · **Data:** 410 ears, 205 patients, OAUTHC Department of
Otorhinolaryngology · **Index:** Fuzzy Audiometric Index 0.3.1
**Companion documents:** `EDA_REPORT.md` (rebased on this run 13 December), `AGREEMENT_RERUN.md`,
`DATA_AUDIT_FIELD_GUIDE.md`, `EMAIL_to_OAUTHC_team.md`

**Status, 14 December 2026.** A manuscript now exists — `manuscript/sciaf/`, the Scientific African
version, with the external-validation section written in as of commit 252af40. Two of the four
blockers below have changed state since this note was first written: **the ethics approval has
arrived** (b297286, certificate filed) and **the six-grade scheme is the one the manuscript reports**,
so no decision is outstanding there. What remains open is the provenance of the reference grade —
which is now load-bearing for a sentence in the manuscript that claims more than the data can
carry — and two arithmetic statements in the external-validation section. Those are sections 2, 3
and 5 below, and they are the ones to read first.

---

## 1. The grading scheme: settled in the manuscript, still live in the code

**Status, 14 December:** the Scientific African manuscript reports the **six-grade Clark scheme**
throughout and carries no five-grade figure, so the reporting decision has been taken and taken
correctly — the pre-specified reference. What remains is the second half of this section: the
shipped validator still implements the five-grade variant, and a reader who re-runs it gets 0.975
on 344 ears with nothing in the paper to explain the difference.

### The conflict

| Source | Grades | Cuts | "Moderately severe" |
|---|---|---|---|
| Protocol, `oatuhc_protocol/oatuhc_fai_validation_protocol.qmd` §12.3 | six | 25 / 40 / 55 / 70 / 90 | present |
| `scripts/validate_oatuhc.py`, as shipped | five | 25 / 40 / 60 / 80 | absent |

Running the shipped script answers a different question from the one the protocol poses, and it
answers it silently. This is the single most important thing to settle before a manuscript is
written, because it changes the headline number by 0.026 of weighted kappa and 18.8 points of
exact agreement.

### What each scheme yields on the same 410 ears

| | Protocol six grades | Shipped five grades |
|---|---|---|
| Ears analysed | **410** | **344** (66 dropped, 16.1%) |
| Quadratic-weighted kappa | **0.949** (0.938–0.958) | 0.975 (0.967–0.982) |
| Exact agreement | **70.2%** | 89.0% |
| Within one grade | 99.5% | 100% |
| Unweighted kappa | **0.642** (0.591–0.692) | 0.856 (0.810–0.897) |
| Direction of error | 110 higher, 12 lower | 11 higher, 27 lower |

The five-grade scheme looks better because it discards the ears where the index errs. Its 66
excluded ears are exactly the ones the FAI calls *moderately severe*, which the five-grade scheme
has no category for, so they are dropped rather than scored. The surviving sample is easier than
the full one. It is not a better result; it is the same index measured on the ears where two
schemes agree about what the categories are.

The direction of error also reverses between the two schemes (110 higher on six grades, 27 lower on
five), because moving the moderate/severe cut from 55 to 60 dB and the profound cut from 90 to 80 dB
relabels ears in opposite directions. A scheme that changes the sign of the error is a scheme that
cannot be chosen after the results are seen.

### The decision

**Report the protocol's six-grade scheme as the primary analysis, and the five-grade result as a
pre-declared sensitivity analysis, labelled as such.** Three reasons, in order of weight:

1. **It is pre-specified.** The protocol was written on 16 August 2026, before the data were
   extracted. Pre-specification is the whole reason a validation paper's primary estimate means
   anything. Choosing the scheme that gives 0.975 after seeing both numbers is the failure mode
   that reviewers are trained to look for, and it would be visible in the repository history.
2. **It keeps the sample whole.** 410 ears against 344, with 16.1 per cent of the sample dropped
   precisely where the index is weakest. Dropping your own bad cases is not a sensitivity analysis
   and does not become one by being labelled.
3. **0.949 is a good result.** Quadratic kappa 0.949 with 99.5 per cent of ears within one grade
   against a reference that puts 57.6 per cent of this sample within ±5 dB of a boundary is a
   defensible validation. It does not need inflating, and inflating it is what a reviewer would
   challenge first.

The five-grade row stays in the paper, in the sensitivity section, with the 66 excluded ears
stated in the table itself. Never describe it as "the WHO scheme": it is not the WHO 1997
classification, and naming it so would be a factual error as well as a presentational one.

### The code change this implies

`scripts/validate_oatuhc.py` must be brought into line with the protocol, not the reverse:

- Implement the six cuts 25/40/55/70/90 with six labels, including *moderately severe*.
- Keep the five-grade path only as an explicit option (`--scheme five`), never as the default, and
  make the default the protocol scheme.
- Add a unit test asserting the cuts and the label set, so the two cannot drift apart again silently.
- Print the scheme name and the cut values in the run header, so every table in every output carries
  the scheme it was computed under.

Until that is done, no number produced by the shipped script should go into a manuscript.

## 2. Ethics: cleared, with one discrepancy to settle

**Closed on 14 December 2026.** The certificate is on file at
`manuscript/sciaf/ethics/OAUTHC_ERC_clearance_ERC-2026-10-25.pdf` (778 kB), reference
**ERC/2026/10/25**, final determination **22 October 2026**, valid twelve months to 21 October 2027,
registered with the National Health Research Ethics Committee under **IRB/IEC/0004553** (NHREC).
This was the first gate on the list and the one that could not be worked around; it is closed.

**One thing it does not settle.** The certificate names **Dr Samuel Oluyomi Ayodele alone** as
investigator, while the manuscript has two authors and names Dr Ameye as first and corresponding
author. Either the protocol's investigator list was amended (in which case the amended letter should
be filed beside the certificate), or the first author is working on data supplied under the other
investigator's approval. An ethics statement that disagrees with the certificate is exactly what a
careful editor checks, so this needs one line of resolution, not a new application.

## 3. The reference standard: `consultant_grade` is 100 per cent populated

The protocol says the consultant's grade is recorded "only where explicitly documented; blank
otherwise". The file has it for all 410 ears. A 100 per cent fill rate from chart review is not
credible on its face, and the variable behaves like a derived measure rather than an independent
human read.

This matters more than it looks. **Objective 2 of the protocol is agreement between the index and
the clinician's own grade.** Until the provenance of that column is known, Objective 2 cannot be
reported at all, and the paper's validation claim rests on agreement with a rule-based reference
(Clark) rather than with a clinician. Those are different claims, and the second is the stronger one.

### Why this is now the most important item on the page

The manuscript treats the cohort's reference grade as **an independent clinician's opinion**, and the
argument that the external validation means anything rests on it. Three sentences carry that weight:

| Where | What it says |
|---|---|
| `Manuscript_SCIAF.qmd` line 124 | "Each ear carried thresholds at the seven standard frequencies and **a clinical grade assigned under the same six-category Clark scheme** ... at cut-points of 25, 40, 55, 70 and 90 dB." |
| line 300 | "Quadratic-weighted kappa **against the clinical grade** was 0.949 (0.938 to 0.958)" |
| line 347 | "Within NHANES the reference grade is a deterministic function of the same thresholds ... **In Ile-Ife the grade was assigned by a clinician** applying a published scheme to a hospital audiogram" |

If `consultant_grade` was in fact computed from PTA-4 on the same thresholds — which is what a 100 per
cent fill rate and a derived-variable behaviour suggest — then the external validation is **circular**:
the index is being scored against a rule applied to the same numbers, which is precisely the
criticism line 347 levels at the NHANES arm. The 0.949 figure is FAI against `crisp_classify` on the
Clark cuts; if `consultant_grade` reproduces those cuts, as the audit suspects, then the paper claims
independence where it has identity.

That is a serious and entirely checkable problem, and it is resolved by one answer to one question.
Two outcomes, both publishable:

- **Grades were copied from the consultant's notes.** Then the external validation is real, the paper
  can say so, and the sensitivity analysis should report inter-rater agreement if any was recorded.
- **Grades were decided at entry or derived from the thresholds.** Then the honest framing is that
  the cohort tests *transportability of the rule base to Nigerian audiograms*, not agreement with an
  independent clinician. The kappa stays; the claim changes; the paper is weaker but true.

**Action:** Question 1 of `EMAIL_to_OAUTHC_team.md`, now with the manuscript's own sentences quoted to
the team so the consequence of the answer is clear. The useful reply is not "they were all copied"
but "these ears were copied, those were decided at entry".

## 4. The calibration offset: a finding, not a bug to be fixed before publication

110 of the 122 disagreements run one direction: the index calls the middle of the scale one grade
worse than the reference. 45 of 70 moderate ears and 58 of 79 moderately severe ears.

This is a calibration question about the published score-to-label thresholds, not an implementation
defect, and it must **not** be repaired inside a validation study: silently recalibrating the index
on the validation data would invalidate the validation. Report it as the principal limitation, state
the mechanism (the defuzzified score sits high in the middle of the range and saturates at 95.51 dB
in the profound band), and put the recalibration in a versioned v0.4 with its own held-out check.

## 5. Two arithmetic statements in the external-validation section need checking

**a. The sensitivity analysis mixes two denominators.** Line 300 reads: *"Restricted to the 390 ears
scored natively, without the flagged fallbacks, kappa was 0.948."* The clean run gives:

| Basis | Ears | Quadratic kappa |
|---|---|---|
| All ears | 410 | 0.949 |
| Excluding the 4 by-construction severity fallbacks | **406** | **0.948** |
| Excluding all 20 flagged ears (the 390-ear EDA run) | 390 | 0.947 |

So "390 ears" and "0.948" belong to different analyses. Either the basis is 406 ears at 0.948, or 390
at 0.947. The sentence appears twice — line 128 announces "a sensitivity analysis restricted to the
390 ears scored natively" and line 300 reports it — so the correction has to be made in both places.
This is a one-character-per-digit fix, but it is the sort of internal inconsistency a statistical
reviewer finds first, and it sits in the paragraph that carries the paper's headline external result.

**b. The N should be stated against the same scheme it was computed under.** The manuscript reports
the external kappa as agreement against the Clark six-category scheme, which is right and matches the
pre-specified reference. Worth one sentence making explicit that the shipped batch script in
`scripts/validate_oatuhc.py` implements a *five*-grade variant and was not used for these figures —
otherwise a reader who re-runs the repository's own validator gets 0.975 on 344 ears and cannot
reconcile it with the paper.

## 6. What this becomes when the blockers are cleared

Two outputs, not one:

1. **Clinical validation of the FAI in a Nigerian tertiary cohort** — 205 patients, 410 ears,
   six-grade primary, five-grade sensitivity, Bland–Altman against PTA-4, boundary stratification.
   This is the companion to the NHANES preprint, not a replacement for it: different population,
   different comparator, and it answers the objection that a threshold framework was validated only
   on American survey data.
2. **A data-quality note on retrospective audiometry extraction** — 59 ears with bone conduction
   worse than air conduction, 143 ceiling codes written as measured levels, 48.8 per cent of ears
   missing 3 kHz, 2023 entirely absent. Short, useful, and the sort of paper that makes reviewers
   trust the larger one.

## One number to fix before either is written

Four effect sizes are circulating for one index: **0.93 on 3,912** (NHANES, WHO reference, used on
the CV), **0.89 on 1,029** (NHANES test set, the SSRN preprint), **0.946 on 3,913** (NHANES test set
against Clark PTA-4, the Scientific African manuscript), and **0.949 on 410 ears** (the Ile-Ife
cohort, Clark). They are not necessarily inconsistent — different populations, references and
denominators — but each document must say which is which, and the manuscript must name one as
primary. A reviewer who finds 0.89 in the preprint and 0.949 in the paper with no explanation will
read it as selective reporting, whether or not it is.
