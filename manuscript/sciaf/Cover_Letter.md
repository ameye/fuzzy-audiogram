Sanyaolu A. Ameye
Department of Otorhinolaryngology, King Fahad Specialist Hospital, Tabuk, Saudi Arabia
sanyaameye@hotmail.com | ORCID 0000-0002-5217-7997

Dear Editor,

I am submitting the research paper "A Mamdani fuzzy inference framework for graded pure-tone audiometric classification: development, validation, and open-source implementation" for consideration by Scientific African, in the Life and Health Sciences section.

Pure-tone audiometry reports seven thresholds, and clinical practice collapses them into one average graded against fixed cut-points. Ears that differ by less than the test-retest error of the procedure therefore fall into different categories. The paper develops a Ruspini-partition fuzzy inference system that returns a graded severity profile instead of a single label, validates it on held-out survey data, and tests whether the representation changes a clinical decision.

The finding that matters is a negative one, and the paper states it plainly. Agreement metrics cannot evidence a graded representation at all, because the reference grade is a deterministic thresholding of the average hearing threshold that the model is compared against. Any monotone learner recovers it exactly. The contribution is therefore argued from the decision analysis against an independent criterion, self-reported hearing difficulty, and reported with net benefit and net reclassification rather than agreement alone. The model was appraised with PROBAST+AI and reported under TRIPOD+AI.

The work is relevant to African audiology in a specific and unintended way. The framework requires no training data, no learned parameters and no computational infrastructure beyond a short script, so it can be deployed where fitting a machine-learning model is not feasible, and its rule base can be read and audited by the clinician who uses it. African audiology services carry a large share of the global burden of disabling hearing loss with few audiologists, and an interpretable, dependency-free classifier is a design choice that suits that setting. The author is a Nigerian otorhinolaryngologist, and the framework is released open source.

The manuscript is not under consideration elsewhere, is not published in any form, and the author has no competing interests to declare. The analysis code, the verification scripts and the synthetic case definitions reproduce every number, table and figure, and are available at https://github.com/ameye/fuzzy-audiogram. The abstract is 244 words, the main text is under 6,000 words from introduction to conclusion, the paper carries three tables and three figures, and it cites 23 references, all within the journal's limits for a research paper.

Yours sincerely,

Sanyaolu A. Ameye, MBBS, FWACS, FMCORL, MDS (Deakin)
