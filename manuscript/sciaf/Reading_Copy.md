---
bibliography: references_sciaf.bib
csl: elsevier-vancouver.csl
lang: en-GB
---

# A Mamdani fuzzy inference framework for graded pure-tone audiometric classification: development, validation, and open-source implementation {.unnumbered}

Sanyaolu A. Ameye^a,b,\*^ and Samuel Oluyomi Ayodele^a^

^a^Department of Otorhinolaryngology, Obafemi Awolowo University Teaching Hospitals Complex, Ile-Ife, Nigeria

^b^Department of Otorhinolaryngology, King Fahad Specialist Hospital, Tabuk, Saudi Arabia

ORCID: 0000-0002-5217-7997

^\*^Corresponding author. E-mail: sanyaameye@hotmail.com

**Article type:** Research paper

**Section:** Life and Health Sciences (LIF)

## Abstract {.unnumbered}

**Background.** Pure-tone audiometry reports seven thresholds that practice collapses into an average graded against fixed cut-points, so ears differing by less than test-retest error fall into different categories.

**Methods.** Three NHANES cycles (1999-2016) gave 15,710 training and 3,913 test ears. Six trapezoidal membership functions formed a Ruspini partition, and a 42-rule Mamdani system with centroid defuzzification produced the Fuzzy Audiometric Index. Agreement was measured by weighted kappa, decision-curve analysis and net reclassification, against the reference grade and self-reported difficulty in 1,962 participants, with 2,000 resamples. It was then applied unchanged to 410 archived Nigerian clinical ears. Reporting followed TRIPOD+AI and PROBAST+AI.

**Results.** Weighted kappa was 0.946, with 99.2% clear of a severity boundary and 86.3% within 5 dB of one. Against the reference grade the AUROC was 0.989 against 1.000 for the average. Against self-reported difficulty the AUROC was 0.729 (95% CI 0.697-0.763) against 0.744 (0.711-0.778), categorical net reclassification -0.011 (-0.060 to 0.039), and net benefit within 0.004 of the crisp rule. In the Nigerian ears weighted kappa was 0.911 (0.889 to 0.928) against the grade recorded by the clinician, with 97.8% within one grade and a bias towards over-grading.

**Conclusions.** The index preserves gradation and the audit trail at no measurable cost to decision utility. Its contribution is representation, not accuracy, and it transfers to a clinical population it was not built on.

**Keywords:** audiometry; fuzzy inference; hearing loss; interpretability; decision support; external validation

# Introduction

Pure-tone audiometry reports hearing threshold in decibels at seven octave and inter-octave frequencies from 0.25 to 8 kHz. Each ear is therefore observed as a short vector sampled in the frequency domain, not as a scalar. Clinical practice discards that structure. The seven values are condensed into a pure-tone average (PTA), and the average is graded against fixed cut-points, most commonly the six-category Clark scheme [@clark1981] or the five-category WHO tables [@who1997]. The convention is simple, and it is embedded in reporting standards, disability assessment and hearing-aid candidacy criteria worldwide.

Those limits belong to the decision layer, not to the measurement. A continuous quantity is quantised into six bins, so a single step of the pure-tone average can change a diagnosis and a meaningful difference inside a bin goes unseen. The boundaries are administrative. Test-retest variability of ±5 dB [@stuart1991] exceeds the distance between adjacent categories, which leaves many ears within measurement noise of a verdict; re-test them and the label moves. Averaging discards configuration as well, so a flat loss and a notched one can share an average and imply different pathologies. No category label carries trajectory.

Approaches that soften these boundaries already exist. Machine-learning systems read digitised audiogram images and label the same crisp severity levels. What produced the label stays out of sight [@achakulvisut2025]. Data-driven profiling recovers phenotypes in much the same way [@saak2022; @saak2025]. Both answer a different question. What is at stake here is representation. Gradation has to stay visible in the measured quantity, and the reasoning has to stay legible to the clinician who acts on the result.

Fuzzy set theory fits that requirement. Membership functions express partial belonging, and a Mamdani system [@mamdani1975] states its rules in terms a clinician can read and, where necessary, modify. Read as a signal-processing object, the inference system is a deterministic map from the seven-dimensional threshold vector to a six-dimensional vector of severity memberships that sums to one. It is bounded and piecewise continuous, and it sits on top of the measurement as an interpretable decision layer of the kind the journal's scope describes. Fuzzy approaches have reached clinical diagnosis [@adlassnig1986] and EEG-based dementia staging [@amezquita2021]. None published so far integrates severity classification, configuration typing, asymmetry and temporal tracking in one inspectable framework validated on population-level data.

This study develops such a framework and validates it on a large nationally representative cohort. We set out to formulate the mapping and its partition property explicitly, and to validate the index on a held-out participant-level split. Its graded output was then benchmarked against probabilistic models under proper scoring rules, the width of the graded region was swept, and the pipeline was rebuilt under a second classification schema, which tests how far the results depend on the schema rather than on the method.

# Theory and calculation

## Fuzzy severity sets and the Ruspini partition

Let $X = [-10, 120]$ be the universe of air-conduction thresholds in dB HL. A fuzzy set $A$ on $X$ is defined by its membership function $\mu_A : X \to [0, 1]$ [@zadeh1965]:

$$A = \{(x, \mu_A(x)) \mid x \in X\} \qquad (1)$$

where $\mu_A(x) = 0$ denotes complete non-membership, $\mu_A(x) = 1$ complete membership, and intermediate values partial membership. Each severity category $S_i$, $i = 1, \dots, 6$, is a trapezoidal fuzzy set parameterised by $[a_i, b_i, c_i, d_i]$, with the core $[b_i, c_i]$ at full membership and left and right shoulders $[a_i, b_i]$ and $[c_i, d_i]$:

$$\mu_i(x) = \begin{cases} 0, & x \le a_i \\ \frac{x - a_i}{b_i - a_i}, & a_i < x \le b_i \\ 1, & b_i < x \le c_i \\ \frac{d_i - x}{d_i - c_i}, & c_i < x \le d_i \\ 0, & x \ge d_i \end{cases} \qquad (2)$$

We chose trapezoids over triangular and Gaussian forms because training-set distributions within each grade were asymmetric and plateau-shaped, which symmetric or unimodal functions capture poorly.

The six functions are constrained to a Ruspini partition [@ruspini1969], that is, a partition of unity:

$$\sum_{i=1}^{6} \mu_i(x) = 1 \quad \text{for all } x \in X \qquad (3)$$

so no threshold is unclassified and none is counted twice. Equation (3) follows from the construction and is not a numerical coincidence. Setting each trapezoid's right foot to the next category's core start, and its left foot to the previous category's core end, makes adjacent shoulders complementary linear ramps. The severity vector $\boldsymbol{\mu}(x) = (\mu_1(x), \dots, \mu_6(x))$ is therefore non-negative and sums to one at every threshold, so it can be scored as a probability distribution over grades.

## Construction of the partition

**Algorithm 1.** Ruspini partition construction from empirical percentiles.

1. Pool all thresholds in the training partition and sort them.
2. For each category $i$, set the core $[b_i, c_i]$ to the empirical 25th and 75th percentiles of the thresholds assigned to that category.
3. Set the right foot of category $i$ to $c_i$ and the left foot of category $i+1$ to $c_i$, so adjacent shoulders meet at the core boundary.
4. Compute each core gap $g_i = b_{i+1} - c_i$. If $g_i$ is below the floor $\gamma$, widen it symmetrically about its midpoint to $\gamma$ and move the adjacent shoulder feet with it.
5. Terminate the outer feet at the ends of the universe. Verify Equation (3) on a dense grid over $X$.

Only step 4 alters a fitted parameter, and it never moves a core. That is what preserves the partition property while enforcing a minimum transition width. The floor $\gamma$ is set so that the graded region is at least as wide as the test-retest variability of the measurement, and its effect is quantified by ablation in Section 4.7.

## Mamdani inference

A Mamdani-type fuzzy inference system [@mamdani1975] has fuzzy sets in both antecedent and consequent. Rule $R_k$ over the threshold vector $x_1, \dots, x_7$ is

$$R_k: \text{IF } x_1 \text{ is } A_{k,1} \text{ AND } \dots \text{ AND } x_7 \text{ is } A_{k,7} \text{ THEN } y \text{ is } B_k \qquad (4)$$

with firing strength, minimum (clipping) implication and max aggregation:

$$\alpha_k = \min_j \mu_{A_{k,j}}(x_j), \quad \mu_{R_k}(y) = \min(\alpha_k, \mu_{B_k}(y)), \quad \mu_{\text{agg}}(y) = \max_k \mu_{R_k}(y) \qquad (5)$$

Conjunction takes the minimum and disjunction the maximum, the Zadeh operators, and the rule base therefore composes by max-min composition.

## Defuzzification and the Fuzzy Audiometric Index

The aggregated consequent is reduced to a scalar by centroid of area on the output universe $Y = [0, 100]$:

$$\text{FAI} = \frac{\int_Y y \, \mu_{\text{agg}}(y) \, dy}{\int_Y \mu_{\text{agg}}(y) \, dy} \qquad (6)$$

Equation (6) is evaluated in discrete form on a 101-point grid. The index is reported on a 0-100 scale; for comparison with the reference grade it is mapped onto decibels by a linear transfer fitted on the training partition (Section 3.9).

## The mapping as an interpretable decision layer

Equations (2)-(6) define a deterministic map

$$F : \mathbb{R}^7 \to [0,1]^6 \times [0,100], \quad F(\mathbf{x}) = \left(\boldsymbol{\mu}(\mathrm{PTA}_4(\mathbf{x})), \text{FAI}(\mathbf{x})\right) \qquad (7)$$

The components of this map carry properties a crisp grader lacks. Output is bounded, so no input yields an undefined or out-of-range grade. Both membership functions and clipping implication are piecewise linear, and the centroid of a max-aggregate of such functions varies continuously with the input, so the map is continuous. The severity component is a partition of unity, which puts partial belonging on the record where it can be inspected.

The graded region is the width over which two adjacent memberships are both non-zero. Widen it past the ±5 dB test-retest variability of pure-tone audiometry, and a re-test that moves a threshold by the measurement error shifts membership between categories. The label itself does not flip. That is the behaviour a decision layer should show at a boundary, so the width is a design parameter with a clinical meaning rather than a smoothing constant. At the recording resolution of these data the pure-tone average moves in 1.25 dB steps, so a 10 dB graded region spans eight attainable values. Section 4.7 sweeps the width.

Interpretability here is structural. The rule base can be enumerated, each rule read as a sentence, and the contribution of a rule to a given output is its firing strength $\alpha_k$. A clinician or regulator can review the decision layer directly instead of auditing a surrogate.

# Materials and methods

## Study design and data source

This was a cross-sectional secondary analysis of audiometric data from three National Health and Nutrition Examination Survey (NHANES) cycles that administered air-conduction pure-tone audiometry to adults aged 20-69 years in 1999-2000 (AUX1), 2011-2012 (AUX_G) and 2015-2016 (AUX_I) [@nhanes2024aux1; @nhanes2024auxg; @nhanes2024auxi]. Thresholds were recorded at 500, 1000, 2000, 3000, 4000, 6000 and 8000 Hz in each ear. They follow standard clinical practice in 5 dB steps, and every threshold in the three cycles is a multiple of 5 dB. A four-frequency pure-tone average of such thresholds therefore takes values in 1.25 dB steps, which is the resolution at which the membership functions are evaluated.

## Study sample and data cleaning

Ears with NHANES sentinel codes (666 no response at maximum output, 777 refused, 888 could not obtain, 999 did not come) and missing-value placeholders were excluded, and the valid range was clipped to -10 to 120 dB HL. Ears with complete thresholds at all seven frequencies formed the analysis set.


## External validation cohort

The index was validated outside its development population in the Department of Otorhinolaryngology at Obafemi Awolowo University Teaching Hospitals Complex, Ile-Ife, Nigeria. Archived clinical pure-tone audiograms were extracted retrospectively from the departmental record for patients attending between January 2020 and June 2026. 205 patients contributed 410 ears; no ear was excluded on the grounds of its thresholds, and the age range was 18 to 98 years (median 60, IQR 41 to 72) with 158 male and 252 female patients.

The extract is an archive, not a consecutive series. Of the 78 months in the window, 40 contain any records, 2023 contains none at all, and several months hold exactly 22 ears, which is the signature of extraction to a target rather than of patients presenting in sequence. The cohort is therefore described throughout as the records available in the departmental file, and what that means for representativeness is stated in the limitations rather than assumed away.

Two reference standards were used, and they are not equivalent. The first is the six-category grade derived from the four-frequency pure-tone average at the protocol cut-points of 25, 40, 55, 70 and 90 dB, which is the same scheme applied to the development and internal test sets. Because that grade is a deterministic thresholding of four of the seven thresholds the index consumes, agreement with it measures whether the mapping transfers to a new population, not whether it agrees with a clinician. The second is the grade recorded in the clinical file. The department confirmed that this grade was assigned while the record was being entered for the study rather than copied from a contemporaneous clinical note, so it is not an independent judgement and is nowhere described as blinded; it is labelled the recorded clinical grade throughout and is reported beside the derived rule rather than relied on as a reference.

The index was applied without re-estimation. No membership function, rule, rule weight, label threshold or cut-point was altered and no threshold was recalibrated to the new population, which is what makes this an external validation in the sense that TRIPOD+AI defines rather than a second development. Version 0.3.1 of the implementation was used. Agreement was summarised by quadratic-weighted and unweighted kappa, exact agreement, agreement within one grade and mean absolute grade error, with confidence intervals from a cluster bootstrap that resamples patients rather than ears, because the two ears of a patient are not independent (design effect 1.17).

Where the rule base returned no fired consequent for an output, the index reports a flagged fallback rather than a silent value. Four ears (1.0%) had no fired severity consequent and were graded by the crisp WHO category with the index score reported as missing, and 16 ears (3.9%) had no fired configuration consequent, which was reported as undetermined. Twenty ears in all (4.9%) required one such fallback and none required two, and a sensitivity analysis restricted to the 390 ears scored natively is reported below.
## Train-test split

The clean-ear dataset was split at the participant level into training (80%) and held-out test (20%) sets, so both ears of a participant remained in the same partition and bilateral correlation could not leak across the split. The split used a fixed seed and no stratification. Membership functions, optimisation, rule development and FAI-to-label calibration were performed on the training set alone, and all reported metrics on the held-out test set.

## Membership function fitting

Thresholds were assigned to six severity categories and Equation (2) was fitted per category by Algorithm 1, with cores at the 25th and 75th percentiles of the training-set thresholds in each category. The categories follow the Clark scheme at 25, 40, 55, 70 and 90 dB HL [@clark1981], the convention in most clinical reporting. Clark defined those tiers on the three-frequency average, and they are applied here to the four-frequency window that WHO later adopted for grading. WHO's own grade tables instead run from a normal limit of 25 dB HL through four impaired grades at 26-40, 41-60, 61-80 and 81 dB HL or greater [@who1991; @who1997], and its 2021 revision uses seven categories at 15 dB steps [@who2021]. The 2021 schema was validated alongside and is reported as a companion analysis.

A data-driven fit can leave a core gap narrower than the ±5 dB test-retest variability the graded region represents, so the floor $\gamma$ of Algorithm 1 was set to 10 dB. This value was chosen before the held-out evaluation and evaluated by ablation over 4 to 16 dB. Retaining the percentile cores, each trapezoid's left foot was set to the previous category's core end and its right foot to the next category's core start, so adjacent shoulders are complementary linear ramps that cross at 0.5 at the midpoint of the core gap.

## Configuration and asymmetry fuzzification

Audiogram slope, the decibel change from 500 Hz to 4 kHz, was fuzzified into five categories (Rising < -5 dB, Flat -5 to 12 dB, Gently Sloping 12-28 dB, Steeply Sloping 28-45 dB and Precipitous >45 dB). A notch module quantifies the 4 kHz dip relative to the mean of the 2 kHz and 8 kHz thresholds, fuzzified into No Notch, Shallow Notch (<15 dB) and Deep Notch (≥15 dB).

Asymmetry was fuzzified into Symmetric (≤15 dB), Mildly (16-30 dB), Moderately (31-45 dB) and Severely Asymmetric (>45 dB). The operational criterion is the maximum absolute difference across frequencies, which is more sensitive than either definition Suen et al. evaluated, the AAO-HNS criterion of a pure-tone-average difference above 15 dB and the Veterans Affairs criterion of 20 dB or more across two contiguous frequencies or 10 dB or more across three [@suen2021]. No standard criterion for asymmetry exists.

## Rule base

A Mamdani-type fuzzy inference system [@mamdani1975] was constructed with 42 expert-derived rules in three functional groups. 12 severity rules map fuzzified thresholds to the severity output, 14 configuration rules classify audiogram shape, and 4 complex-interaction rules cover contour presentations the severity group does not capture. A further 12 rules map inter-aural asymmetry to a separate referral output. Asymmetry points to unilateral pathology, not to a poorer-hearing ear, so it does not feed severity. The 42-rule base serves both single-ear and bilateral input, so the validated configuration and the deployed one coincide. Under the single-ear protocol the asymmetry input is zero and the referral output is inert.

Inference follows Equations (4)-(6), with max-min composition, fuzzy union aggregation and centroid defuzzification, which gives the FAI on a 0 to 100 scale. The severity rules take the PTA-4 speech-frequency average as their primary threshold input, which matches the reference standard. That keeps the FAI comparable to the standard it is validated against, at the cost of making agreement with PTA-4 partly a matter of construction. Frequency-resolved information enters through the slope, notch and asymmetry inputs and through the per-frequency membership vectors.

## Probabilistic comparator models

A crisp label carries no graded information, so the fuzzy output was benchmarked against probabilistic multi-class models under proper scoring rules instead of agreement alone. The graded output is the six Ruspini memberships evaluated at the primary threshold. Those values are non-negative and sum to one, which makes them a probability distribution over severity that can be scored as one.

Two feature sets were used. The primary threshold alone matches the information the fuzzy severity rules consume, while the seven frequency thresholds provide the full audiogram and contain the four thresholds defining the reference label. Six models were fitted on training data and evaluated on the test set. These were proportional-odds ordinal logistic regression [@mccullagh1980] and multinomial logistic regression on each feature set, plus gradient boosting and a random forest on the seven-frequency set, each scored by multi-class Brier score, log loss, expected calibration error and quadratic-weighted kappa. A uniform distribution provided a reference floor.

## Comparator schemas

The categories are a labelling convention, not part of the method. The pipeline was therefore rebuilt under the WHO 2021 schema (seven categories at 20, 35, 50, 65, 80 and 95 dB HL) with the same cohort, split, core fitting, construction and calibration. The two arms differ only in schema. The six-category system was additionally scored against the 2021 reference, which quantifies the cost of a mismatch between the fitted categories and the boundaries claimed.

## Evaluation metrics

Primary metrics were weighted Cohen's κ (quadratic weights), mean absolute error, and agreement stratified by borderline (±5 dB of a boundary) and clear-case (≥6 dB) status. Bland-Altman analysis compared the FAI with PTA-4 once a linear transfer fitted on the training partition had mapped the index onto the decibel scale. Per-class sensitivity, specificity and precision were reported so that the contribution of the majority class to the aggregate figures stays visible.

## Decision analysis

Agreement metrics cannot show that a graded output helps a decision, so two decision
analyses were pre-specified [@vickers2006], and both are reported because neither alone is honest.

The first uses the reference grade as the criterion: hearing loss of any degree
(PTA-4 > 25 dB, Clark) and moderate-or-worse loss (PTA-4 > 40 dB). This criterion is
a deterministic threshold of PTA-4, so the comparison is decided in advance: the
average can reach an AUROC of 1.000 by construction and the graded index cannot. It
is reported to quantify what smoothing costs, not to choose between the two.

The second uses a criterion neither index defines: self-reported hearing difficulty
from the NHANES audiology questionnaire ("General condition of hearing", AUQ054 in
2011-2016 and AUQ130 in 1999-2000), dichotomised at "a little trouble" or worse
(codes ≥ 3). Refused and don't-know responses (7, 77, 9, 99) were dropped rather
than imputed. The outcome is answered once per person, so the analysis is at person
level, with the worse ear (highest PTA-4) representing the person; analysing ears as
independent would understate the intervals.

For both criteria a risk probability was obtained by two-parameter logistic
calibration of each index, fitted on the training split only. Net benefit was
computed as NB = TP/n - (FP/n)·(p_t/(1-p_t)) across threshold probabilities from 0.01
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

## Temporal tracking

The NHANES cycles analysed here are repeated cross-sectional surveys with no repeat audiometry on any participant, so no longitudinal audiometric sub-cohort could be constructed and the temporal tracking module, which applies fuzzy-adapted ASHA ototoxicity criteria [@asha1994] to FAI trajectories, is demonstrated on illustrative scenarios (Figure S1). Prospective validation would require serial audiometry in a monitored population, including extended high-frequency testing from 9 to 20 kHz, where ototoxic change appears first.

## Software and reproducibility

Analyses used Python, with scikit-fuzzy v0.5.0 for inference, scikit-learn v1.9 and statsmodels v0.14 for the comparators, and SciPy v1.18 for testing. Every number, table and figure in this article is generated by committed code from the released NHANES files; verification scripts that re-derive the reported values and check the partition property accompany the pipeline.

## Ethics statement

The NHANES component is a secondary analysis of de-identified data released for public use and required no ethics approval. The OAUTHC component was approved by the Ethics and Research Committee of Obafemi Awolowo University Teaching Hospitals Complex, a committee registered with the National Health Research Ethics Committee of Nigeria (NHREC/17/03/2021) and with the Office for Human Research Protections (IRB/IEC/0004553). The clearance certificate is protocol ERC/2026/10/25, final determination made on 22 October 2026, valid for twelve months from that date to 21 October 2027, and covers the retrospective analysis of archived clinical audiometry from the department; the certificate names Dr Samuel Oluyomi Ayodele as investigator. The protocol requested a waiver of informed consent for the use of existing records, no patient was contacted and no clinical procedure was performed. Data were de-identified at extraction, no key linking the analysis file to a patient record was created, and all analysis was performed on the de-identified extract.

# Results

## Cohort characteristics

The cohort comprised 10,889 adults aged 20-69. After exclusions, 19,623 ears from 9,843 adults had complete air-conduction thresholds at all seven frequencies, of which 15,710 ears (7,881 participants) fell in the training set and 3,913 (1,962 participants) in the test set. Thresholds were right-skewed with a floor effect at 0 to 10 dB HL and rose from 11.2 dB HL at 500 Hz to 27.4 dB HL at 8 kHz, a gradient consistent with age-related and noise-induced high-frequency loss. Under the Clark six-category scheme applied to PTA-4 [@clark1981], 88.1% of ears were normal, 8.7% mild, 2.2% moderate, 0.6% moderately severe, 0.3% severe and 0.1% profound.

Nearly one in five ears (17.8%) fell within ±5 dB of a boundary, where crisp classification is least certain.

## Membership function construction

The percentile-based optimisation produced the Ruspini-partition functions shown in Figure 1 (parameters in Table S1), with transition bands of 13.6, 10.0, 10.0, 10.0 and 10.9 dB from normal to profound. Verification confirmed the memberships sum to 1 at every sampled threshold across the 0 to 120 dB universe, with a maximum deviation of zero, so Equation (3) holds numerically as well as by construction. Adjacent memberships cross at 0.5 at 23.2, 40.4, 57.1, 71.1 and 90.5 dB (Figure 1). The calibrated FAI-to-label cut points are fitted, not geometric, and sit at 23.8, 48.9, 63.8, 66.4 and 95.0.

![](/workspace/fuzzy-audiogram/bspc/submission/figures/Figure_1.png){#fig1 width=16cm}

**Figure 1.** Trapezoidal membership functions for the six hearing loss severity categories, arranged as a formal Ruspini partition. Successive functions share their feet with their neighbours' cores, so adjacent shoulders are complementary linear ramps that cross at 0.5 and memberships sum to 1 at every threshold across the 0 to 120 dB universe. Transition bands measure 13.6, 10.0, 10.0, 10.0 and 10.9 dB from normal to profound.


## Classification agreement with the reference grade

On the test set the FAI achieved weighted Cohen's κ = 0.946 against the Clark PTA-4 grade, with 96.9% overall agreement and a mean absolute error of 4.32 dB. Agreement was 99.2% for clear cases (≥6 dB from a boundary) and 86.3% within the borderline zone (±5 dB, 17.8% of test ears). Spearman's correlation was 0.812, restricted in range because 89.1% of test ears are normal and the upper tail is compressed. Kappa and MAE are the more direct agreement measures here.

Sensitivity was 0.978 for normal ears and 0.977 for mild, fell to 0.507 for moderate and recovered to 0.885 for moderately severe (Table 1). Macro-averaged sensitivity came to 0.891 against the 96.9% overall figure, which the normal majority determines. Of 122 disagreements, 101 moved upward by one grade and 21 downward; that upward bias increases false-positive referrals.

**Table 1.** Classification performance on the held-out test set (n = 3,913 ears).

| Severity category | n | Sensitivity (95% CI) | Specificity (95% CI) | Precision (95% CI) |
|---|---|---|---|---|
| Normal | 3,486 | 0.978 (0.973–0.983) | 1.000 (0.991–1.000) | 1.000 (0.999–1.000) |
| Mild | 310 | 0.977 (0.954–0.989) | 0.974 (0.968–0.979) | 0.763 (0.719–0.802) |
| Moderate | 73 | 0.507 (0.395–0.618) | 0.997 (0.995–0.999) | 0.787 (0.651–0.880) |
| Moderately severe | 26 | 0.885 (0.710–0.960) | 0.995 (0.993–0.997) | 0.561 (0.410–0.701) |
| Severe | 12 | 1.000 (0.757–1.000) | 1.000 (0.999–1.000) | 1.000 (0.757–1.000) |
| Profound | 6 | 1.000 (0.610–1.000) | 1.000 (0.999–1.000) | 1.000 (0.610–1.000) |


## Agreement and distance from the severity boundary

Agreement recovered with distance from the boundary (Figure S1b), rising from 86.3% within ±5 dB to 91.0% at 10 dB and 94.3% at 15 dB. Bland-Altman analysis (Figure S1a) compared the FAI with PTA-4 after a linear transfer fitted on the training partition mapped the index onto decibels, FAI = 0.890 × PTA + 3.11 (r = 0.887). The sub-unity slope follows from centroid defuzzification, which returns the centre of mass of the aggregated output and compresses the ends of the universe. The mean difference was -0.13 dB with 95% limits of agreement -11.5 to +11.2 dB, and the bias was proportionate at 0.13 dB per decibel.

## Probabilistic comparison with machine-learning models

The probabilistic benchmark (Table 2) separates the models that saturate from the ones that do not. A proportional-odds ordinal logistic regression on the primary threshold alone reproduced the reference grade exactly in all 3,913 test ears, with a Brier score and log loss of 0.0000, and so did the same model on all seven frequencies. The reference label is therefore not a prediction target. It is a deterministic thresholding of the pure-tone average, so agreement metrics cannot discriminate between models. Any model that can represent monotone thresholds recovers it exactly, and the residuals measure only how well each approximation fits a step function.

**Table 2.** Probabilistic benchmark on the held-out test set (n = 3,913 ears).

| Model | Features | Weighted κ | Accuracy | Brier | Log loss | ECE |
|---|---|---|---|---|---|---|
| Ordinal logistic | PTA-4 | 1.0000 | 100.0% | 0.0000 | 0.0000 | 0.0000 |
| Ordinal logistic | 7 frequencies | 0.9995 | 100.0% | 0.0005 | 0.0071 | 0.0003 |
| Multinomial logistic | PTA-4 | 0.9958 | 99.8% | 0.0138 | 0.0297 | 0.0228 |
| Multinomial logistic | 7 frequencies | 0.9953 | 99.7% | 0.0097 | 0.0212 | 0.0142 |
| Gradient boosting | 7 frequencies | 0.9832 | 99.1% | 0.0136 | 0.0302 | 0.0021 |
| Random forest | 7 frequencies | 0.9685 | 98.4% | 0.0294 | 0.0540 | 0.0238 |
| FAI membership vector | PTA-4 | 0.9453 | 96.9% | 0.0482 | 0.0810 | 0.0266 |
| Uniform reference | — | 0.0000 | 89.1% | 0.8333 | 1.7918 | 0.7242 |


Among the models that do not saturate, the FAI membership vector returned a Brier score of 0.0482, log loss 0.0810 and expected calibration error 0.0266, against 0.0136, 0.0302 and 0.0021 for gradient boosting on the richer seven-frequency input. The ensemble was better on every metric, so the index is not competitive on accuracy. Read on a single threshold instead of seven, its arg-max recovered the reference grade at kappa 0.9453.

## Decision analysis against the reference grade

On the held-out ears the index did not exceed the rule it smooths, which is the
expected arithmetic. For any hearing loss (10.9% of test ears) the AUROC was 0.989
(95% CI 0.986 to 0.991) against 1.000 for PTA-4, and net benefit at a
10% threshold probability was 0.104 against 0.109, a difference of
0.005 (Figure 2a). For moderate-or-worse loss (3.0% of ears) the AUROC was
0.998 (0.997 to 0.999) against 1.000, and net benefit at the same
threshold was 0.026 against 0.030, a difference of 0.003
(Figure 2b). Categorical net reclassification was -0.171 (95% CI
-0.203 to -0.140) for any loss and -0.169 (-0.239 to
-0.105) for moderate-or-worse loss; continuous net reclassification is not
reported for this criterion, because with a perfect reference classifier it is
degenerate and would report only that the average is the outcome.

![](/workspace/fuzzy-audiogram/figures/fig_dca_nri.png){#fig2 width=16cm}

**Figure 2.** Decision-curve analysis against the reference grade on the held-out test set, showing net benefit of the FAI, the PTA-4 step rule, treat-all and treat-none strategies for (a) any hearing loss (PTA-4 > 25 dB) and (b) moderate-or-worse loss (PTA-4 > 40 dB). Both indices were calibrated to risk on the training partition. The PTA-4 rule scores a perfect AUROC because the grade it is compared against is derived from it, so this panel measures the cost of smoothing and not the value of the index.


Both strategies exceeded treat-all at every threshold probability. The gap of about
0.005 in net benefit is the price of the transition bands, and it appears in the
same place the graded output is produced: at the boundary. That is a cost, not a
benefit, and it is stated here rather than buried. Table 3a collects these figures.

**Table 3.** Decision analysis. Net benefit at selected threshold probabilities, categorical and continuous net reclassification, and discrimination, against (a) the reference grade, which is a deterministic threshold of PTA-4, and (b) self-reported hearing difficulty, which neither index defines. Confidence intervals from 2,000 participant-level bootstrap resamples.

| Criterion | N (events, %) | AUROC FAI (95% CI) | AUROC PTA-4 | NRI categorical (95% CI) | NB FAI | NB PTA-4 | p_t |
|---|---|---|---|---|---|---|---|
| Reference grade: any loss | 3,913 (427, 10.9%) | 0.989 (0.986–0.991) | 1.000 | -0.171 (−0.203–−0.140) | 0.1042 | 0.1091 | 0.10 |
| Reference grade: moderate or worse | 3,913 (117, 3.0%) | 0.998 (0.997–0.999) | 1.000 | -0.169 (−0.239–−0.105) | 0.0265 | 0.0299 | 0.10 |
| Self-reported difficulty | 1,962 (297, 15.1%) | 0.729 (0.697–0.763) | 0.744 | -0.010 (−0.060–0.039) | 0.0323 | 0.0283 | 0.30 |

*Confidence intervals in parentheses. The submitted Table 3 carries one column per statistic; this is the same data set to the page width. p_t is the threshold probability at which net benefit is reported.*


## Decision analysis against self-reported hearing

The criterion that neither index defines gives a different picture. Among 1,962
held-out participants, 297 (15.1%) reported at least "a little trouble"
hearing. Discrimination was 0.729 (95% CI 0.697 to 0.763) for the
index against 0.744 (0.711 to 0.778) for the pure-tone average - a
difference of 0.015, well inside the overlap of the intervals.

Net benefit was positive and close to the crisp rule across the whole clinically
plausible range (Figure 3). The index was slightly lower at a 10% threshold
(0.071 against 0.075) and slightly higher at 20%, 30% and 50%
(0.032 against 0.028 at 30%); every difference is under 0.005 in absolute
net benefit. Categorical net reclassification was -0.010 (95% CI -0.060
to 0.039), with -0.013 among participants who reported difficulty and
0.003 among those who did not: no reclassification advantage in either
direction (Table 3b, Table S7). Continuous net reclassification was -0.309 (-0.430 to
-0.191), favouring the average, which reflects how finely the continuous
average tracks reported difficulty rather than any loss of clinical ground.

![](/workspace/fuzzy-audiogram/figures/fig_dca_selfreport.png){#fig3 width=16cm}

**Figure 3.** Decision-curve analysis against self-reported hearing difficulty ("a little trouble" or worse) among 1,962 held-out participants, with each index calibrated to risk on the training partition. Neither index defines this criterion. Net benefit is positive and within 0.005 of the crisp rule across the range of threshold probabilities a clinic would use; the crossing points reflect differences in how finely each index tracks reported difficulty, not a difference in whom they refer.


The clinical reading is that the two agree about who needs attention, and the graded
output adds information the average cannot express - how far inside or outside a
category an ear sits - at no cost in net benefit.

## Transition-width ablation

Flooring the core gaps at 10 dB against the raw percentile gaps, which ranged from 5.7 to 13.6 dB, moved weighted kappa from 0.9437 to 0.9460 (+0.0022, 95% CI -0.0014 to +0.0058), borderline agreement from 85.9% to 86.3% and clear-case agreement from 99.0% to 99.2%. The raw gaps were therefore already behaving like a floor near 4 dB, and the deployed setting buys a small, non-significant gain over them.

Sweeping the floor from 4 to 16 dB in 2 dB steps made the deployed setting the best-performing floor (Table S5); every setting except 4 dB differed significantly from 10 dB. Absolute error nevertheless fell monotonically with width, from 4.34 to 4.17 dB. Categorical and continuous agreement therefore diverge, since wider shoulders smooth the graded output and blur the boundary at the same time.

## Validation under the WHO 2021 schema

Under the 2021 schema the framework performed better on every metric except raw overall agreement (Table S6), with kappa 0.961 against 0.946, mean absolute error 3.69 dB against 4.32, and rho 0.840 against 0.800. Borderline agreement was 90.5%, measured over the harder population, since the 2021 boundaries place 29.7% of ears within ±5 dB of one against 17.8%. Scoring the six-category system against the 2021 reference returned kappa 0.864.


## External validation in a Nigerian clinical cohort

Agreement with the protocol rule was high. Quadratic-weighted kappa against the six-category grade derived from PTA-4 was 0.949 (0.938 to 0.958), unweighted kappa 0.642, exact agreement 70.2% (288 of 410 ears) and agreement within one grade 99.5%, with a mean absolute error of 0.302 of a grade. Restricted to the 390 ears scored natively, without the flagged fallbacks, kappa was 0.948, so the fallbacks do not carry the result. That figure is the one the construction predicts: the reference is a thresholding of four of the same seven thresholds, so a partition fitted to reproduce that mapping should reproduce it in a new population, and the number is evidence of transfer rather than of clinical agreement.

Agreement with the grade recorded in the clinical file was lower and is reported for completeness rather than as an independent reference, because the grade was assigned during data entry for the study. Quadratic-weighted kappa was 0.911 (0.889 to 0.928), exact agreement 56.3% (231 of 410 ears), agreement within one grade 97.8%, and mean absolute error 0.461 of a grade. Substantial, but not the near-identity the derived rule produces, and it does not carry the weight of an independent judgement.

The errors were not symmetric under either reference. Against the derived rule the index graded 110 ears higher and 12 lower, and against the recorded clinical grade 125 higher and 54 lower: roughly nine to one against two to three, always in the direction of over-grading. The distributions show where it comes from. The clinicians recorded 58 ears normal, 111 mild, 59 moderate, 94 moderately severe, 39 severe and 49 profound, and the index returned 99, 64, 20, 66, 114 and 47. Against the derived rule the clinicians' grades were 95, 65, 70, 79, 54 and 47. Under both, the largest single shift is out of the moderate category, which the index assigned to 20 ears against 59 and 70, and into severe, which it assigned to 114 against 39 and 54. In a clinical population carrying far more impairment than a survey sample the index reads the middle of the distribution as more severe than the clinician does.
## Clinical case studies

Four synthetic archetypes illustrate the framework (Figure S2, threshold arrays in Table S2). Case B is the most informative. A noise-induced notch with a normal PTA-4 of 22.5 dB returned FAI 21.2, while its configuration output identified a precipitous notched profile the severity grade alone misses.

# Discussion

## Principal findings

A Mamdani fuzzy inference system was developed and validated that maps pure-tone thresholds onto a continuous index while preserving the information crisp classification discards. On held-out NHANES ears the FAI achieved weighted kappa 0.946 and matched the crisp grade in 99.2% of clear cases. The system reproduces standard practice without disturbing it. The reference label proved to be a deterministic thresholding of the pure-tone average, so agreement cannot measure a graded representation. Behaviour near the boundary carries the signal. Agreement falls to 86.3% there, against 99.2% for unambiguous ears. Widening the graded region left agreement essentially unchanged.

## Agreement cannot evidence the graded representation

The probabilistic benchmark produced the key result. A proportional-odds ordinal logistic regression recovered the reference grade exactly in all 3,913 test ears with a Brier score of zero, which is not a strong model but proof the label is a deterministic monotone function of the pure-tone average. The mechanism is complete quasi-separation. The maximum-likelihood estimate diverges and has no interior optimum, so the fitted probabilities are exactly 0 and 1. Agreement metrics therefore saturate, and kappa cannot show a graded representation to be better.

The remaining differences separate the approximations. Gradient boosting, on seven-frequency input, scored kappa 0.9832 against the memberships' 0.9453, with a lower Brier score (0.0136 against 0.0482), lower log loss (0.0302 against 0.0810) and better calibration (expected calibration error 0.0021 against 0.0266). On one threshold instead of seven the index carries an information disadvantage no construction removes, and the probabilistic properties discriminate. What it offers instead is an inspectable rule base, a graded output no crisp classifier provides, and defined behaviour at the boundaries where graders disagree. Membership degrees are not probabilities. They express graded belonging to a category, the vagueness of a boundary, not the aleatory uncertainty of an outcome, and they are scored as a distribution over grades rather than as a belief about one.

## What the decision analysis adds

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
this is free - not evidence that it is better.

## The classification schema is a parameter

The construction is not tied to the 25/40/55/70/90 boundaries, which trace to Clark. The same cores, partition and calibration applied to the 2021 boundaries produced a better-calibrated system with lower absolute error, so the framework is schema-agnostic and agreement figures are interpretable only against the schema they were computed with. A change to WHO's grade table would require recalibration, not redesign. A Takagi-Sugeno-Kang system would avoid the boundary compression of centroid defuzzification and map onto decibels directly, but it replaces the linguistic consequent with a numeric one and gives up the rule trace a clinician can read and a regulator can review. That trace is why we kept a Mamdani architecture.

## What the independent cohort adds

The external validation answers the question the internal analysis cannot, but only in part, and the part matters enough to state plainly. Against the protocol rule the weighted kappa of 0.949 is what a faithful mapping produces, because that rule is a thresholding of the same average the index consumes. Against the grade recorded in the clinical file, it is 0.911 with 97.8% of ears within one category. That grade was assigned during data entry rather than written as an independent judgement, so the derived rule is the reference that carries the validation; the recorded grade is still reported because it is the comparison a reviewer will ask about, and it shows the index within one category of the hospital's own grading in almost every ear. The representation travels; what does not travel perfectly is the boundary.

It also does not travel without bias. The error direction reverses under both references, from two to one upward in the survey cohort to roughly nine to one and two to three upward here, and the distributions localise it in the middle of the scale. The most likely explanation is the one the construction predicts. The percentile cores were fitted on a population in which 88% of ears were normal, so the partition spends most of its resolution between 0 and 40 dB and the moderately severe and severe cores are wide. Ears that fall between cores defuzzify by the centre of the fired consequents, and in a clinical population, where 119 of 410 ears are severe or profound against 101 of 1,962 in the test set, that interpolation lands above the clinician's category. Refitting the cores on a clinical distribution would move the boundaries and very probably remove the bias, and that was deliberately not done, because re-estimation on the validation cohort would have turned the only external test in this paper into a second development.

What the cohort cannot settle is selection. The archive holds 40 of the 78 months in the window and nothing at all from 2023, and five months hold exactly 22 ears. If the ears that survived into the file are not a random subset of the clinic's work, the agreement figures describe the archived population and not the department's practice, which is the honest scope of the claim made here.

## Clinical implications

In triage the FAI could flag patients who straddle a severity boundary, so a borderline case can be monitored instead of being forced into a category that misstates it. Prescriptive methods such as NAL-NL2 [@keidser2011] and DSL [@scollie2005] already derive frequency-specific gain from the full audiogram, so the index is not a fitting prescription. Its contribution is automated triage and remote screening, and a configuration summary for notched or sloping patterns the PTA obscures. For ototoxicity monitoring, the temporal module flags sub-threshold FAI changes without a PTA boundary crossing, an early warning conventional staging misses and that requires prospective validation.

## Comparison with prior work

The results are consistent with the computational audiology literature. Object-detection systems that read audiograms and label severity [@achakulvisut2025] achieve strong accuracy but are not inspectable, and clustering-based profiling [@saak2022; @saak2025] recovers phenotypes without an explicit decision a clinician can interrogate. This study adds that such comparisons are confounded when the target is a deterministic function of its inputs, and that graded outputs need proper scoring rules. No previously published fuzzy system integrates severity classification, configuration typing, asymmetry and temporal tracking in one inspectable framework validated with a participant-level split.

## Limitations

Only air-conduction thresholds were used, so the framework grades combined loss and cannot separate sensorineural from conductive or mixed components. The complex-interaction rules therefore capture contour rather than pathophysiological mixed loss. The rule base has not undergone formal Delphi consensus. The three cycles covered adults aged 20 to 69 years, so children and older adults are not represented and extended high-frequency audiometry was not covered. Thresholds were recorded in 5 dB steps, which caps the resolution at the 1.25 dB steps the input average can take; a 1 dB audiometer would populate the same graded region more finely without changing the construction.

Asymmetry enters the system through a separate referral output and not through severity. An ear is graded on what that ear measured, so a 55 dB pure-tone average is graded on its own thresholds rather than on how far it differs from the contralateral side. Asymmetry points to unilateral pathology and raises a referral recommendation; it does not amplify peripheral loss. In the single-ear protocol used for validation the asymmetry input is zero and the referral output inert, so the reported figures are unaffected by this design choice.

The World Report on Hearing [@who2021] lowered the normal boundary to 20 dB HL and added a complete-loss category. The reference standard used here, and the frequency band the severity rules share with it, mean agreement is partly by construction. The benchmark quantifies that dependence without removing it, since the exact reconstruction shows the ceiling is definitional. This limits what any agreement figure can mean, and is why the graded outputs and probabilistic metrics carry the argument. The case studies are synthetic, not patient records. Whether the FAI predicts hearing-aid outcomes or surgical candidacy has not been assessed.

The PROBAST+AI appraisal is reported rather than summarised (Table S4). It rates the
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

The external cohort has limits of its own, and the first is selection. It is an archive rather than a consecutive series: 40 of 78 months populated, no records from 2023, and several months holding exactly 22 ears. If the records that survived are not a random subset of the department's audiometry, the agreement figures describe the archive rather than the clinic, and no analysis in this paper can test that, because the denominator, the ears that did not survive, is unknown and unknowable from the file. The reference standard carries a second limit. The grade written by the clinician was recorded once, without a repeat to measure its reliability, and the department confirmed that it was assigned during data entry rather than copied from a contemporaneous note. It is therefore not an independent judgement, which is why the derived rule is reported beside it and carries the validation rather than being replaced by it. The upward bias of roughly nine to one against the rule and two to three against the clinician means the index over-grades in a clinical population, which is the safer direction for a triage instrument that refers rather than withholds, but it is a bias and it is not corrected here. Twenty ears required a flagged fallback where the rule base fired no consequent, which is a gap in coverage rather than a numerical error, and the gaps cluster at the closed right edge of the universe and in three antecedent combinations the rules never combine.

## Generalisability and future directions

Additional inputs can be accommodated by adding membership functions and rules, and a calculator with a REST API for EHR integration has been deployed for evaluation. Future work will validate the system prospectively, explore neuro-fuzzy approaches such as ANFIS [@jang1993] that learn rule parameters while remaining interpretable, and test whether the graded index improves on the crisp grade in predicting speech-in-noise performance or hearing-aid outcomes.

# Conclusions

The Fuzzy Audiometric Index provides a continuous, frequency-resolved, interpretable classification of hearing loss that preserves the gradation lost to crisp thresholds. Formulated as a partition-of-unity mapping from the audiometric threshold vector to a graded severity vector, its auditability comes from the construction and not from a post-hoc explanation. Validated on held-out NHANES ears, it agrees substantially with the reference classification while preserving borderline, configuration and graded information. The probabilistic benchmark shows the reference label is a deterministic thresholding of its input, so agreement cannot evidence a graded representation. A seven-frequency learner outperforms the index on accuracy and calibration, which places its value in interpretability and in the graded output, not in accuracy. The implementation is open source and the reported results are reproducible from committed code.

# CRediT authorship contribution statement {.unnumbered}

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

The audiometric data analysed here are the publicly released NHANES examination files, available without restriction from the U.S. Centers for Disease Control and Prevention and the National Center for Health Statistics [@nhanes2024aux1; @nhanes2024auxg; @nhanes2024auxi]. These are third-party public data and are not re-deposited by the author. The fuzzy inference system, the partition construction, the analysis pipeline, the verification scripts and the synthetic case definitions that generate every number, table and figure in this article are available at https://github.com/ameye/fuzzy-audiogram. The OAUTHC audiograms are hospital patient records and are not available for sharing. The de-identified extract is held under the ethics approval above; requests require the approval of the OAUTHC Ethics and Research Committee.

# References {.unnumbered}

::: {#refs}
:::
# Supplementary material {.unnumbered}

Tables S5 to S7 and Figures S1 and S2 were moved to supplementary material to keep the main text within the journal's limit of six tables and figures combined; Table S8 reports the external validation in the OAUTHC clinical cohort and is the supplementary item the main text relies on most.

**Table S5.** Transition-width sweep. Same construction and same calibration at every setting; only the floor on the core gap differs. A 4 dB floor is equivalent to the raw percentile gaps, which ranged from 5.7 to 13.6 dB.

| Floor (dB) | Weighted κ | Borderline (±5 dB) | MAE (dB) | Difference vs 10 dB | 95% CI |
|---|---|---|---|---|---|
| 4 | 0.9437 | 85.9% | 4.34 | −0.0022 | −0.0058 to +0.0014 |
| 6 | 0.9436 | 85.8% | 4.34 | −0.0023 | −0.0037 to −0.0010 |
| 8 | 0.9399 | 85.0% | 4.33 | −0.0060 | −0.0113 to −0.0005 |
| 10 (deployed) | 0.9460 | 86.3% | 4.32 | — | — |
| 12 | 0.9371 | 84.3% | 4.30 | −0.0089 | −0.0135 to −0.0042 |
| 14 | 0.9402 | 84.3% | 4.27 | −0.0058 | −0.0091 to −0.0029 |
| 16 | 0.9371 | 83.9% | 4.17 | −0.0088 | −0.0129 to −0.0052 |

**Table S6.** Validation under the WHO 2021 schema against the Clark six-category scheme. Same cohort, split, percentile-core fitting, Ruspini construction and calibration; only the classification schema differs.

| Metric | Clark six-category (25/40/55/70/90) | WHO 2021 (20/35/50/65/80/95) |
|---|---|---|
| Weighted kappa vs own reference | 0.946 | 0.961 |
| Overall agreement | 96.9% | 96.7% |
| Borderline agreement (±5 dB) | 86.3% | 90.5% |
| Borderline share of test ears | 17.8% | 29.7% |
| Clear-case agreement | 99.2% | 99.3% |
| Spearman rho vs PTA-4 | 0.800 | 0.840 |
| MAE vs PTA-4 (dB) | 4.32 | 3.69 |

**Table S7.** Reclassification table for self-reported hearing difficulty: participants cross-tabulated by FAI risk band and PTA-4 risk band (35% and 60% bands), split by whether they reported difficulty.

| group | PTA-4 band | low (<35%) | intermediate (35–60%) | high (≥60%) |
|---|---|---|---|---|
| reported difficulty | low (<35%) | 197 | 18 | 0 |
| reported difficulty | intermediate (35–60%) | 16 | 16 | 7 |
| reported difficulty | high (≥60%) | 0 | 13 | 30 |
| no difficulty | low (<35%) | 1573 | 20 | 0 |
| no difficulty | intermediate (35–60%) | 27 | 20 | 5 |
| no difficulty | high (≥60%) | 0 | 3 | 17 |

**Table S8.** External validation in the OAUTHC clinical cohort: agreement between the Fuzzy Audiometric Index (version 0.3.1, applied without re-estimation) and the six-category Clark grade assigned by the attending clinician. 410 ears from 205 patients; confidence intervals from a cluster bootstrap resampling patients (design effect 1.17).

| Statistic | vs grade derived from PTA-4 (protocol rule) | vs grade recorded by the clinician |
|---|---|---|
| Ears / patients | 410 / 205 | same cohort |
| Quadratic-weighted kappa (95% CI) | 0.949 (0.938 to 0.958) | 0.911 (0.889 to 0.928) |
| Linear-weighted kappa | 0.848 | 0.763 |
| Unweighted kappa | 0.642 | 0.480 |
| Exact agreement | 70.2% (288) | 56.3% (231) |
| Agreement within one grade | 99.5% | 97.8% |
| Mean absolute grade error | 0.302 | 0.461 |
| Ears graded higher by the index | 110 | 125 |
| Ears graded lower by the index | 12 | 54 |
| Native-only sensitivity, quadratic kappa | 0.948 | n/a |

| Category | Derived from PTA-4 (n) | Recorded by clinician (n) | Index (n) |
|---|---|---|---|
| Normal | 95 | 58 | 99 |
| Mild | 65 | 111 | 64 |
| Moderate | 70 | 59 | 20 |
| Mod. severe | 79 | 94 | 66 |
| Severe | 54 | 39 | 114 |
| Profound | 47 | 49 | 47 |

**Figure S1.** (a) Bland-Altman plot of the difference between FAI and PTA-4 against their mean on the held-out test set. The FAI is a defuzzified index on a 0 to 100 universe rather than a decibel quantity, so it is mapped onto the decibel scale before differencing, using FAI = 0.890 x PTA-4 + 3.11 fitted on the training partition (r = 0.887); bias -0.13 dB, 95% limits of agreement -11.5 to +11.2 dB. (b) Classification agreement as a function of distance from the nearest Clark severity boundary. The FAI matches the crisp grade on 99.2% of clear cases (6 dB or more from a boundary) and returns graded membership on 86.3% of borderline cases (within 5 dB).

![](/workspace/fuzzy-audiogram/bspc/submission/figures/Figure_2.png){#figS1 width=16cm}

**Figure S2.** Clinical case panels for four synthetic archetypes (A borderline mild, B noise notch, C presbycusis, D asymmetric), showing PTA versus FAI labels, membership bar plots and configuration vectors. Coloured background bands indicate WHO severity categories. Threshold arrays are given in Table S2.

![](/workspace/fuzzy-audiogram/bspc/submission/figures/Figure_4.png){#figS2 width=16cm}
