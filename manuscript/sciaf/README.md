# Scientific African submission package

Built from the AIIM version of the FAI manuscript (`manuscript/aiim/manuscript_aiim.qmd`), with an
external validation cohort added. The development analysis is unchanged; what is new is the OAUTHC
validation, the dual affiliation, the second author and the shape of the document.

Rebuild: `python3 scripts/build_sciaf.py && PYTHONPATH= /opt/hermes-agent/.venv/bin/python scripts/finalize_sciaf.py`

## Compliance, measured in the built file

| Requirement (Scientific African, research paper) | Limit | This manuscript |
|---|---|---|
| Abstract, structured, Background / Methods / Results / Conclusions | 250 words | **249** |
| Keywords | 1–7 | **6** |
| Body, Introduction to Conclusion, excluding references | 7,500 words | **6,824** |
| Tables and figures combined in the main text | 6 | **6** (3 tables, 3 figures) |
| References | 40 | **23** |

## The external validation: two references, and why

**Corrected 14 December 2026.** The first build of this package called the validation reference "the
attending clinicians' own six-category grade". It was not. `stage5_rerun.py` computes the reference
by thresholding PTA-4 at 25/40/55/70/90, so the first result was the index against a rule built from
the same thresholds it consumes. That is a transfer test, not a clinical agreement test, and the
wording was wrong.

`oatuhc_eda/stage6_consultant.py` now scores the index against the grade **recorded in the clinical
file** as well, and both are reported:

| Reference | Quadratic kappa (95% CI) | Exact | Within one grade |
|---|---|---|---|
| Derived from PTA-4 at the protocol cut-points | 0.949 (0.938–0.958) | 70.2% | 99.5% |
| Grade recorded by the clinician | **0.911 (0.889–0.928)** | 56.3% | **97.8%** |

Only the second is a comparison with clinical judgement, and it holds. The first is the number the
construction predicts, so it is evidence that the mapping transfers and nothing more, and the paper
now says that in those words.

One caveat travels with the second: `consultant_grade` is populated for all 410 ears, which the
data dictionary says should not happen, and its even distribution suggests it may have been
completed during data entry. Question 20 in `QUESTIONS_for_OAUTHC_manuscript.md` asks the department
to settle it. If the answer is "assigned at entry", the manuscript's sentence about an independent
judgement comes out and the derived-rule comparison carries the validation alone.

## Sampling: the archive is not consecutive

410 ears over a **2020–2026** window; **40 of 78 months** contain records; **2023 is entirely
absent**; five months hold exactly 22 ears. The Methods now describes the cohort as the records
available in the departmental file rather than a consecutive series, and the limitations state what
that costs: if the ears that survived are not a random subset, the figures describe the archive, not
the clinic, and the denominator cannot be recovered from the file.

Note this contradicts the extraction window given orally on 14 December ("2026"), which would have
covered eight ears from one year. The file says 2020–2026; the manuscript now says
January 2020 to [FILL: last month] 2026.

## The results behind it

Source: `oatuhc_eda/stage5.json`, the clean re-run of 15 November 2026 over 410 ears from 205
patients at the Department of Otorhinolaryngology, Obafemi Awolowo University Teaching Hospitals
Complex. The index (version 0.3.1) was applied without re-estimation: no membership function, rule,
rule weight or cut-point was altered. That is what makes it an external validation rather than a
second development.

| Statistic | Value |
|---|---|
| Quadratic-weighted kappa | 0.949 (0.938 to 0.958), cluster bootstrap by patient, design effect 1.17 |
| Unweighted kappa | 0.642 |
| Exact agreement | 70.2% (288 of 410) |
| Within one grade | 99.5% |
| Mean absolute grade error | 0.302 grades |
| Direction of error | 110 ears higher, 12 lower — roughly 9:1 over-grading |
| Flagged fallbacks | 20 ears (4.9%): 4 severity, 16 configuration |
| Native-only sensitivity | kappa 0.948 on 390 ears |

The over-grading is reported as a finding, not smoothed: the clinicians assigned 70 ears to
moderate and the index 20, and the clinicians 54 to severe against the index's 114. Section 5.5
argues the mechanism from the construction (the percentile cores were fitted where 88% of ears were
normal, so the partition spends its resolution low and middle-scale ears defuzzify upward) and says
explicitly that refitting on the clinical distribution was deliberately not done.

## Placement: what Q1 means here

- **JCR**: JIF 3.7, category Multidisciplinary Sciences, percentile rank 77.1, which is roughly
  32 of 140 and therefore **Q1**. The journal is in **ESCI**, not SCIE, and Clarivate has included
  ESCI titles in the JIF category rankings since June 2024. The quartile is real and it is computed
  against a category that now contains ESCI titles as well as SCIE ones.
- **Scopus**: CiteScore 6.7, rank 22 of 171, 87th percentile, **Q1**.
- **SCImago**: SJR 0.641 (2025), best quartile **Q1**, h-index 64.
- Acceptance rate 16%; submission to first decision 7 days.

## Cost, and why the affiliation matters

Gold open access only, no subscription route. APC **USD 950**. Nigeria is a Research4Life **Group B**
country, which attracts a **50% discount rather than a waiver**, so about USD 475. Two mechanics:

1. Eligibility follows the **corresponding author's affiliation**, so the corresponding address in
   this manuscript is the OAUTHC one.
2. The discount must be **requested at submission**. It is not applied automatically and the window
   closes when the manuscript enters review.

That is the whole reason for the dual affiliation. It only works if the OAU/OAUTHC appointment is
real and current: the discount is a claim about the corresponding author's institution, and a claim
that does not survive a check is worse than paying the full APC.

## Files

- `Manuscript_SCIAF.docx` — the submission file, Bookman Old Style 12 pt justified, numbered sections.
- `Manuscript_SCIAF.qmd` — the source; edit this and rebuild rather than editing the `.docx`.
- `Manuscript_SCIAF.pdf` — reading copy only, not for upload.
- `Highlights.docx` / `Highlights.md` — five bullets, longest 80 characters.
- `Supplementary_Material.docx` — captions for Tables S5 to S8 and Figures S1 and S2.
- `tables/` — Table_1 to Table_3 (main), Table_S5 to Table_S8 (supplementary, S8 generated from
  `stage5.json` so its numbers cannot drift from the analysis).
- `figures/` — Figure_1 to Figure_3, Figure_S1, Figure_S2.
- `Cover_Letter.md` — leads with the negative finding and now with the external validation.
- `references_sciaf.bib`, `elsevier-vancouver.csl`.

## Outstanding before upload

**Two placeholders remain**: the extraction window at each end of 2026. Everything else is filled.

- **Second author:** Samuel Oluyomi Ayodele, name taken from the ERC clearance certificate rather
  than from the byline of earlier papers, where the surname appears as Adeyemo. Degrees are omitted
  because Elsevier's byline does not carry them; add them only if he wants them there.
- **Ethics:** ERC/2026/10/25, final determination 22 October 2026, valid twelve months to 21 October
  2027, on a committee registered nationally (NHREC/17/03/2021) and internationally
  (IRB/IEC/0004553). The certificate is filed at `ethics/OAUTHC_ERC_clearance_ERC-2026-10-25.pdf`.
- **CRediT for the second author:** Data curation, Investigation, Resources, Writing - review and
  editing. Conceptualisation is reserved for the first author, as instructed. To be edited by the
  author before submission.

### The certificate names one investigator

The clearance certificate names **Dr Samuel Oluyomi Ayodele** alone as investigator. The submission
names two authors. Whether the first author is on the approved protocol, or is using data supplied
under the investigator's approval, has to be settled before upload: an ethics statement that
disagrees with the certificate is the sort of thing a careful editor checks. If the protocol's
investigator list was amended, the amended letter should be filed beside the certificate.

## Two bibliography entries are unused

`ellis2021` and `goodman1965` are in the `.bib` and cited nowhere. Harmless, since only cited
entries are printed.
