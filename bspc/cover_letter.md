# Cover letter

**To:** The Editors-in-Chief
*Biomedical Signal Processing and Control*

**Manuscript title:** A Mamdani fuzzy inference framework for graded pure-tone audiometric classification: development, validation, and open-source implementation

**Article type:** Full paper

Dear Editors,

I am submitting for consideration a full paper describing an open-source Mamdani fuzzy inference system for grading pure-tone audiograms. The work replaces the fixed severity boundaries that audiometry currently relies on with a graded index built on a formal Ruspini partition, and validates it on 19,623 adult ears drawn from three NHANES cycles with a participant-level train and test split.

I am submitting to *Biomedical Signal Processing and Control* because the contribution is a decision-processing method rather than a clinical case series. Pure-tone audiometry samples hearing threshold at seven frequencies, and clinical practice reduces that vector to a scalar average before applying hard cut-points. The paper treats the grading step as a mapping: a deterministic, bounded, piecewise-continuous function from the seven-dimensional threshold vector to a six-dimensional severity vector that sums to one. It then analyses that mapping on its own terms. The partition-of-unity property is proven by construction, not asserted numerically. The graded region is defined in decibels relative to the test–retest variability of the measurement, and its width is swept as a design parameter. Interpretability, robustness to measurement noise, and the path from physiological data to a clinical decision are what the journal asks for, and they are what this manuscript is about.

Three features make the method auditable rather than merely reported. The six trapezoidal membership functions are built by a published algorithm in which adjacent cores never move and the shoulders are proven to sum to one across the whole universe. Every threshold, table value and figure in the manuscript is produced by committed code, and the repository holds the verification scripts alongside the pipeline. The analysis also reports where the method does not win. The reference grade is a deterministic thresholding of the pure-tone average, which a proportional-odds model recovers exactly, and a seven-frequency gradient-boosting model outperforms the index on every accuracy and calibration metric. Both results are in the manuscript, and the index's value is located accordingly: in interpretability, in a graded output no crisp classifier provides, and in defined behaviour at the boundaries where graders disagree.

The evaluation is deliberately adversarial towards the method. Agreement is stratified by distance from the severity boundary, where the index should help and where a summary statistic hides the effect. The transition width is swept rather than reported at a single setting. A second classification schema is run end to end to establish that the results depend on the method rather than on the choice of reference standard. Borderline and clear-case agreement rates are reported with confidence intervals, so the reader can see the range in which the index is and is not informative.

The system, the analysis pipeline and the verification scripts are available as an open-source implementation at https://github.com/ameye/fuzzy-audiogram, and a web calculator with a documented REST API for EHR integration is included for clinical evaluation.

This manuscript is original, has not been published previously, and is not under consideration elsewhere. A preprint is available on SSRN (DOI 10.2139/ssrn.7532157) in accordance with the journal's preprint policy. The author declares no competing interests and received no specific funding for this work. A declaration of generative AI use is included in the manuscript, and the research data statement follows the journal's Option C guidance.

Thank you for considering this submission.

Yours sincerely,

**Sanyaolu Ameye** – MBBS, FWACS, FMCORL, Pg Cert AI/ML, MDS
Consultant Otorhinolaryngology Head and Neck Surgeon
ORCID: 0000-0002-5217-7997
E-mail: sanyaameye@hotmail.com
