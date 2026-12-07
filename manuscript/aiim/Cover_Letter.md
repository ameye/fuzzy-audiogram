# Cover letter — Artificial Intelligence in Medicine

6 December 2026

The Editors
*Artificial Intelligence in Medicine*

Dear Editors,

Please consider the enclosed manuscript, **"A Mamdani fuzzy inference framework for
graded pure-tone audiometric classification: development, validation, and
open-source implementation"**, for publication in *Artificial Intelligence in
Medicine* as a full paper.

**What the paper does.** Pure-tone audiometry measures hearing at seven
frequencies. Practice then averages those seven numbers into a pure-tone average and
grades the average against fixed cut-points, so two ears whose averages differ by
less than the test–retest error of the measurement land in different diagnostic
categories. We build a 42-rule Mamdani inference system whose membership functions
form a Ruspini partition, so that memberships sum to one at every threshold, and
which returns a graded severity profile rather than a single label. The full rule
base is published and inspectable; nothing about a patient's grade is hidden inside
a learned weight.

**What is new in this version.** Earlier versions of this work reported agreement
statistics only, which cannot show that a graded output helps anyone decide
anything. This version adds a decision analysis against two criteria: the reference
grade, and a patient-reported criterion that neither index defines (self-reported
hearing difficulty in 1,962 held-out participants). Against the reference grade the
index cannot win, because that grade is a threshold of the average it smooths — an
arithmetic fact we now state rather than obscure. Against self-reported difficulty
the two are equivalent: AUROC 0.729 versus 0.744, categorical net reclassification
−0.011 (95% CI −0.060 to 0.039), and net benefit within 0.005 of the crisp rule
across the range of threshold probabilities a clinic would use. The claim we make is
therefore the claim the data support: the graded representation costs nothing in
decision utility, and its value is interpretability, not accuracy.

**Reporting.** The study is reported in accordance with TRIPOD+AI, with every item's
location tabulated (Supplementary Table S3), and the model is appraised with
PROBAST+AI (Supplementary Table S4), which rates the overall risk of bias **high**
for the agreement statistics and **low** for the decision analysis against
self-report. We regard publishing our own adverse appraisal as part of the
contribution.

**Why this journal.** *Artificial Intelligence in Medicine* asks for work with both
technical and clinical depth on real clinical domains. A fuzzy rule base whose output
is auditable by the clinician who acts on it, evaluated against a patient-reported
outcome as well as against a reference standard, is that combination. The alternative
homes are either audiology journals, which read this as a modelling exercise, or
pure fuzzy-mathematics journals, which read it as an application.

**Declarations.**

- The manuscript is original, has not been published elsewhere, and is not under
  consideration by another journal, apart from a preprint on SSRN (DOI
  10.2139/ssrn.7532157), which Elsevier's preprint policy permits and which we
  disclose here.
- The author has no competing interests to declare.
- The work received no specific funding.
- The analysis uses publicly released NHANES examination files; no new human
  subjects data were collected, and the NCHS Research Ethics Review Board approved
  the original survey protocols.
- Every number, table and figure is reproducible from committed code at
  https://github.com/ameye/fuzzy-audiogram, including the decision analysis added in
  this version.
- The author used a large language model assistant for drafting, language editing
  and code documentation; no AI tool generated data, selected the cohort, or computed
  a reported statistic, and the author verified all content.

Yours sincerely,

**Sanyaolu A. Ameye**, MBBS, FWACS, FMCORL, PgCert AI/ML, MDS
Consultant Otorhinolaryngologist, Head and Neck Surgeon
Department of Otorhinolaryngology, King Fahad Multispecialists Hospital, Tabuk, Saudi Arabia
sanyaameye@hotmail.com · ORCID 0000-0002-5217-7997
