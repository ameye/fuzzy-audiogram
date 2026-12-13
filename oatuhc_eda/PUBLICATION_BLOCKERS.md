# Publication blockers: OAUTHC fuzzy audiogram validation

**Written:** 13 December 2026 · **Data:** 410 ears, 205 patients, OAUTHC Department of
Otorhinolaryngology · **Index:** Fuzzy Audiometric Index 0.3.1
**Companion documents:** `EDA_REPORT.md` (rebased on this run 13 December), `AGREEMENT_RERUN.md`,
`DATA_AUDIT_FIELD_GUIDE.md`, `EMAIL_to_OAUTHC_team.md`

---

## 1. The grading scheme: what to report, and why the choice cannot be made now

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

## 2. Ethics: the record holds a request, not an approval

`oatuhc_protocol/` contains `oatuhc_erc_cover_letter.qmd` — a cover letter *submitting the protocol
for ethical clearance* and requesting a waiver of consent for retrospective use of archived records.
It does not contain an approval letter, a reference number or an approval date.

A retrospective study of 410 patient audiograms cannot be published without that document, and no
journal will accept the manuscript without an ethics statement naming the committee and the
approval reference. This is administrative, it costs nothing, and it gates everything else.

**Action:** obtain the OAUTHC Ethics and Research Committee approval letter with its reference
number and date, and file it in `oatuhc_protocol/` as a PDF next to the cover letter. The email
draft asks for it in the same message as the data questions, because both go to the same department.

## 3. The reference standard: `consultant_grade` is 100 per cent populated

The protocol says the consultant's grade is recorded "only where explicitly documented; blank
otherwise". The file has it for all 410 ears. A 100 per cent fill rate from chart review is not
credible on its face, and the variable behaves like a derived measure rather than an independent
human read.

This matters more than it looks. **Objective 2 of the protocol is agreement between the index and
the clinician's own grade.** Until the provenance of that column is known, Objective 2 cannot be
reported at all, and the paper's validation claim rests on agreement with a rule-based reference
(Clark) rather than with a clinician. Those are different claims, and the second is the stronger one.

**Action:** Question 1 of the email. The useful answer is not "they were all copied from the notes"
but "these ears were decided at entry, those were copied", because the former converts Objective 2
from unreportable to reportable on a subset.

## 4. The calibration offset: a finding, not a bug to be fixed before publication

110 of the 122 disagreements run one direction: the index calls the middle of the scale one grade
worse than the reference. 45 of 70 moderate ears and 58 of 79 moderately severe ears.

This is a calibration question about the published score-to-label thresholds, not an implementation
defect, and it must **not** be repaired inside a validation study: silently recalibrating the index
on the validation data would invalidate the validation. Report it as the principal limitation, state
the mechanism (the defuzzified score sits high in the middle of the range and saturates at 95.51 dB
in the profound band), and put the recalibration in a versioned v0.4 with its own held-out check.

## 5. What this becomes when the four are cleared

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

Three effect sizes are circulating for one index: **0.93 on 3,912** (NHANES, WHO reference, used on
the CV), **0.89 on 1,029** (NHANES test set, the SSRN preprint), and **0.949 on 410 ears** (this
cohort, Clark). They are not necessarily inconsistent — different populations, references and
denominators — but each document must say which is which, and the manuscript must name one as
primary. A reviewer who finds 0.89 in the preprint and 0.949 in the paper with no explanation will
read it as selective reporting, whether or not it is.
