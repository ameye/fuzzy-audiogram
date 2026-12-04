#!/usr/bin/env python3
"""Typeset the reading copy as PDF through pandoc + XeTeX (tectonic).

The DOCX reading copy is correct but LibreOffice's OMML import squeezes
operator spacing and glues the equation numbers to the formula. This route
keeps the same content, straight from build_reading_copy.build_source, and
typesets it in LaTeX, where a numbered display equation is a first-class
object and a figure cannot be separated from its caption.

Bookman Old Style is not on this host, so the body font is TeX Gyre Bonum, a
URW Bookman derivative in the same style as the manuscript face.

Run:  python3 bspc/build_reading_pdf.py
Writes: bspc/submission/Reading_Copy.pdf
"""
import os
import re
from pathlib import Path

import pypandoc

from build_reading_copy import BIB, CSL, HERE, SUB, build_source

OUT = SUB / "Reading_Copy.pdf"
TECTONIC = os.environ.get("TECTONIC", "tectonic")
HEADER = HERE / "reading_header.tex"

SPECIAL = {
    "\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "#": r"\#",
    "_": r"\_", "$": r"\$", "{": r"\{", "}": r"\}",
}


def tex_escape(text):
    return "".join(SPECIAL.get(c, c) for c in text)


NUMERIC = re.compile(r"^[-\u2212]?[\d.,%\u2013\u2014]+$")


def _cells(row):
    return [c.strip() for c in row.strip().strip("|").split("|")]


def latex_tables(md):
    """Emit every table as an explicit tabular that shrinks only if too wide.

    pandoc sizes LaTeX columns from the dash row of the pipe table, and with
    eight columns of long headers the proportions cannot satisfy every column:
    'Category' came out narrower than the word, so the text collided with the
    next column. An explicit tabular with a natural column spec inside an
    adjustbox is deterministic, and it only scales down when the table is
    genuinely wider than the text block.
    """
    blocks = md.split("\n\n")
    out = []
    i = 0
    while i < len(blocks):
        cap = blocks[i]
        nxt = blocks[i + 1] if i + 1 < len(blocks) else ""
        if cap.lstrip().startswith("**Table") and nxt.lstrip().startswith("|"):
            m = re.match(r"\*\*(Table [0-9S]+)\.\*\*\s*(.*?)\s*$", cap, re.S)
            label, text = (m.group(1), m.group(2)) if m else ("", cap)
            text = tex_escape(" ".join(text.split()))

            rows = [_cells(r) for r in nxt.strip().splitlines()]
            rows = [r for r in rows if not all(re.fullmatch(r":?-{2,}:?", c) for c in r)]
            header, body = rows[0], rows[1:]
            ncol = len(header)

            align = []
            for k in range(ncol):
                vals = [r[k] for r in body if k < len(r) and r[k]]
                align.append("r" if vals and all(NUMERIC.match(v) for v in vals) else "l")
            spec = "".join(align)

            def row(cells):
                cells = [tex_escape(c) for c in cells]
                cells += [""] * (ncol - len(cells))
                return " & ".join(cells) + r" \\"

            lines = [r"\begin{tabular}{" + spec + "}", r"\hline",
                     row(header), r"\hline"]
            lines += [row(r) for r in body]
            lines += [r"\hline", r"\end{tabular}"]

            # eight columns of long headers cannot fit a portrait text width
            # without shrinking below legibility, so those go on a landscape page
            landscape = ncol >= 8
            env = "sidewaystable" if landscape else "table"
            width = r"\textheight" if landscape else r"\textwidth"
            plac = "[p]" if landscape else "[H]"  # sidewaystable is not from float
            out.append(
                f"\n\n```{{=latex}}\n\\begin{{{env}}}{plac}\n\\centering\n\\footnotesize\n"
                f"\\caption*{{{label}. {text}}}\n"
                f"\\begin{{adjustbox}}{{max width={width}}}\n"
                + "\n".join(lines) + "\n"
                "\\end{adjustbox}\n"
                f"\\end{{{env}}}\n```\n\n")
            i += 2
            continue
        out.append(cap)
        i += 1
    return "\n\n".join(out)


def latex_equations(md):
    """Turn '$$ ... \\qquad (4)$$' into a numbered equation environment.

    pandoc renders display maths as \\[...\\], where \\tag is not allowed, so
    the number has to arrive as a real equation environment. Raw LaTeX blocks
    pass the body through untouched.
    """
    def repl(m):
        body = m.group(1).strip()
        num = re.search(r"\\qquad\s*\((\d+)\)\s*$", body)
        if not num:
            return m.group(0)
        body = body[: num.start()].rstrip()
        return ("\n\n```{=latex}\n\\begin{equation}\n" + body
                + "\n\\end{equation}\n```\n\n")

    return re.sub(r"\$\$(.+?)\$\$", repl, md, flags=re.S)


def normalize_tables(md):
    """Give each pipe table column widths proportional to its content.

    pandoc sizes LaTeX columns from the dash row, and the sources use a uniform
    '|---|' for every table, so narrow columns like 'ECE' got as much room as
    'Model' and the words collided. Rewriting the dash row by content length
    makes the width follow the text.
    """
    lines = md.split("\n")
    out = []
    i = 0
    while i < len(lines):
        line = lines[i]
        is_sep = re.match(r"^\|(\s*:?-{2,}:?\s*\|)+\s*$", line) is not None
        if is_sep and out and out[-1].lstrip().startswith("|"):
            header = out[-1]
            cols = [c.strip() for c in header.strip().strip("|").split("|")]
            block = []
            j = i + 1
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                block.append(lines[j])
                j += 1
            widths = [len(c) + 2 for c in cols]
            for row in block:
                cells = [c.strip() for c in row.strip().strip("|").split("|")]
                for k, c in enumerate(cells[: len(widths)]):
                    # Score a column by its longest word plus two characters of
                    # slack: cells wrap between words, so total length would
                    # overstate the need, but with no slack the headers of
                    # adjacent narrow columns touch.
                    longest = max((len(w) for w in c.split()), default=len(c))
                    widths[k] = max(widths[k], longest + 2, 4)
            sep = "|" + "|".join("-" * w for w in widths) + "|"
            out.append(sep)
            out.extend(block)
            i = j
            continue
        out.append(line)
        i += 1
    return "\n".join(out)


def latex_figures(md):
    """Bind each figure to its caption as a real float.

    As consecutive paragraphs LaTeX is free to break the page between the
    image and its caption, which it did. A figure environment keeps them
    together and lets the caption number itself, so the stray 'Figure N.'
    prefix in the text is dropped.
    """
    main = re.compile(
        r"!\[Figure (\d)\]\(([^)]+)\)\{[^}]*\}\n\n\*\*Figure \1\.\*\*\s*(.+?)"
        r"(?=\n\n)", re.S)

    def repl(m):
        n, path, cap = m.group(1), m.group(2), m.group(3).strip()
        return ("\n\n```{=latex}\n\\begin{figure}[H]\n\\centering\n"
                f"\\includegraphics[width=16cm]{{{path}}}\n"
                f"\\caption{{{tex_escape(cap)}}}\n"
                "\\end{figure}\n```\n\n")

    md = main.sub(repl, md)

    supp = re.compile(
        r"!\[Figure S1\]\(([^)]+)\)\{[^}]*\}\n\n\*\*Figure S1\.\*\*\s*(.+?)"
        r"(?=\n\n|\Z)", re.S)

    def repl_s(m):
        path, cap = m.group(1), m.group(2).strip()
        return ("\n\n```{=latex}\n\\begin{figure}[H]\n\\centering\n"
                f"\\includegraphics[width=16cm]{{{path}}}\n"
                f"\\caption*{{Figure S1. {tex_escape(cap)}}}\n"
                "\\end{figure}\n```\n\n")

    return supp.sub(repl_s, md)


def main():
    md = latex_figures(latex_equations(latex_tables(build_source())))
    left = len(re.findall(r"!\[", md))
    if left:
        raise SystemExit(f"figure conversion missed {left} image(s)")

    src = HERE / "_reading_pdf.md"
    src.write_text(md, encoding="utf-8")

    os.chdir(SUB)
    pypandoc.convert_file(
        str(src), "pdf",
        format="markdown+pipe_tables+raw_attribute-implicit_figures",
        outputfile=str(OUT),
        extra_args=[
            f"--pdf-engine={TECTONIC}",
            f"--include-in-header={HEADER}",
            "--citeproc", f"--bibliography={BIB}", f"--csl={CSL}",
            "--resource-path=.:figures",
            "--number-sections",
            "--columns=78",
            "-V", "documentclass=article",
            "-V", "fontsize=12pt",
            "-V", "geometry:a4paper,margin=2.5cm",
            "-V", "mainfont=TeX Gyre Bonum",
            "-V", "linestretch=1.15",
            "-V", "colorlinks=true",
            "-V", "urlcolor=black",
            "-V", "linkcolor=black",
            "-V", "toccolor=black",
        ],
    )
    src.unlink()
    print(f"  Reading_Copy.pdf  {OUT.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
