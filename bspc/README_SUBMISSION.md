# BSPC submission package

Manuscript retargeted from *Computer Methods and Programs in Biomedicine* to
*Biomedical Signal Processing and Control* (Elsevier, EAMBES). Everything here is
generated; nothing is hand-edited. Rebuild with:

```
python3 bspc/build_bspc.py            # manuscript, highlights, cover letter
python3 bspc/make_supplementary_bspc.py
python3 bspc/make_figures_bspc.py

python3 bspc/build_reading_copy.py    # Reading_Copy.docx: figures, tables, supplement inline
TECTONIC=/path/to/tectonic python3 bspc/build_reading_pdf.py   # Reading_Copy.pdf via XeTeXpython3 bspc/verify_bspc.py           # 40 compliance checks; exits 1 on failure
python3 bspc/make_package.py          # BSPC_Submission_Package.zip, verified entry by entry
```

## What is in `bspc/submission/`

| File | BSPC item type | Notes |
|---|---|---|
| `Manuscript_BSPC.docx` | Manuscript | Single column, A4, numbered sections, 4 editable tables, no embedded figures |
| `Highlights.docx` | Highlights | 5 bullets, longest 79 characters |
| `Cover_Letter.docx` | Cover letter | Addressed to the Editors-in-Chief |
| `tables/Table_1..4.docx` | Table | One editable file per table, caption above, note below |
| `figures/Figure_1..4.tif` (+ `.png`) | Figure | 600 dpi, TIFF preferred by Elsevier |
| `figures/Graphical_Abstract.tif` (+ `.png`) | Graphical abstract | 3600 x 1440 px, horizontal |
| `Supplementary_Material.docx` | Supplementary material | Table S1, Table S2, Figure S1 |
| `Table_S1.csv`, `Table_S2.csv`, `Figure_S1.png` | Supplementary | Machine-readable copies |
| `references_bspc.bib` | — | Bibliography source, archived for reproducibility |
| `Reading_Copy.docx` | — | Not a submission item: one file with every figure, table and
supplement embedded at its first mention, for reading and circulation |
| `Reading_Copy.pdf` | — | The same, typeset in LaTeX: numbered equations, floats that keep
captions with their figures, tables scaled to the text block |

## How each journal requirement is met

| Guide for authors | Where |
|---|---|
| Editable .doc/.docx, single-column layout | `Manuscript_BSPC.docx` |
| Title page: title, author, affiliation, ORCID, corresponding author e-mail | first page of the manuscript |
| Abstract ≤ 250 words | 241 words |
| 1–7 keywords, no "and"/"of" inside a keyword | 7 keywords |
| Highlights, 3–5 bullets ≤ 85 characters, separate file, "highlights" in the name | `Highlights.docx` |
| Graphical abstract ≥ 1328 px wide, horizontal | `Graphical_Abstract.tif` |
| Numbered sections 1, 1.1, 1.1.1; cross-references by number | 1–6 with 33 subsections, no "the text" references |
| Math as editable text | 53 native Word equations (OMML), no images |
| Tables as editable text, numbered, captioned, cited | `tables/Table_1..4.docx`; captions repeated in the manuscript |
| Figures as separate files, captions in the manuscript | `figures/`, "Figure captions" section |
| Article structure incl. theory/calculation | Section 2 "Theory and calculation" |
| Acknowledgements directly before the reference list | Back matter order |
| CRediT author statement | `# CRediT authorship contribution statement` |
| Declaration of competing interest, funding statement | Back matter |
| Declaration of generative AI use | Back matter |
| Research data, Option C | Data availability statement with the three NHANES dataset references |
| References numbered in square brackets, in citation order | [1]–[22], Vancouver, DOIs where they exist |
| Full paper ~5,000 words | ~4,400 words main text |

## What changed from the CMPB version

Formatting and framing only. No reported number, table, figure or claim was altered.

1. **Title page** — full affiliation and corresponding-author details added (BSPC
   requires an affiliation; the CMPB package carried the role only).
2. **Abstract** cut from 277 to 241 words (BSPC hard limit 250).
3. **Keywords** retuned to the journal's scope (signal processing, interpretability,
   decision support) and held at 7, the maximum allowed.
4. **Section 2 "Theory and calculation" is new** — the fuzzy mathematics existed only
   in an appendix of an earlier draft. BSPC explicitly asks for a theory/calculation
   section, and it is the natural home for the framing that carries the paper here:
   the grading step as a deterministic, bounded, piecewise-continuous map from the
   seven-dimensional threshold vector to a severity vector that sums to one.
5. **Section 2.5 is new** — states the mapping's properties (bounded, continuous,
   partition of unity) and defines the graded region in decibels relative to the
   ±5 dB test–retest variability. No new numbers; it frames results already reported.
6. **Introduction reframed** for the BSPC readership: audiometry as frequency-sampled
   data and the classifier as an interpretable decision layer. Objectives unchanged.
7. **Two dangling references fixed.** The CMPB manuscript cited "Algorithm 1" (never
   defined anywhere) and "Table S5" (never built; the supplement held only S1 and S2
   labels). Algorithm 1 now exists in Section 2.2, and Table S2 is generated from
   `fuzzy_audiogram.cases`.
8. **Data availability** rewritten to Option C: three NHANES dataset references with
   URLs and access dates added to the bibliography.
9. **Back matter reordered** so Acknowledgements sit immediately before References.
10. **Tables moved out of the manuscript** into one editable file each, caption above and
    note below, with the captions left in the manuscript so the text still reads with them
    in place.
11. **Artwork** exported as 600 dpi TIFF with Elsevier's naming.
12. **Prose humanised** against the manuscript humaniser's structural rules: no lexical
    blacklist hits before or after, but em dashes removed (1 to 0), signpost openers
    removed, participial tails cut from 15 to 2 real instances, contrastive "rather than"
    constructions cut from 15 to 5, and the longest sentence cut from 61 to 54 words.
    No number, citation, equation or cross-reference changed; the abstract is 243 words.
13. **Peer-review audit applied.** Results 4.1 had cited WHO 1997 for a six-category
    distribution; that scheme is Clark's, and the citation is corrected. The WHO grade
    table is described accurately (five grades, 26–40/41–60/61–80/>=81 dB HL, not "five
    at 20 dB steps"). Section 5.6 no longer narrates the asymmetry module as a change
    from an earlier version. Ten reference entries stored concatenated initials, which
    the style printed as one initial ("Suen J"); given names now follow the CrossRef
    record and print as "Suen JJ".
14. **Colons cut.** Twenty-three colons stood in the body prose, seven of them handing a
    sentence to a display equation, which is conventional and kept. The other sixteen either
    staged a reveal or fronted a list and are now full stops, commas or relative clauses.
    Two figure captions lost theirs as well. What remains is the title's subtitle colon,
    the ORCID and E-mail labels, and the colons inside the equations.
15. **Measurement resolution stated.** Thresholds in all three NHANES cycles are multiples
    of 5 dB, so a four-frequency pure-tone average can only take 1.25 dB steps. The text
    said "one decibel can change a diagnosis", which that quantisation rules out; it now
    says "a single step of the pure-tone average", and the abstract gives 1.25 dB. A 10 dB
    graded region therefore spans eight attainable values, stated in Section 2.5, and the
    limitation is recorded. The ±5 dB test–retest claim now cites Stuart et al. [3], which
    was in the bibliography but never cited. No reported metric changes: the model never
    assumed 1 dB inputs, and every statistic was computed on the recorded values.

## Before uploading — decisions only the author can make

- **Affiliation address.** The title page gives department, hospital, city and country.
  Elsevier asks for the full postal address; add the street and postcode if the
  submission system requires them.
- **Declarations tool.** Elsevier requires the competing-interests declaration to be
  completed at https://declarations.elsevier.com/. Upload the generated Word file at
  the attach-files step.
- **Data deposit.** NHANES is third-party public data, so the statement points at the
  CDC releases rather than re-depositing. The code is on GitHub; a Zenodo DOI on the
  repository release would satisfy Option C more strongly and gives the code a citable
  identifier.
- **Length.** Main text is ~4,400 words against a "normally about 5,000" for full
  papers. Below the norm is acceptable; if you want to close the gap, the honest route
  is a robustness subsection (threshold perturbation) rather than padding.
- **Preprint disclosure.** The cover letter discloses the SSRN preprint
  (10.2139/ssrn.7532157), which is permitted. Say so if you would rather not mention it.
