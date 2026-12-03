#!/usr/bin/env python3
"""Verify the BSPC submission package against the journal's stated requirements.

Every check corresponds to a line in the Biomedical Signal Processing and Control
guide for authors. Run after any edit:

    python3 bspc/verify_bspc.py

Exit status is 1 if anything fails, so it can gate a re-submission.
"""
import re
import sys
import zipfile
from pathlib import Path

import docx
from PIL import Image

HERE = Path(__file__).resolve().parent
SUB = HERE / "submission"
MS = SUB / "Manuscript_BSPC.docx"

fails, warns, passes = [], [], []


def ok(cond, msg, detail=""):
    (passes if cond else fails).append(f"{msg}{(' — ' + detail) if detail else ''}")
    return cond


def warn(cond, msg, detail=""):
    if not cond:
        warns.append(f"{msg}{(' — ' + detail) if detail else ''}")
    return cond


if not MS.exists():
    sys.exit("Manuscript_BSPC.docx not built: run bspc/build_bspc.py first")

d = docx.Document(str(MS))
paras = d.paragraphs
TABLEDIR = SUB / "tables"
tbl_files = sorted(TABLEDIR.glob("Table_*.docx"))
texts = [p.text.strip() for p in paras]

# ---------------------------------------------------------------- abstract
ai = texts.index("Abstract") if "Abstract" in texts else None
ok(ai is not None, "Abstract present")
abstract = []
if ai is not None:
    for p in paras[ai + 1:]:
        if p.text.strip().startswith("Keywords:"):
            break
        if p.text.strip():
            abstract.append(p.text.strip())
aw = len(" ".join(abstract).split())
ok(aw <= 250, "Abstract <= 250 words", f"{aw} words")

# ---------------------------------------------------------------- keywords
kw_line = next((t for t in texts if t.startswith("Keywords:")), "")
kws = [k.strip() for k in kw_line.replace("Keywords:", "").split(";") if k.strip()]
ok(1 <= len(kws) <= 7, "Keywords 1-7", f"{len(kws)}: {', '.join(kws)}")
bad_kw = [k for k in kws if re.search(r"\b(and|of)\b", k, re.I)]
ok(not bad_kw, "Keywords contain no 'and'/'of'", "; ".join(bad_kw))

# ---------------------------------------------------------------- highlights
HL = SUB / "Highlights.docx"
ok(HL.exists(), "Highlights supplied as a separate file (word in filename)")
if HL.exists():
    h = docx.Document(str(HL))
    bullets = [p.text.strip() for p in h.paragraphs
               if p.text.strip() and (p.style.name.startswith("List") or
                                      p.text.strip()[:1] in ("-", "\u2022", "\u00b7"))]
    ok(3 <= len(bullets) <= 5, "Highlights 3-5 bullet points", f"{len(bullets)}")
    def strip_bullet(t):
        return t.lstrip("-\u2022\u00b7 ").replace("\t", "").strip()

    longest = max((len(strip_bullet(b)) for b in bullets), default=0)
    ok(longest <= 85, "Highlights <= 85 characters each", f"longest {longest}")

# ---------------------------------------------------------------- structure
heads = [(p.style.name, p.text.strip()) for p in paras if p.style.name.startswith("Heading")]
nums = [t for s, t in heads if re.match(r"^\d+\t", t)]
ok(len(nums) >= 5, "Numbered top-level sections", ", ".join(n.split("\t")[0] for n in nums))
subs = [t for s, t in heads if re.match(r"^\d+\.\d+\t", t)]
ok(len(subs) > 0, "Numbered subsections (n.n)", f"{len(subs)} subsections")
unnum = [t for s, t in heads if re.match(r"^(CRediT|Funding|Declaration|Data availability|Acknowledgements|References|Tables|Figure captions)", t)]
ok(len(unnum) >= 6, "Back matter unnumbered", f"{len(unnum)} sections")

# ---------------------------------------------------------------- references
ref_start = texts.index("References") if "References" in texts else None
ok(ref_start is not None, "Reference list present")
refs = []
if ref_start is not None:
    for t in texts[ref_start + 1:]:
        m = re.match(r"^\[(\d+)\]", t)
        if m:
            refs.append(t)
        elif t in ("Tables",):
            break
ok(len(refs) >= 10, "Reference list numbered in square brackets", f"{len(refs)} references")
order = [int(re.match(r"^\[(\d+)\]", r).group(1)) for r in refs]
ok(order == list(range(1, len(refs) + 1)), "References numbered consecutively from 1")

body = " ".join(t for t in texts[:ref_start] if t)
def expand(grp):
    """'11–13' -> {11, 12, 13}; '4,5' -> {4, 5}."""
    out = set()
    for part in grp.replace(" ", "").split(","):
        rng = re.match(r"^(\d+)[–-](\d+)$", part)
        if rng:
            out.update(range(int(rng.group(1)), int(rng.group(2)) + 1))
        elif part.isdigit():
            out.add(int(part))
    return out


cites = set()
for grp in re.findall(r"\[([\d,\s–-]+)\]", body):
    cites |= expand(grp)
uncited = sorted(set(order) - cites)
ok(not uncited, "Every listed reference is cited in the text", f"uncited: {uncited}")
missing = sorted(c for c in cites if c not in order)
ok(not missing, "Every citation resolves to a listed reference", f"missing: {missing}")
ok(not re.search(r"\([A-Z][a-z]+ et al\.,? \d{4}\)", body), "No author-year citations left in the text")
dois = sum(1 for r in refs if "doi.org" in r)
warn(dois >= len(refs) * 0.7, "Most references carry a DOI", f"{dois}/{len(refs)}")

# ---------------------------------------------------------------- cross references
reffed_tables = set(re.findall(r"Table S(\d+)", body))
built_tables = set(re.sub(r"^Table_S", "", f.stem) for f in SUB.glob("Table_S*.csv"))
ok(reffed_tables <= built_tables, "Supplementary tables referenced exist",
   f"referenced {sorted(reffed_tables)}, built {sorted(built_tables)}")
reffed_figs = set(re.findall(r"Figure S(\d+)", body))
ok(reffed_figs <= {"1"}, "Supplementary figures referenced exist",
   f"referenced {sorted(reffed_figs)}")
alg = set(re.findall(r"Algorithm (\d+)", body))
ok(alg <= {"1"}, "Algorithm references resolve", f"referenced {sorted(alg)}")
main_figs = set(re.findall(r"Figure (\d+)[ab]?\b", body))
ok(main_figs <= {"1", "2", "3", "4"}, "Main figure references resolve", f"{sorted(main_figs)}")
main_tabs = set(re.findall(r"Table (\d+)\b", body))

# internal cross references must name a section that exists
have_secs = set(re.match(r"^(\d+(?:\.\d+)?)", t.replace("\t", " ")).group(1)
                for s_, t in heads if re.match(r"^\d+", t))
ref_secs = set(re.findall(r"Section (\d+(?:\.\d+)?)", body))
ok(ref_secs <= have_secs, "Section cross-references resolve",
   f"referenced {sorted(ref_secs)}, missing {sorted(ref_secs - have_secs)}")
ok(main_tabs <= {"1", "2", "3", "4"}, "Main table references resolve", f"{sorted(main_tabs)}")
built_tbl_files = set(t.name.split("_")[1].split(".")[0] for t in tbl_files)
ok(main_tabs <= built_tbl_files, "Every table the text cites exists as a file",
   f"cited {sorted(main_tabs)}, built {sorted(built_tbl_files)}")

# ---------------------------------------------------------------- files
with zipfile.ZipFile(MS) as z:
    media = [n for n in z.namelist() if n.startswith("word/media")]
ok(not media, "Manuscript carries no embedded figures", f"{len(media)} media files")

sec = d.sections[0]
ok(abs(sec.page_width.cm - 21.0) < 0.2 and abs(sec.page_height.cm - 29.7) < 0.2,
   "A4 page size", f"{sec.page_width.cm:.1f} x {sec.page_height.cm:.1f} cm")
ok(len(d.tables) == 0, "Manuscript carries no table bodies", "tables are separate files")
ok(len(tbl_files) == 4, "Four tables supplied as separate editable files",
   ", ".join(t.name for t in tbl_files))
for tf in tbl_files:
    td = docx.Document(str(tf))
    ok(len(td.tables) == 1, f"{tf.name} holds one editable table", f"{len(td.tables)}")
    first = next((x.text.strip() for x in td.paragraphs if x.text.strip()), "")
    ok(first.startswith("Table "), f"{tf.name} caption sits above the table", first[:38])

figdir = SUB / "figures"
for i in range(1, 5):
    for ext in ("tif", "png"):
        f = figdir / f"Figure_{i}.{ext}"
        ok(f.exists(), f"Figure_{i}.{ext} present")
        if f.exists() and ext == "tif":
            dpi = float(Image.open(f).info.get("dpi", (0, 0))[0])
            warn(dpi >= 300, f"Figure_{i} resolution", f"{dpi:.0f} dpi")
ga = figdir / "Graphical_Abstract.tif"
if ok(ga.exists(), "Graphical abstract supplied"):
    im = Image.open(ga)
    ok(im.width >= 1328 and im.width > im.height,
       "Graphical abstract >= 1328 px wide, horizontal", f"{im.width}x{im.height}")

ok((SUB / "Cover_Letter.docx").exists(), "Cover letter supplied")
ok((SUB / "Supplementary_Material.docx").exists(), "Supplementary material supplied")
ok((SUB / "references_bspc.bib").exists(), "BibTeX source archived with the package")

# ---------------------------------------------------------------- text hygiene
bad = [s for s in ("CMPB", "Computer Methods and Programs", "Comput Methods Programs")
       if s in " ".join(texts)]
ok(not bad, "No residue of the CMPB submission", "; ".join(bad))
warn(not re.search(r"\bTBD\b|\bTODO\b|\[insert|XXX", " ".join(texts)),
     "No placeholders left in the manuscript")

# ---------------------------------------------------------------- length
intro = texts.index("1\tIntroduction") if "1\tIntroduction" in texts else 0
conc = next((i for i, t in enumerate(texts) if t.startswith("6\tConclusions")), len(texts))
main_words = len(" ".join(t for t in texts[intro:conc + 6] if t).split())
warn(main_words <= 5000, "Main text within the ~5,000 word full-paper norm", f"{main_words} words")

# ---------------------------------------------------------------- report
print("PASS")
for p in passes:
    print("  [ok]  ", p)
if warns:
    print("\nWARN")
    for w in warns:
        print("  [warn]", w)
if fails:
    print("\nFAIL")
    for f in fails:
        print("  [XX]  ", f)
print(f"\n{len(passes)} passed, {len(warns)} warnings, {len(fails)} failed")
sys.exit(1 if fails else 0)
