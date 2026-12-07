# Supplementary Tables S3 and S4 — reporting and risk-of-bias appraisal

## Table S3. TRIPOD+AI checklist

Item numbers follow TRIPOD+AI (Collins et al., BMJ 2024). "Location" refers to the
section of the main text.

| # | Item | Location | Statement |
|---|---|---|---|
| 1 | Title | Title | Identifies the study as the development and validation of a fuzzy inference model for graded audiometric classification |
| 2 | Abstract | Abstract | Structured; reports cohort, index, reference standard, agreement and the decision analysis |
| 3 | Rationale | 1 | Explains why crisp grading discards information and what a graded output would add |
| 4 | Objectives | 1, end | To develop and validate an interpretable graded severity mapping and to test whether it changes a decision |
| 5 | Data sources | 2.1 | Three NHANES cycles (1999–2000, 2011–2012, 2015–2016), public examination files |
| 5a | Data access | 5.4 | Public, unrestricted; extract dates and file names given |
| 6 | Study setting | 2.1 | Population-based examination survey, not a clinical diagnostic setting; stated as an applicability limit |
| 7 | Participants | 2.2 | Adults 20–69 with complete air-conduction thresholds at all seven frequencies in at least one ear |
| 7a | Eligibility | 2.2 | Exclusions for missing thresholds, sentinel codes and no-response handling described |
| 8 | Data preparation | 2.2, 2.4 | Cleaning conventions, 666 no-response censoring, 5 dB quantisation stated |
| 9 | Outcome | 2.3 | Reference grade from PTA-4 under two schemas (Clark; WHO 2021); **explicitly a deterministic function of the predictors** |
| 9a | Outcome definition timing | 2.3 | Grade computed from the same audiogram, not from follow-up; consequence discussed in 4.2 and 4.5 |
| 10 | Predictors | 2.1, 2.4 | Seven air-conduction thresholds; derived slope, notch depth and asymmetry features specified |
| 10a | Predictor measurement | 2.4 | All available at the time of the audiogram; no post-hoc information used |
| 11 | Sample size | 2.2 | 19,623 ears / 9,843 participants; 15,710 training and 3,913 test ears. No a priori power calculation — the cohort is fixed, which is stated |
| 12 | Missing data | 2.2 | Complete-case at the predictor level; no imputation; counts of excluded ears reported |
| 13 | Model type | 2.4 | Mamdani fuzzy inference system, 42 rules, centroid defuzzification; no learned weights |
| 13a | Model specification | 2.4 | Membership functions, rule antecedents and consequents fully specified (Table S1) |
| 13b | Model calibration | 2.4 | Percentile cores fitted on the training split; FAI-to-label cut points fitted on the training split |
| 14 | Model performance | 3.3–3.5 | Weighted kappa, agreement, MAE, Spearman, sensitivity/specificity, Bland–Altman |
| 14a | Calibration of probabilities | 3.4, 3.6 | Logistic calibration fitted on training data; Brier, log loss, ECE reported |
| 15 | Model evaluation | 2.3, 3.3 | Participant-level 80/20 split, no participant in both parts; single held-out set, no resampling of the split |
| 16 | Model interpretation | 2.4, 2.6 | Rule trace, membership degrees and configuration output described as the interpretation layer |
| 17 | Fairness | 4.5 | Age band limited to 20–69; sex and ethnicity not used as inputs; differential performance by subgroup not assessed and stated as a gap |
| 18 | Model output | 2.4 | Continuous index 0–100, a graded membership vector, and a category label after calibration |
| 19 | Open science | 5.4 | Code, partition construction, pipeline and verification scripts public; pre-specified analysis order in the repository history |
| 20 | Funding | Declarations | Unfunded |
| 21 | Conflicts of interest | Declarations | None |
| 22 | Data availability | 5.4 | Third-party public data, not re-deposited; code deposited |
| 23 | Protocol registration | 4.5 | No registered protocol; stated, and the consequences for selective reporting acknowledged |
| 24 | Patient and public involvement | 4.5 | None; stated |
| 25 | Generative AI use | Declarations | Disclosed; no statistic or datum produced by an AI tool |

## Table S4. PROBAST+AI appraisal of this model

The model is appraised with the same instrument a reader would use, because a paper
that reports agreement statistics derived from its own reference standard should
say so in the vocabulary of risk of bias rather than in a limitations paragraph.

| Domain | Signalling question | Judgement | Justification |
|---|---|---|---|
| **Participants** | Was a representative spectrum of participants included? | Low | Population-based survey, consecutive examination, all participants aged 20–69 with complete audiometry |
| | Were participants selected on the outcome or a related measure? | Low | Selection used audiometric completeness only |
| **Predictors** | Were predictors available at the time of the index test? | Low | Seven thresholds are the audiogram itself |
| | Were predictors measured without knowledge of the outcome? | Low | Outcome is computed from the predictors; no observer judgement involved |
| **Outcome** | Was the outcome defined and measured without knowledge of predictors? | **High** | The reference grade is a deterministic thresholding of PTA-4, which is itself a predictor. Agreement is therefore partly definitional |
| | Is the outcome a proxy for a clinical endpoint? | **High** | Severity grade is an administrative construct, not a patient-important outcome. The self-report analysis (3.6) is the only comparison against an outcome neither index defines |
| **Analysis** | Was there separation of training and evaluation data? | Low | Participant-level split, verified free of overlap |
| | Was the sample size adequate? | Low for the primary schema; **unclear** for the moderate-or-worse stratum (117 events) | Confidence intervals reported; the rare strata are thin |
| | Were all eligible participants included in the analysis? | Low | Exclusions counted and described |
| | Was overfitting or optimism addressed? | Low | No parameters learned from the evaluation set; calibration fitted on training data only |
| | Were calibration and discrimination reported? | Low | Both reported, with proper scoring rules |
| | Was net benefit assessed? | Low (present) | Decision-curve analysis and reclassification reported against the schema (3.5) and against self-report (3.6) |
| **Overall risk of bias** | | **High for agreement statistics; low for the decision analysis against self-report** | Stated in 4.2 and 4.5 |
| **Applicability** | Intended use population | **Unclear** for clinical diagnosis | Derived in a survey population; not validated in a diagnostic clinic or in children or adults over 69 |
| | Intended role of the model | Low for triage and screening support | The intended role is a decision layer on top of an existing audiogram, not a replacement for it |
