# Scientific African submission package

Built from the AIIM version of the FAI manuscript (`manuscript/aiim/manuscript_aiim.qmd`).
The scientific text is unchanged; the shape is Scientific African's.

Rebuild: `python3 scripts/build_sciaf.py && PYTHONPATH= /opt/hermes-agent/.venv/bin/python scripts/finalize_sciaf.py`

## Compliance, measured

| Requirement (Scientific African, research paper) | Limit | This manuscript |
|---|---|---|
| Abstract, structured, headings Background / Methods / Results / Conclusions | 250 words | **244** |
| Keywords | 1–7 | **6** |
| Body, Introduction to Conclusion, excluding references | 7,500 words | **5,804** |
| Tables and figures combined in the main text | 6 | **6** (3 tables, 3 figures) |
| References | 40 | **23** |

Verified by `scripts/finalize_sciaf.py`, which re-opens the built `.docx` and counts from it rather
than from the source. Counts from the PDF were not used: a submission PDF interleaves a page-number
footer with the numerals in the prose.

## What moved to supplementary material

Ten display items were in the AIIM version. The journal allows six combined, so four moved out and
the rest were renumbered by their new reading order.

| Was | Now | Content |
|---|---|---|
| Table 1 | Table 1 | Classification performance on the held-out test set |
| Table 2 | Table 2 | Probabilistic benchmark against machine-learning comparators |
| Table 5a and 5b | Table 3a and 3b | Decision analysis, net benefit and net reclassification |
| Table 3 | Table S5 | Transition-width ablation |
| Table 4 | Table S6 | Validation under the WHO 2021 schema |
| Table 6 | Table S7 | Reclassification table for self-reported difficulty |
| Figure 1 | Figure 1 | Ruspini membership functions |
| Figure 3 | Figure 2 | Decision curves against the reference grade |
| Figure 5 | Figure 3 | Decision curves against self-reported difficulty |
| Figure 2 | Figure S1 | Bland-Altman panel and agreement against distance from a boundary |
| Figure 4 | Figure S2 | Clinical case panels |

The rule applied: keep the items that carry the paper's two claims, that agreement with a
deterministic grade is uninformative and that decision utility is preserved against an independent
criterion. The ablation, the alternative schema, the reclassification detail and the two
illustrative panels support rather than carry the argument.

**If he disagrees, a swap is one line in `scripts/build_sciaf.py`** (the `RENUM` map) plus a rebuild,
because every callout and every caption is generated from that map.

## Files

- `Manuscript_SCIAF.docx` — the submission file, Bookman Old Style 12 pt justified, numbered sections.
- `Manuscript_SCIAF.qmd` — the source, so a later edit is a rebuild and not a hand-edit.
- `Manuscript_SCIAF.pdf` — reading copy for the author only; not for upload.
- `Highlights.docx` / `Highlights.md` — five bullets, longest 80 characters (cap is 85).
- `Supplementary_Material.docx` — captions for Tables S5 to S7 and Figures S1 and S2.
- `tables/Table_1.docx`, `Table_2.docx`, `Table_3.docx` — main text tables, captions in place.
- `tables/Table_S5.docx`, `Table_S6.docx`, `Table_S7.docx` — supplementary tables.
- `figures/Figure_1.png` … `Figure_S2.png` — five figures, renamed to their new numbers.
- `Cover_Letter.md` — draft, states the negative finding plainly and the relevance to African audiology.
- `references_sciaf.bib`, `elsevier-vancouver.csl` — bibliography and style used for the build.

## Open decisions, not made here

1. **Africa relevance is the real risk.** The journal requires clear relevance to Africa, the
   African community, or the advancement of research by African scientists. The data are NHANES,
   which is American. The cover letter argues relevance from authorship, from the framework's fit
   to low-resource services and from its auditability. That is the honest argument available, and
   it is weaker than a validation in an African cohort. The OAUTHC clean 410-ear run already exists
   in this repository and would turn the argument into evidence; adding it is a Methods and Results
   subsection, not a rewrite.
2. **Cost.** Scientific African is gold open access only, at **USD 950**, with no subscription route
   to fall back on. Nigeria is a Research4Life Group B country, which typically attracts a 50%
   discount rather than a waiver; eligibility follows the **corresponding author's affiliation**, and
   a discount has to be requested at submission, not at acceptance. That is USD 950 list, possibly
   about USD 475, and it is not zero.
3. **Indexing.** The journal carries an Impact Factor of 3.7 and a CiteScore of 6.7, but it is
   indexed in **ESCI**, not SCIE, so it has no JCR quartile in the strict sense. CiteScore quartiles
   and SCImago categories will show it ranked, and that ranking is not the same claim as a Q1/Q2 JCR
   placement.
4. **Institution name.** The title page reads "King Fahad Multispecialists Hospital, Tabuk" in this
   manuscript and "King Fahad Specialist Hospital" everywhere in the CV and application material.
   One of the two is wrong; the submission needs the official name.
5. **Two bibliography entries are unused** (`ellis2021`, `goodman1965`). Harmless, since only cited
   entries are printed, but they should be removed or cited.
