"""Audit the manuscript prose against the humanizer's structural rules.

Counts the lexical blacklist, dash usage, participial tails, signpost openers and
the sentence-length distribution. Prose only: front matter, tables, math, captions
and the reference keys are stripped first, because an en dash in a numeric range or
a citation bracket is not a style defect.
"""
import re
import statistics
import sys
from pathlib import Path

PATH = Path(sys.argv[1] if len(sys.argv) > 1 else
            "/workspace/fuzzy-audiogram/bspc/manuscript_bspc.qmd")

BANNED = """delve underscore showcase foster garner bolster leverage utilize unravel
illuminate pave bridge navigate spearhead pivotal crucial vital groundbreaking
transformative intricate comprehensive robust seamless meticulous remarkable
tapestry realm beacon cornerstone interplay paradigm silver bullet""".split()
SIGNPOSTS = ["Furthermore", "Moreover", "Notably", "Importantly", "It is worth noting",
             "Taken together", "Overall", "In conclusion", "Additionally"]


def prose_blocks(src):
    """Yield (section, paragraph) for body prose only."""
    src = src.split("---", 2)[2] if src.startswith("---") else src
    # drop tables, figure captions block and the reference div
    src = re.sub(r"^\|.*$", "", src, flags=re.M)
    src = re.sub(r"\{#refs\}", "", src)
    section = ""
    for block in src.split("\n\n"):
        b = block.strip()
        if not b:
            continue
        if b.startswith("#"):
            section = b.lstrip("#").strip()
            continue
        if b.startswith("!["):
            continue
        yield section, b


def sentences(text):
    # keep maths and citations intact; split on sentence enders
    t = re.sub(r"\$[^$]*\$", "MATH", text)
    t = re.sub(r"\[[^\]]*\]", "CITE", t)
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z(])", t)
    return [p for p in parts if p.strip()]


def main():
    src = PATH.read_text(encoding="utf-8")
    blocks = list(prose_blocks(src))
    body = " ".join(b for s, b in blocks)

    low = body.lower()
    hits = {w: len(re.findall(rf"\b{w}\b", low)) for w in BANNED}
    hits = {k: v for k, v in hits.items() if v}
    print("LEXICAL BLACKLIST:", sum(hits.values()), hits or "none")

    signs = {w: len(re.findall(rf"(?:^|[.!?]\s){w}\b", body)) for w in SIGNPOSTS}
    print("SIGNPOST OPENERS:", sum(signs.values()), {k: v for k, v in signs.items() if v} or "none")

    em = body.count("\u2014")
    en = body.count("\u2013")
    print(f"DASHES: em {em}, en {en}  (en dash is legitimate in numeric ranges)")

    # colons before a display equation are conventional; the rest are cadence tells
    # A colon that hands the sentence to a display equation, or that labels a
    # run-in heading or a CRediT block, is structure. Anything else is cadence.
    colons = urls = 0
    for b in (b for s_, b in blocks):
        b = b.strip()
        if b.startswith(("$", ":::")):   # display maths and div fences
            continue
        b = re.sub(r"\$[^$]*\$", "", b)   # inline maths: "mu_A : X -> [0,1]" is notation
        colons += b.count(":")
        urls += b.count("://")
        if b.endswith(":"):
            colons -= 1
        elif re.match(r"^\*\*[^*]{1,40}:\*\*", b):
            colons -= 1
    print(f"COLONS: {colons - urls} in running prose")

    tails = re.findall(r",\s+(?:thereby\s+)?(\w+ing)\b", body)
    print("PARTICIPIAL TAILS:", len(tails), tails[:12])

    for pat, name in [
        (r"\bnot only\b.{0,80}\bbut also\b", "not only ... but also"),
        (r"\bnot merely\b|\brather than\b", "contrastive negation"),
        (r"\bfrom\s+\w+\s+to\s+\w+\b", "'from X to Y' range"),
        (r"\bit is\b|\bthere is\b|\bthere are\b", "expletive opener"),
    ]:
        n = len(re.findall(pat, body, re.I))
        if n:
            print(f"CLICHE [{name}]: {n}")

    lens, per_section = [], {}
    for section, b in blocks:
        ss = sentences(b)
        for s in ss:
            lens.append(len(s.split()))
        per_section.setdefault(section, []).extend(len(s.split()) for s in ss)

    print(f"\nSENTENCES: {len(lens)}  mean {statistics.mean(lens):.1f}  "
          f"SD {statistics.pstdev(lens):.1f}  min {min(lens)}  max {max(lens)}")
    hist = {"<=12": 0, "13-21": 0, "22-30": 0, ">30": 0}
    for n in lens:
        hist["<=12" if n <= 12 else "13-21" if n <= 21 else "22-30" if n <= 30 else ">30"] += 1
    print("LENGTH BANDS:", hist)
    print(f"PARAGRAPHS: {len(blocks)}  mean sentences/para "
          f"{statistics.mean(len(sentences(b)) for s, b in blocks):.1f}")


if __name__ == "__main__":
    main()
