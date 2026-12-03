---
csl: elsevier-vancouver.csl
lang: en-GB
---

## Table 1

**Table 1.** Classification performance on the held-out test set (n = 3,913 ears).

| Severity category | n | Sensitivity (95% CI) | Specificity (95% CI) | Precision (95% CI) |
|---|---|---|---|---|
| Normal | 3,486 | 0.978 (0.973–0.983) | 1.000 (0.991–1.000) | 1.000 (0.999–1.000) |
| Mild | 310 | 0.977 (0.954–0.989) | 0.974 (0.968–0.979) | 0.763 (0.719–0.802) |
| Moderate | 73 | 0.507 (0.395–0.618) | 0.997 (0.995–0.999) | 0.787 (0.651–0.880) |
| Moderately severe | 26 | 0.885 (0.710–0.960) | 0.995 (0.993–0.997) | 0.561 (0.410–0.701) |
| Severe | 12 | 1.000 (0.757–1.000) | 1.000 (0.999–1.000) | 1.000 (0.757–1.000) |
| Profound | 6 | 1.000 (0.610–1.000) | 1.000 (0.999–1.000) | 1.000 (0.610–1.000) |

Note. Wilson score intervals. Macro-averaged sensitivity 0.891 and macro-averaged F1 0.858 against 96.9% overall agreement, which the normal majority largely determines. Of 122 disagreements, 101 moved upward by one grade and 21 downward.

## Table 2

**Table 2.** Probabilistic benchmark on the held-out test set (n = 3,913 ears).

| Model | Features | Weighted κ | Accuracy | Brier | Log loss | ECE |
|---|---|---|---|---|---|---|
| Ordinal logistic | PTA-4 | 1.0000 | 100.0% | 0.0000 | 0.0000 | 0.0000 |
| Ordinal logistic | 7 frequencies | 0.9995 | 100.0% | 0.0005 | 0.0071 | 0.0003 |
| Multinomial logistic | PTA-4 | 0.9958 | 99.8% | 0.0138 | 0.0297 | 0.0228 |
| Multinomial logistic | 7 frequencies | 0.9953 | 99.7% | 0.0097 | 0.0212 | 0.0142 |
| Gradient boosting | 7 frequencies | 0.9832 | 99.1% | 0.0136 | 0.0302 | 0.0021 |
| Random forest | 7 frequencies | 0.9685 | 98.4% | 0.0294 | 0.0540 | 0.0238 |
| **FAI membership vector** | **PTA-4** | **0.9453** | **96.9%** | **0.0482** | **0.0810** | **0.0266** |
| Uniform reference | — | 0.0000 | 89.1% | 0.8333 | 1.7918 | 0.7242 |

Note. The FAI row scores the six Ruspini memberships evaluated at the primary threshold as a probability distribution. ECE, expected calibration error. The baseline assigns every ear to the majority class, which is why its accuracy is 89.1% while its Brier score of 0.8333 and log loss of 1.7918 are those of a uniform distribution over six classes; a uniform classifier would score 16.7% accuracy. The ordinal logistic's exact reconstruction shows that the reference label is a deterministic thresholding of the pure-tone average, so agreement metrics cannot discriminate between models on this task. Among models that do not saturate, the seven-frequency learners outperform the FAI memberships on every metric, so the index's contribution is interpretability and a graded output rather than accuracy.

## Table 3

**Table 3.** Transition-width sweep. Same construction and same calibration at every setting; only the floor on the core gap differs. A 4 dB floor is equivalent to the raw percentile gaps, which ranged from 5.7 to 13.6 dB.

| Floor (dB) | Weighted κ | Borderline (±5 dB) | MAE (dB) | Difference vs 10 dB | 95% CI |
|---|---|---|---|---|---|
| 4 | 0.9437 | 85.9% | 4.34 | −0.0022 | −0.0058 to +0.0014 |
| 6 | 0.9436 | 85.8% | 4.34 | −0.0023 | −0.0037 to −0.0010 |
| 8 | 0.9399 | 85.0% | 4.33 | −0.0060 | −0.0113 to −0.0005 |
| **10 (deployed)** | **0.9460** | **86.3%** | **4.32** | — | — |
| 12 | 0.9371 | 84.3% | 4.30 | −0.0089 | −0.0135 to −0.0042 |
| 14 | 0.9402 | 84.3% | 4.27 | −0.0058 | −0.0091 to −0.0029 |
| 16 | 0.9371 | 83.9% | 4.17 | −0.0088 | −0.0129 to −0.0052 |

Note. Paired bootstrap, 2,000 resamples over 3,913 test ears. The deployed 10 dB floor is the best performing setting; every other floor except 4 dB differs significantly from it. Mean absolute error falls monotonically with width while categorical agreement turns over, so the two diverge at the wide end, wider shoulders smoothing the graded output while blurring the boundary.

## Table 4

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

Note. For reference, scoring the Clark six-category system against the WHO 2021 boundaries returns kappa 0.864, so the categories must be fitted to the boundaries being claimed. The 2021 arm faces the harder borderline population, with 29.7% of ears within 5 dB of a boundary against 17.8%.
