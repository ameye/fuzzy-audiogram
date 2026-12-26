Sanyaolu A. Ameye
Department of Otorhinolaryngology, Obafemi Awolowo University Teaching Hospitals Complex, Ile-Ife, Nigeria
sanyaameye@hotmail.com | ORCID 0000-0002-5217-7997

Dear Editor,

I am submitting the research paper "A Mamdani fuzzy inference framework for graded pure-tone audiometric classification: development, validation, and open-source implementation" for consideration by Scientific African, in the Life and Health Sciences section.

Pure-tone audiometry reports seven thresholds, and clinical practice collapses them into one average graded against fixed cut-points. Ears that differ by less than the test-retest error of the procedure therefore fall into different categories. The paper develops a Ruspini-partition fuzzy inference system that returns a graded severity profile instead of a single label, validates it on held-out survey data, and tests whether the representation changes a clinical decision.

The finding that matters is a negative one, and the paper states it plainly. Agreement metrics cannot evidence a graded representation, because the reference grade is a deterministic thresholding of the average hearing threshold the model is compared against, so any monotone learner recovers it exactly. The contribution is therefore argued from decision analysis against an independent criterion, self-reported hearing difficulty, and reported with net benefit and net reclassification rather than agreement alone.

The framework was then applied without re-estimation to archived clinical audiograms from the Department of Otorhinolaryngology at Obafemi Awolowo University Teaching Hospitals Complex in Ile-Ife, Nigeria: 410 ears from 205 patients. Against the protocol's six-category rule, weighted kappa was 0.949 (0.938 to 0.958) and 99.5% of ears fell within one grade, so the representation transfers from an American survey population to a Nigerian clinical one; against the grade recorded in the clinical file it was 0.911 (0.889 to 0.928) with 97.8% within one grade. The validation also exposed a directional bias: in the clinical population the index grades upward, roughly nine to one against the rule, which the paper reports and explains rather than smoothing away.

The framework needs no training data, no learned parameters and no computational infrastructure beyond a short script, so it can be deployed where fitting a machine-learning model is not feasible, and its rule base can be read and audited by the clinician who uses it. African audiology services carry a large share of the global burden of disabling hearing loss with few audiologists, and an interpretable, dependency-free classifier is a design choice that suits that setting. The corresponding author is on the staff of a Nigerian teaching hospital and the framework is released open source.

The manuscript is not under consideration elsewhere, is not published in any form, and the authors have no competing interests to declare. The analysis code, the verification scripts and the synthetic case definitions reproduce every number, table and figure, and are available at https://github.com/ameye/fuzzy-audiogram. The abstract is under 250 words, the main text is under 7,000 words from introduction to conclusion, the paper carries three tables and three figures, and it cites 23 references, all within the journal's limits for a research paper.

Yours sincerely,

Sanyaolu A. Ameye, MBBS, FWACS, FMCORL, MDS (Deakin)
on behalf of the authors
