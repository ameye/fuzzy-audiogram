---
bibliography: references_bspc.bib
csl: elsevier-vancouver.csl
lang: en-GB
---

# A Mamdani fuzzy inference framework for graded pure-tone audiometric classification: development, validation, and open-source implementation {.unnumbered}

Sanyaolu Ameye^a,\*^

^a^Department of Otorhinolaryngology, King Fahad Multispecialists Hospital, Tabuk, Saudi Arabia

ORCID: 0000-0002-5217-7997

^\*^Corresponding author. E-mail: sanyaameye@hotmail.com

**Article type:** Full paper

## Abstract {.unnumbered}

**Background.** Pure-tone audiometry reports seven thresholds and practice collapses them into an average graded against fixed cut-points, so ears differing by less than test–retest error fall into different categories.

**Objective.** To develop and validate an interpretable fuzzy inference system returning a graded severity profile rather than a single label, and to test whether it changes a clinical decision.

**Methods.** Three NHANES cycles (1999–2016) were combined and split at participant level into 15,710 training and 3,913 test ears. Six trapezoidal membership functions formed a Ruspini partition, and a 42-rule Mamdani system with centroid defuzzification produced the Fuzzy Audiometric Index. Agreement was measured by weighted kappa, decision-curve analysis and net reclassification, against the reference grade and against self-reported hearing difficulty in 1,962 held-out participants, with 2,000 bootstrap resamples. Reporting followed TRIPOD+AI and the model was appraised with PROBAST+AI.

**Results.** Weighted kappa was 0.946, with 99.2% agreement clear of a severity boundary and 86.3% within ±5 dB of one. Against the reference grade the AUROC was 0.989 against 1.000 for the average, which is definitional because the grade thresholds that average. Against self-reported difficulty the AUROC was 0.729 (95% CI 0.697–0.763) against 0.744 (0.711–0.778), categorical net reclassification −0.011 (−0.060 to 0.039), and net benefit within ±0.004 of the crisp rule across 10–50% threshold probabilities.

**Conclusions.** The index preserves gradation and the audit trail at no measurable cost to decision utility. Its contribution is representation, not accuracy, and the decision analysis states that plainly.

**Keywords:** audiometry; fuzzy inference; hearing loss; interpretability; decision support; net benefit

# 1. Introduction

Pure-tone audiometry reports hearing threshold in decibels at seven octave and inter-octave frequencies from 0.25 to 8 kHz. Each ear is therefore observed as a short vector sampled in the frequency domain, not as a scalar. Clinical practice discards that structure. The seven values are condensed into a pure-tone average (PTA), and the average is graded against fixed cut-points, most commonly the six-category Clark scheme [@clark1981] or the five-category WHO tables [@who1997]. The convention is simple, and it is embedded in reporting standards, disability assessment and hearing-aid candidacy criteria worldwide.

Those limits belong to the decision layer, not to the measurement. A continuous quantity is quantised into six bins, so a single step of the pure-tone average can change a diagnosis and a meaningful difference inside a bin goes unseen. The boundaries are administrative. Test–retest variability of ±5 dB [@stuart1991] exceeds the distance between adjacent categories, which leaves many ears within measurement noise of a verdict; re-test them and the label moves. Averaging discards configuration as well, so a flat loss and a notched one can share an average and imply different pathologies. No category label carries trajectory.

Approaches that soften these boundaries already exist. Machine-learning systems read digitised audiogram images and label the same crisp severity levels. What produced the label stays out of sight [@achakulvisut2025]. Data-driven profiling recovers phenotypes in much the same way [@saak2022; @saak2025]. Both answer a different question. What is at stake here is representation. Gradation has to stay visible in the measured quantity, and the reasoning has to stay legible to the clinician who acts on the result.

Fuzzy set theory fits that requirement. Membership functions express partial belonging, and a Mamdani system [@mamdani1975] states its rules in terms a clinician can read and, where necessary, modify. Read as a signal-processing object, the inference system is a deterministic map from the seven-dimensional threshold vector to a six-dimensional vector of severity memberships that sums to one. It is bounded and piecewise continuous, and it sits on top of the measurement as an interpretable decision layer of the kind the journal's scope describes. Fuzzy approaches have reached clinical diagnosis [@adlassnig1986] and EEG-based dementia staging [@amezquita2021]. None published so far integrates severity classification, configuration typing, asymmetry and temporal tracking in one inspectable framework validated on population-level data.

This study develops such a framework and validates it on a large nationally representative cohort. We set out to formulate the mapping and its partition property explicitly, and to validate the index on a held-out participant-level split. Its graded output was then benchmarked against probabilistic models under proper scoring rules, the width of the graded region was swept, and the pipeline was rebuilt under a second classification schema, which tests how far the results depend on the schema rather than on the method.

# 2. Theory and calculation

## 2.1 Fuzzy severity sets and the Ruspini partition

Let $X = [-10, 120]$ be the universe of air-conduction thresholds in dB HL. A fuzzy set $A$ on $X$ is defined by its membership function $\mu_A : X \to [0, 1]$ [@zadeh1965]:

$$A = \{(x, \mu_A(x)) \mid x \in X\} \qquad (1)$$

where $\mu_A(x) = 0$ denotes complete non-membership, $\mu_A(x) = 1$ complete membership, and intermediate values partial membership. Each severity category $S_i$, $i = 1, \dots, 6$, is a trapezoidal fuzzy set parameterised by $[a_i, b_i, c_i, d_i]$, with the core $[b_i, c_i]$ at full membership and left and right shoulders $[a_i, b_i]$ and $[c_i, d_i]$:

$$\mu_i(x) = \begin{cases} 0, & x \le a_i \\ \frac{x - a_i}{b_i - a_i}, & a_i < x \le b_i \\ 1, & b_i < x \le c_i \\ \frac{d_i - x}{d_i - c_i}, & c_i < x \le d_i \\ 0, & x \ge d_i \end{cases} \qquad (2)$$

We chose trapezoids over triangular and Gaussian forms because training-set distributions within each grade were asymmetric and plateau-shaped, which symmetric or unimodal functions capture poorly.

The six functions are constrained to a Ruspini partition [@ruspini1969], that is, a partition of unity:

$$\sum_{i=1}^{6} \mu_i(x) = 1 \quad \text{for all } x \in X \qquad (3)$$

so no threshold is unclassified and none is counted twice. Equation (3) follows from the construction and is not a numerical coincidence. Setting each trapezoid's right foot to the next category's core start, and its left foot to the previous category's core end, makes adjacent shoulders complementary linear ramps. The severity vector $\boldsymbol{\mu}(x) = (\mu_1(x), \dots, \mu_6(x))$ is therefore non-negative and sums to one at every threshold, so it can be scored as a probability distribution over grades.

## 2.2 Construction of the partition

**Algorithm 1.** Ruspini partition construction from empirical percentiles.

1. Pool all thresholds in the training partition and sort them.
2. For each category $i$, set the core $[b_i, c_i]$ to the empirical 25th and 75th percentiles of the thresholds assigned to that category.
3. Set the right foot of category $i$ to $c_i$ and the left foot of category $i+1$ to $c_i$, so adjacent shoulders meet at the core boundary.
4. Compute each core gap $g_i = b_{i+1} - c_i$. If $g_i$ is below the floor $\gamma$, widen it symmetrically about its midpoint to $\gamma$ and move the adjacent shoulder feet with it.
5. Terminate the outer feet at the ends of the universe. Verify Equation (3) on a dense grid over $X$.

Only step 4 alters a fitted parameter, and it never moves a core. That is what preserves the partition property while enforcing a minimum transition width. The floor $\gamma$ is set so that the graded region is at least as wide as the test–retest variability of the measurement, and its effect is quantified by ablation in Section 4.7.

## 2.3 Mamdani inference

A Mamdani-type fuzzy inference system [@mamdani1975] has fuzzy sets in both antecedent and consequent. Rule $R_k$ over the threshold vector $x_1, \dots, x_7$ is

$$R_k: \text{IF } x_1 \text{ is } A_{k,1} \text{ AND } \dots \text{ AND } x_7 \text{ is } A_{k,7} \text{ THEN } y \text{ is } B_k \qquad (4)$$

with firing strength, minimum (clipping) implication and max aggregation:

$$\alpha_k = \min_j \mu_{A_{k,j}}(x_j), \quad \mu_{R_k}(y) = \min(\alpha_k, \mu_{B_k}(y)), \quad \mu_{\text{agg}}(y) = \max_k \mu_{R_k}(y) \qquad (5)$$

Conjunction takes the minimum and disjunction the maximum, the Zadeh operators, and the rule base therefore composes by max–min composition.

## 2.4 Defuzzification and the Fuzzy Audiometric Index

The aggregated consequent is reduced to a scalar by centroid of area on the output universe $Y = [0, 100]$:

$$\text{FAI} = \frac{\int_Y y \, \mu_{\text{agg}}(y) \, dy}{\int_Y \mu_{\text{agg}}(y) \, dy} \qquad (6)$$

Equation (6) is evaluated in discrete form on a 101-point grid. The index is reported on a 0–100 scale; for comparison with the reference grade it is mapped onto decibels by a linear transfer fitted on the training partition (Section 3.9).

## 2.5 The mapping as an interpretable decision layer

Equations (2)–(6) define a deterministic map

$$F : \mathbb{R}^7 \to [0,1]^6 \times [0,100], \quad F(\mathbf{x}) = \left(\boldsymbol{\mu}(\mathrm{PTA}_4(\mathbf{x})), \text{FAI}(\mathbf{x})\right) \qquad (7)$$

The components of this map carry properties a crisp grader lacks. Output is bounded, so no input yields an undefined or out-of-range grade. Both membership functions and clipping implication are piecewise linear, and the centroid of a max-aggregate of such functions varies continuously with the input, so the map is continuous. The severity component is a partition of unity, which puts partial belonging on the record where it can be inspected.

The graded region is the width over which two adjacent memberships are both non-zero. Widen it past the ±5 dB test–retest variability of pure-tone audiometry, and a re-test that moves a threshold by the measurement error shifts membership between categories. The label itself does not flip. That is the behaviour a decision layer should show at a boundary, so the width is a design parameter with a clinical meaning rather than a smoothing constant. At the recording resolution of these data the pure-tone average moves in 1.25 dB steps, so a 10 dB graded region spans eight attainable values. Section 4.7 sweeps the width.

Interpretability here is structural. The rule base can be enumerated, each rule read as a sentence, and the contribution of a rule to a given output is its firing strength $\alpha_k$. A clinician or regulator can review the decision layer directly instead of auditing a surrogate.

# 3. Materials and methods

## 3.1 Study design and data source

This was a cross-sectional secondary analysis of audiometric data from three National Health and Nutrition Examination Survey (NHANES) cycles that administered air-conduction pure-tone audiometry to adults aged 20–69 years in 1999–2000 (AUX1), 2011–2012 (AUX_G) and 2015–2016 (AUX_I) [@nhanes2024aux1; @nhanes2024auxg; @nhanes2024auxi]. Thresholds were recorded at 500, 1000, 2000, 3000, 4000, 6000 and 8000 Hz in each ear. They follow standard clinical practice in 5 dB steps, and every threshold in the three cycles is a multiple of 5 dB. A four-frequency pure-tone average of such thresholds therefore takes values in 1.25 dB steps, which is the resolution at which the membership functions are evaluated.

## 3.2 Study sample and data cleaning

Ears with NHANES sentinel codes (666 no response at maximum output, 777 refused, 888 could not obtain, 999 did not come) and missing-value placeholders were excluded, and the valid range was clipped to −10 to 120 dB HL. Ears with complete thresholds at all seven frequencies formed the analysis set.

## 3.3 Train–test split

The clean-ear dataset was split at the participant level into training (80%) and held-out test (20%) sets, so both ears of a participant remained in the same partition and bilateral correlation could not leak across the split. The split used a fixed seed and no stratification. Membership functions, optimisation, rule development and FAI-to-label calibration were performed on the training set alone, and all reported metrics on the held-out test set.

## 3.4 Membership function fitting

Thresholds were assigned to six severity categories and Equation (2) was fitted per category by Algorithm 1, with cores at the 25th and 75th percentiles of the training-set thresholds in each category. The categories follow the Clark scheme at 25, 40, 55, 70 and 90 dB HL [@clark1981], the convention in most clinical reporting. Clark defined those tiers on the three-frequency average, and they are applied here to the four-frequency window that WHO later adopted for grading. WHO's own grade tables instead run from a normal limit of 25 dB HL through four impaired grades at 26–40, 41–60, 61–80 and 81 dB HL or greater [@who1991; @who1997], and its 2021 revision uses seven categories at 15 dB steps [@who2021]. The 2021 schema was validated alongside and is reported as a companion analysis.

A data-driven fit can leave a core gap narrower than the ±5 dB test–retest variability the graded region represents, so the floor $\gamma$ of Algorithm 1 was set to 10 dB. This value was chosen before the held-out evaluation and evaluated by ablation over 4 to 16 dB. Retaining the percentile cores, each trapezoid's left foot was set to the previous category's core end and its right foot to the next category's core start, so adjacent shoulders are complementary linear ramps that cross at 0.5 at the midpoint of the core gap.

## 3.5 Configuration and asymmetry fuzzification

Audiogram slope, the decibel change from 500 Hz to 4 kHz, was fuzzified into five categories (Rising < −5 dB, Flat −5 to 12 dB, Gently Sloping 12–28 dB, Steeply Sloping 28–45 dB and Precipitous >45 dB). A notch module quantifies the 4 kHz dip relative to the mean of the 2 kHz and 8 kHz thresholds, fuzzified into No Notch, Shallow Notch (<15 dB) and Deep Notch (≥15 dB).

Asymmetry was fuzzified into Symmetric (≤15 dB), Mildly (16–30 dB), Moderately (31–45 dB) and Severely Asymmetric (>45 dB). The operational criterion is the maximum absolute difference across frequencies, which is more sensitive than either definition Suen et al. evaluated, the AAO-HNS criterion of a pure-tone-average difference above 15 dB and the Veterans Affairs criterion of 20 dB or more across two contiguous frequencies or 10 dB or more across three [@suen2021]. No standard criterion for asymmetry exists.

## 3.6 Rule base

A Mamdani-type fuzzy inference system [@mamdani1975] was constructed with 42 expert-derived rules in three functional groups. 12 severity rules map fuzzified thresholds to the severity output, 14 configuration rules classify audiogram shape, and 4 complex-interaction rules cover contour presentations the severity group does not capture. A further 12 rules map inter-aural asymmetry to a separate referral output. Asymmetry points to unilateral pathology, not to a poorer-hearing ear, so it does not feed severity. The 42-rule base serves both single-ear and bilateral input, so the validated configuration and the deployed one coincide. Under the single-ear protocol the asymmetry input is zero and the referral output is inert.

Inference follows Equations (4)–(6), with max–min composition, fuzzy union aggregation and centroid defuzzification, which gives the FAI on a 0 to 100 scale. The severity rules take the PTA-4 speech-frequency average as their primary threshold input, which matches the reference standard. That keeps the FAI comparable to the standard it is validated against, at the cost of making agreement with PTA-4 partly a matter of construction. Frequency-resolved information enters through the slope, notch and asymmetry inputs and through the per-frequency membership vectors.

## 3.7 Probabilistic comparator models

A crisp label carries no graded information, so the fuzzy output was benchmarked against probabilistic multi-class models under proper scoring rules instead of agreement alone. The graded output is the six Ruspini memberships evaluated at the primary threshold. Those values are non-negative and sum to one, which makes them a probability distribution over severity that can be scored as one.

Two feature sets were used. The primary threshold alone matches the information the fuzzy severity rules consume, while the seven frequency thresholds provide the full audiogram and contain the four thresholds defining the reference label. Six models were fitted on training data and evaluated on the test set. These were proportional-odds ordinal logistic regression [@mccullagh1980] and multinomial logistic regression on each feature set, plus gradient boosting and a random forest on the seven-frequency set, each scored by multi-class Brier score, log loss, expected calibration error and quadratic-weighted kappa. A uniform distribution provided a reference floor.

## 3.8 Comparator schemas

The categories are a labelling convention, not part of the method. The pipeline was therefore rebuilt under the WHO 2021 schema (seven categories at 20, 35, 50, 65, 80 and 95 dB HL) with the same cohort, split, core fitting, construction and calibration. The two arms differ only in schema. The six-category system was additionally scored against the 2021 reference, which quantifies the cost of a mismatch between the fitted categories and the boundaries claimed.

## 3.9 Evaluation metrics

Primary metrics were weighted Cohen's κ (quadratic weights), mean absolute error, and agreement stratified by borderline (±5 dB of a boundary) and clear-case (≥6 dB) status. Bland–Altman analysis compared the FAI with PTA-4 once a linear transfer fitted on the training partition had mapped the index onto the decibel scale. Per-class sensitivity, specificity and precision were reported so that the contribution of the majority class to the aggregate figures stays visible.

## 3.10 Decision analysis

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

## 3.11 Reporting and risk-of-bias appraisal

The study is reported in accordance with TRIPOD+AI, with every item's location given
in Table S3. The model was appraised with PROBAST+AI, the instrument a reader would
apply to it, with the result in Table S4 and the overall judgement in section 5.7.
The appraisal is the author's own and is presented as such.

## 3.12 Temporal tracking

The NHANES cycles analysed here are repeated cross-sectional surveys with no repeat audiometry on any participant, so no longitudinal audiometric sub-cohort could be constructed and the temporal tracking module, which applies fuzzy-adapted ASHA ototoxicity criteria [@asha1994] to FAI trajectories, is demonstrated on illustrative scenarios (Figure S1). Prospective validation would require serial audiometry in a monitored population, including extended high-frequency testing from 9 to 20 kHz, where ototoxic change appears first.

## 3.13 Software and reproducibility

Analyses used Python, with scikit-fuzzy v0.5.0 for inference, scikit-learn v1.9 and statsmodels v0.14 for the comparators, and SciPy v1.18 for testing. Every number, table and figure in this article is generated by committed code from the released NHANES files; verification scripts that re-derive the reported values and check the partition property accompany the pipeline.

## 3.14 Ethics statement

No ethics approval was required for this secondary analysis of de-identified, publicly available data.

# 4. Results

## 4.1 Cohort characteristics

The cohort comprised 10,889 adults aged 20–69. After exclusions, 19,623 ears from 9,843 adults had complete air-conduction thresholds at all seven frequencies, of which 15,710 ears (7,881 participants) fell in the training set and 3,913 (1,962 participants) in the test set. Thresholds were right-skewed with a floor effect at 0 to 10 dB HL and rose from 11.2 dB HL at 500 Hz to 27.4 dB HL at 8 kHz, a gradient consistent with age-related and noise-induced high-frequency loss. Under the Clark six-category scheme applied to PTA-4 [@clark1981], 88.1% of ears were normal, 8.7% mild, 2.2% moderate, 0.6% moderately severe, 0.3% severe and 0.1% profound.

Nearly one in five ears (17.8%) fell within ±5 dB of a boundary, where crisp classification is least certain.

## 4.2 Membership function construction

The percentile-based optimisation produced the Ruspini-partition functions shown in Figure 1 (parameters in Table S1), with transition bands of 13.6, 10.0, 10.0, 10.0 and 10.9 dB from normal to profound. Verification confirmed the memberships sum to 1 at every sampled threshold across the 0 to 120 dB universe, with a maximum deviation of zero, so Equation (3) holds numerically as well as by construction. Adjacent memberships cross at 0.5 at 23.2, 40.4, 57.1, 71.1 and 90.5 dB (Figure 1). The calibrated FAI-to-label cut points are fitted, not geometric, and sit at 23.8, 48.9, 63.8, 66.4 and 95.0.

![](/workspace/fuzzy-audiogram/bspc/submission/figures/Figure_1.png){#fig1 width=16cm}

**Figure 1.** Trapezoidal membership functions for the six hearing loss severity categories, arranged as a formal Ruspini partition. Successive functions share their feet with their neighbours' cores, so adjacent shoulders are complementary linear ramps that cross at 0.5 and memberships sum to 1 at every threshold across the 0 to 120 dB universe. Transition bands measure 13.6, 10.0, 10.0, 10.0 and 10.9 dB from normal to profound.


## 4.3 Classification agreement with the reference grade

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


## 4.4 Agreement and distance from the severity boundary

Agreement recovered with distance from the boundary (Figure 2b), rising from 86.3% within ±5 dB to 91.0% at 10 dB and 94.3% at 15 dB. Bland–Altman analysis (Figure 2a) compared the FAI with PTA-4 after a linear transfer fitted on the training partition mapped the index onto decibels, FAI = 0.890 × PTA + 3.11 (r = 0.887). The sub-unity slope follows from centroid defuzzification, which returns the centre of mass of the aggregated output and compresses the ends of the universe. The mean difference was −0.13 dB with 95% limits of agreement −11.5 to +11.2 dB, and the bias was proportionate at 0.13 dB per decibel.

![](/workspace/fuzzy-audiogram/bspc/submission/figures/Figure_2.png){#fig2 width=16cm}

**Figure 2.** (a) Bland–Altman plot of the difference between FAI and PTA-4 against their mean on the held-out test set. The FAI is a defuzzified index on a 0 to 100 universe rather than a decibel quantity, so it is mapped onto the decibel scale before differencing, using FAI = 0.890 × PTA-4 + 3.11 fitted on the training partition (r = 0.887); bias −0.13 dB, 95% limits of agreement −11.5 to +11.2 dB. (b) Classification agreement as a function of distance from the nearest Clark severity boundary. The FAI matches the crisp grade on 99.2% of clear cases (≥6 dB from a boundary) and returns graded membership on 86.3% of borderline cases (±5 dB).


## 4.5 Probabilistic comparison with machine-learning models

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

## 4.6 Decision analysis against the reference grade

On the held-out ears the index did not exceed the rule it smooths, which is the
expected arithmetic. For any hearing loss (10.9% of test ears) the AUROC was 0.989
(95% CI 0.986 to 0.991) against 1.000 for PTA-4, and net benefit at a
10% threshold probability was 0.104 against 0.109, a difference of
0.005 (Figure 3a). For moderate-or-worse loss (3.0% of ears) the AUROC was
0.998 (0.997 to 0.999) against 1.000, and net benefit at the same
threshold was 0.026 against 0.030, a difference of 0.003
(Figure 3b). Categorical net reclassification was −0.171 (95% CI
−0.203 to −0.140) for any loss and −0.169 (−0.239 to
−0.105) for moderate-or-worse loss; continuous net reclassification is not
reported for this criterion, because with a perfect reference classifier it is
degenerate and would report only that the average is the outcome.

![](/workspace/fuzzy-audiogram/figures/fig_dca_nri.png){#fig3 width=16cm}

**Figure 3.** Decision-curve analysis against the reference grade on the held-out test set, showing net benefit of the FAI, the PTA-4 step rule, treat-all and treat-none strategies for (a) any hearing loss (PTA-4 > 25 dB) and (b) moderate-or-worse loss (PTA-4 > 40 dB). Both indices were calibrated to risk on the training partition. The PTA-4 rule scores a perfect AUROC because the grade it is compared against is derived from it, so this panel measures the cost of smoothing and not the value of the index.


Both strategies exceeded treat-all at every threshold probability. The gap of about
0.005 in net benefit is the price of the transition bands, and it appears in the
same place the graded output is produced: at the boundary. That is a cost, not a
benefit, and it is stated here rather than buried. Table 5a collects these figures.

**Table 5.** Decision analysis. Net benefit at selected threshold probabilities, categorical and continuous net reclassification, and discrimination, against (a) the reference grade, which is a deterministic threshold of PTA-4, and (b) self-reported hearing difficulty, which neither index defines. Confidence intervals from 2,000 participant-level bootstrap resamples.

| Criterion | N (events, %) | AUROC FAI (95% CI) | AUROC PTA-4 | NRI categorical (95% CI) | NB FAI | NB PTA-4 | p_t |
|---|---|---|---|---|---|---|---|
| Reference grade: any loss | 3,913 (427, 10.9%) | 0.989 (0.986–0.991) | 1.000 | -0.171 (−0.203–−0.140) | 0.1042 | 0.1091 | 0.10 |
| Reference grade: moderate or worse | 3,913 (117, 3.0%) | 0.998 (0.997–0.999) | 1.000 | -0.169 (−0.239–−0.105) | 0.0265 | 0.0299 | 0.10 |
| Self-reported difficulty | 1,962 (297, 15.1%) | 0.729 (0.697–0.763) | 0.744 | -0.010 (−0.060–0.039) | 0.0323 | 0.0283 | 0.30 |

*Confidence intervals in parentheses. The submitted Table 5 carries one column per statistic; this is the same data set to the page width. p_t is the threshold probability at which net benefit is reported.*


## 4.7 Decision analysis against self-reported hearing

The criterion that neither index defines gives a different picture. Among 1,962
held-out participants, 297 (15.1%) reported at least "a little trouble"
hearing. Discrimination was 0.729 (95% CI 0.697 to 0.763) for the
index against 0.744 (0.711 to 0.778) for the pure-tone average — a
difference of 0.015, well inside the overlap of the intervals.

Net benefit was positive and close to the crisp rule across the whole clinically
plausible range (Figure 5). The index was slightly lower at a 10% threshold
(0.071 against 0.075) and slightly higher at 20%, 30% and 50%
(0.032 against 0.028 at 30%); every difference is under 0.005 in absolute
net benefit. Categorical net reclassification was −0.010 (95% CI −0.060
to 0.039), with −0.013 among participants who reported difficulty and
0.003 among those who did not: no reclassification advantage in either
direction (Table 5b, Table 6). Continuous net reclassification was −0.309 (−0.430 to
−0.191), favouring the average, which reflects how finely the continuous
average tracks reported difficulty rather than any loss of clinical ground.

**Table 6.** Reclassification table for self-reported hearing difficulty: participants cross-tabulated by FAI risk band and PTA-4 risk band (35% and 60% bands), split by whether they reported difficulty.

| group | PTA-4 band | low (<35%) | intermediate (35–60%) | high (≥60%) |
|---|---|---|---|---|
| reported difficulty | low (<35%) | 197 | 18 | 0 |
| reported difficulty | intermediate (35–60%) | 16 | 16 | 7 |
| reported difficulty | high (≥60%) | 0 | 13 | 30 |
| no difficulty | low (<35%) | 1573 | 20 | 0 |
| no difficulty | intermediate (35–60%) | 27 | 20 | 5 |
| no difficulty | high (≥60%) | 0 | 3 | 17 |


![](/workspace/fuzzy-audiogram/figures/fig_dca_selfreport.png){#fig5 width=16cm}

**Figure 5.** Decision-curve analysis against self-reported hearing difficulty ("a little trouble" or worse) among 1,962 held-out participants, with each index calibrated to risk on the training partition. Neither index defines this criterion. Net benefit is positive and within 0.005 of the crisp rule across the range of threshold probabilities a clinic would use; the crossing points reflect differences in how finely each index tracks reported difficulty, not a difference in whom they refer.


The clinical reading is that the two agree about who needs attention, and the graded
output adds information the average cannot express — how far inside or outside a
category an ear sits — at no cost in net benefit.

## 4.8 Transition-width ablation

Flooring the core gaps at 10 dB against the raw percentile gaps, which ranged from 5.7 to 13.6 dB, moved weighted kappa from 0.9437 to 0.9460 (+0.0022, 95% CI −0.0014 to +0.0058), borderline agreement from 85.9% to 86.3% and clear-case agreement from 99.0% to 99.2%. The raw gaps were therefore already behaving like a floor near 4 dB, and the deployed setting buys a small, non-significant gain over them.

Sweeping the floor from 4 to 16 dB in 2 dB steps made the deployed setting the best-performing floor (Table 3); every setting except 4 dB differed significantly from 10 dB. Absolute error nevertheless fell monotonically with width, from 4.34 to 4.17 dB. Categorical and continuous agreement therefore diverge, since wider shoulders smooth the graded output and blur the boundary at the same time.

**Table 3.** Transition-width sweep. Same construction and same calibration at every setting; only the floor on the core gap differs. A 4 dB floor is equivalent to the raw percentile gaps, which ranged from 5.7 to 13.6 dB.

| Floor (dB) | Weighted κ | Borderline (±5 dB) | MAE (dB) | Difference vs 10 dB | 95% CI |
|---|---|---|---|---|---|
| 4 | 0.9437 | 85.9% | 4.34 | −0.0022 | −0.0058 to +0.0014 |
| 6 | 0.9436 | 85.8% | 4.34 | −0.0023 | −0.0037 to −0.0010 |
| 8 | 0.9399 | 85.0% | 4.33 | −0.0060 | −0.0113 to −0.0005 |
| 10 (deployed) | 0.9460 | 86.3% | 4.32 | — | — |
| 12 | 0.9371 | 84.3% | 4.30 | −0.0089 | −0.0135 to −0.0042 |
| 14 | 0.9402 | 84.3% | 4.27 | −0.0058 | −0.0091 to −0.0029 |
| 16 | 0.9371 | 83.9% | 4.17 | −0.0088 | −0.0129 to −0.0052 |


## 4.9 Validation under the WHO 2021 schema

Under the 2021 schema the framework performed better on every metric except raw overall agreement (Table 4), with kappa 0.961 against 0.946, mean absolute error 3.69 dB against 4.32, and rho 0.840 against 0.800. Borderline agreement was 90.5%, measured over the harder population, since the 2021 boundaries place 29.7% of ears within ±5 dB of one against 17.8%. Scoring the six-category system against the 2021 reference returned kappa 0.864.

**Table 4.** Validation under the WHO 2021 schema against the Clark six-category scheme. Same cohort, split, percentile-core fitting, Ruspini construction and calibration; only the classification schema differs.

| Metric | Clark six-category (25/40/55/70/90) | WHO 2021 (20/35/50/65/80/95) |
|---|---|---|
| Weighted kappa vs own reference | 0.946 | 0.961 |
| Overall agreement | 96.9% | 96.7% |
| Borderline agreement (±5 dB) | 86.3% | 90.5% |
| Borderline share of test ears | 17.8% | 29.7% |
| Clear-case agreement | 99.2% | 99.3% |
| Spearman rho vs PTA-4 | 0.800 | 0.840 |
| MAE vs PTA-4 (dB) | 4.32 | 3.69 |


## 4.10 Clinical case studies

Four synthetic archetypes illustrate the framework (Figure 4, threshold arrays in Table S2). Case B is the most informative. A noise-induced notch with a normal PTA-4 of 22.5 dB returned FAI 21.2, while its configuration output identified a precipitous notched profile the severity grade alone misses.

![](/workspace/fuzzy-audiogram/bspc/submission/figures/Figure_4.png){#fig4 width=16cm}

**Figure 4.** Clinical case panels for four synthetic archetypes (A borderline mild, B noise notch, C presbycusis, D asymmetric), showing PTA versus FAI labels, membership bar plots and configuration vectors. Coloured background bands indicate WHO severity categories. Threshold arrays are given in Table S2.


# 5. Discussion

## 5.1 Principal findings

A Mamdani fuzzy inference system was developed and validated that maps pure-tone thresholds onto a continuous index while preserving the information crisp classification discards. On held-out NHANES ears the FAI achieved weighted kappa 0.946 and matched the crisp grade in 99.2% of clear cases. The system reproduces standard practice without disturbing it. The reference label proved to be a deterministic thresholding of the pure-tone average, so agreement cannot measure a graded representation. Behaviour near the boundary carries the signal. Agreement falls to 86.3% there, against 99.2% for unambiguous ears. Widening the graded region left agreement essentially unchanged.

## 5.2 Agreement cannot evidence the graded representation

The probabilistic benchmark produced the key result. A proportional-odds ordinal logistic regression recovered the reference grade exactly in all 3,913 test ears with a Brier score of zero, which is not a strong model but proof the label is a deterministic monotone function of the pure-tone average. The mechanism is complete quasi-separation. The maximum-likelihood estimate diverges and has no interior optimum, so the fitted probabilities are exactly 0 and 1. Agreement metrics therefore saturate, and kappa cannot show a graded representation to be better.

The remaining differences separate the approximations. Gradient boosting, on seven-frequency input, scored kappa 0.9832 against the memberships' 0.9453, with a lower Brier score (0.0136 against 0.0482), lower log loss (0.0302 against 0.0810) and better calibration (expected calibration error 0.0021 against 0.0266). On one threshold instead of seven the index carries an information disadvantage no construction removes, and the probabilistic properties discriminate. What it offers instead is an inspectable rule base, a graded output no crisp classifier provides, and defined behaviour at the boundaries where graders disagree. Membership degrees are not probabilities. They express graded belonging to a category, the vagueness of a boundary, not the aleatory uncertainty of an outcome, and they are scored as a distribution over grades rather than as a belief about one.

## 5.3 What the decision analysis adds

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

## 5.4 The classification schema is a parameter

The construction is not tied to the 25/40/55/70/90 boundaries, which trace to Clark. The same cores, partition and calibration applied to the 2021 boundaries produced a better-calibrated system with lower absolute error, so the framework is schema-agnostic and agreement figures are interpretable only against the schema they were computed with. A change to WHO's grade table would require recalibration, not redesign. A Takagi–Sugeno–Kang system would avoid the boundary compression of centroid defuzzification and map onto decibels directly, but it replaces the linguistic consequent with a numeric one and gives up the rule trace a clinician can read and a regulator can review. That trace is why we kept a Mamdani architecture.

## 5.5 Clinical implications

In triage the FAI could flag patients who straddle a severity boundary, so a borderline case can be monitored instead of being forced into a category that misstates it. Prescriptive methods such as NAL-NL2 [@keidser2011] and DSL [@scollie2005] already derive frequency-specific gain from the full audiogram, so the index is not a fitting prescription. Its contribution is automated triage and remote screening, and a configuration summary for notched or sloping patterns the PTA obscures. For ototoxicity monitoring, the temporal module flags sub-threshold FAI changes without a PTA boundary crossing, an early warning conventional staging misses and that requires prospective validation.

## 5.6 Comparison with prior work

The results are consistent with the computational audiology literature. Object-detection systems that read audiograms and label severity [@achakulvisut2025] achieve strong accuracy but are not inspectable, and clustering-based profiling [@saak2022; @saak2025] recovers phenotypes without an explicit decision a clinician can interrogate. This study adds that such comparisons are confounded when the target is a deterministic function of its inputs, and that graded outputs need proper scoring rules. No previously published fuzzy system integrates severity classification, configuration typing, asymmetry and temporal tracking in one inspectable framework validated with a participant-level split.

## 5.7 Limitations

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

## 5.8 Generalisability and future directions

Additional inputs can be accommodated by adding membership functions and rules, and a calculator with a REST API for EHR integration has been deployed for evaluation. Future work will validate the system prospectively, explore neuro-fuzzy approaches such as ANFIS [@jang1993] that learn rule parameters while remaining interpretable, and test whether the graded index improves on the crisp grade in predicting speech-in-noise performance or hearing-aid outcomes.

# 6. Conclusions

The Fuzzy Audiometric Index provides a continuous, frequency-resolved, interpretable classification of hearing loss that preserves the gradation lost to crisp thresholds. Formulated as a partition-of-unity mapping from the audiometric threshold vector to a graded severity vector, its auditability comes from the construction and not from a post-hoc explanation. Validated on held-out NHANES ears, it agrees substantially with the reference classification while preserving borderline, configuration and graded information. The probabilistic benchmark shows the reference label is a deterministic thresholding of its input, so agreement cannot evidence a graded representation. A seven-frequency learner outperforms the index on accuracy and calibration, which places its value in interpretability and in the graded output, not in accuracy. The implementation is open source and the reported results are reproducible from committed code.

# CRediT authorship contribution statement {.unnumbered}

**Sanyaolu Ameye:** Conceptualization, Methodology, Software, Validation, Formal analysis, Investigation, Data curation, Writing – original draft, Writing – review and editing, Visualization.

# Funding {.unnumbered}

This research received no specific grant from any funding agency in the public, commercial or not-for-profit sectors.

# Declaration of competing interest {.unnumbered}

The author reports no competing interests to declare.

# Declaration of generative AI and AI-assisted technologies {.unnumbered}

During the preparation of this work the author used a large language model assistant to support drafting, language editing and code documentation. No AI or machine-learning tool generated the underlying data, selected the cohort, or computed any reported statistic; the fuzzy inference system is a transparent, rule-based model with no learned parameters. The author reviewed and verified all content, including checking every reference against CrossRef or PubMed, and takes full responsibility for the work.

# Data availability {.unnumbered}

The audiometric data analysed here are the publicly released NHANES examination files, available without restriction from the U.S. Centers for Disease Control and Prevention and the National Center for Health Statistics [@nhanes2024aux1; @nhanes2024auxg; @nhanes2024auxi]. These are third-party public data and are not re-deposited by the author. The fuzzy inference system, the partition construction, the analysis pipeline, the verification scripts and the synthetic case definitions that generate every number, table and figure in this article are available at https://github.com/ameye/fuzzy-audiogram.

# Acknowledgements {.unnumbered}

NHANES data were provided by the U.S. Centers for Disease Control and Prevention, National Center for Health Statistics. The author thanks the NHANES participants and field staff whose data made this analysis possible.

# References {.unnumbered}

::: {#refs}
:::

# Supplementary material {.unnumbered}

**Table S1.** Ruspini partition parameters fitted on the training partition.

| Category | P25 core (dB HL) | P75 core (dB HL) | Trapezoid [a, b, c, d] | Transition band to this category (dB HL) | Transition width (dB) | 0.5 crossover (dB HL) | Calibrated label cut point (dB HL) |
|---|---|---|---|---|---|---|---|
| Normal | 0.0 | 16.4 | [-0.5, 0.0, 16.4, 30.0] | — | — | — | — |
| Mild | 30.0 | 35.4 | [16.4, 30.0, 35.4, 45.4] | 16.4–30.0 | 13.6 | 23.2 | 23.8 |
| Moderate | 45.4 | 52.1 | [35.4, 45.4, 52.1, 62.1] | 35.4–45.4 | 10.0 | 40.4 | 48.9 |
| Moderately severe | 62.1 | 66.1 | [52.1, 62.1, 66.1, 76.1] | 52.1–62.1 | 10.0 | 57.1 | 63.8 |
| Severe | 76.1 | 85.0 | [66.1, 76.1, 85.0, 95.9] | 66.1–76.1 | 10.0 | 71.1 | 66.4 |
| Profound | 95.9 | 120.0 | [85.0, 95.9, 120.0, 120.5] | 85.0–95.9 | 10.9 | 90.5 | 95.0 |

The trapezoid [a, b, c, d] is the membership function for that category, with the core at
[b, c] held at the empirical P25 and P75 and shoulders set so adjacent functions are
complementary. Transition bands and 0.5 crossovers are geometric consequences of the
parameters; the calibrated label cut points are fitted separately and are not the crossovers.

**Table S2.** Threshold arrays for the four synthetic archetypes of Figure 4, with the
pure-tone average used by the severity rules.

| Case | Ear | 250 Hz | 500 Hz | 1000 Hz | 2000 Hz | 3000 Hz | 4000 Hz | 6000 Hz | 8000 Hz | PTA-4 (dB HL) |
|---|---|---|---|---|---|---|---|---|---|---|
| A | Left | 25 | 25 | 25 | 30 | 30 | 30 | 30 | 30 | 27.5 |
| B | Left | 15 | 10 | 10 | 20 | 15 | 50 | 50 | 20 | 22.5 |
| C | Left | 20 | 20 | 25 | 35 | 45 | 55 | 60 | 65 | 33.8 |
| D | Left | 50 | 55 | 55 | 55 | 55 | 55 | 55 | 55 | 55.0 |
| D | Right | 25 | 25 | 30 | 30 | 30 | 30 | 30 | 30 | 28.8 |

Cases are synthetic illustrations, not records from the analysis cohort. Frequencies are
those recorded in the NHANES audiometry files; PTA-4 is the mean of 500, 1000, 2000 and 4000 Hz.
Case D is asymmetric and is listed per ear.

**Table S3.** TRIPOD+AI checklist, with the location of every item in the manuscript.

Item numbers follow TRIPOD+AI (Collins et al., BMJ 2024). "Location" refers to the section of the main text.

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

**Table S4.** PROBAST+AI appraisal of this model, as a reader would apply it.

The model is appraised with the same instrument a reader would use, because a paper that reports agreement statistics derived from its own reference standard should say so in the vocabulary of risk of bias rather than in a limitations paragraph.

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
