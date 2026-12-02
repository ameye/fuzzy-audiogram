#!/usr/bin/env python3
"""Prepare the BSPC artwork: separate figure files plus the graphical abstract.

Elsevier wants figures supplied as separate files, not embedded in the manuscript,
preferably TIFF or EPS. The source PNGs are already rendered at 600 dpi for the
combination line-and-halftone class, so the conversion only changes the container:
TIFF (LZW) is written alongside the PNG so either can be uploaded.

Run:  python3 bspc/make_figures_bspc.py
Writes: bspc/submission/figures/Figure_1.tif ... and Graphical_Abstract.tif
"""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SRC = ROOT / "manuscript" / "figures"
OUT = HERE / "submission" / "figures"

FIGURES = {
    "fig1_membership_partition.png": "Figure_1",
    "fig2_agreement.png": "Figure_2",
    "fig3_decision_curve.png": "Figure_3",
    "fig4_cases.png": "Figure_4",
}
GRAPHICAL = ROOT / "manuscript" / "graphical_abstract.png"


def to_tiff(im, path):
    im.convert("RGB").save(path, format="TIFF", compression="tiff_lzw", dpi=(600, 600))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, stem in FIGURES.items():
        src = SRC / name
        im = Image.open(src)
        png = OUT / f"{stem}.png"
        tif = OUT / f"{stem}.tif"
        im.save(png, dpi=(600, 600))
        to_tiff(im, tif)
        print(f"  {stem}: {im.width}x{im.height} px, 600 dpi, "
              f"png {png.stat().st_size/1024:.0f} KB, tif {tif.stat().st_size/1024:.0f} KB")

    im = Image.open(GRAPHICAL)
    if im.width < 1328:
        raise SystemExit("graphical abstract is narrower than the 1328 px minimum")
    im.save(OUT / "Graphical_Abstract.png", dpi=(600, 600))
    to_tiff(im, OUT / "Graphical_Abstract.tif")
    print(f"  Graphical_Abstract: {im.width}x{im.height} px "
          f"(>= {1328} px wide, horizontal)")


if __name__ == "__main__":
    main()
