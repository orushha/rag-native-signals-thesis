"""Thesis figure f22 (method): the pipeline and where ReTriage decides.

A question goes to the retriever (Contriever-MS MARCO, 20 candidates). Three small gates (one MLP
each, 653 parameters in total) decide per question: gate 1 stops or runs MiniLM; gate 2 keeps
MiniLM's order, falls back to the retriever's order, or runs BGE; gate 3 keeps BGE's order or falls
back to an earlier order. The chosen order goes to the generator. Source: docs/decision_model.md.
Writes figures/f22_pipeline.pdf/.png. No data needed.

Run from the repo root: python3 src/make_pipeline_figure.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_thesis_figures as F  # noqa: E402

plt = F.plt
from matplotlib.patches import FancyBboxPatch, Polygon  # noqa: E402

OURS = "#b4459b"
MINI, BGE, FIX = "#8f8e88", "#5f5e5a", "#f1f0ec"


def box(ax, x, y, w, h, text, fc, ec, size=9):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.05",
                                fc=fc, ec=ec, lw=1.1, zorder=2))
    ax.text(x, y, text, ha="center", va="center", fontsize=size, color=F.INK, zorder=3, linespacing=1.15)


R = 0.26  # gate half-width, inches


def gate(ax, x, y, n):
    ax.add_patch(Polygon([(x, y + R), (x + R, y), (x, y - R), (x - R, y)], closed=True, fc="white",
                         ec=OURS, lw=1.6, zorder=2))
    ax.text(x, y, "gate\n%d" % n, ha="center", va="center", fontsize=7.6, color=OURS, fontweight="bold",
            zorder=3, linespacing=0.95)


def arrow(ax, x0, y0, x1, y1, color=None, ls="-"):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), zorder=1,
                arrowprops=dict(arrowstyle="-|>", color=color or F.INK2, lw=1.0, ls=ls,
                                shrinkA=0, shrinkB=0, mutation_scale=9))


def main():
    F.style()
    W, H = F.TEXTW, 1.32
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.set_aspect("equal")
    ax.axis("off")
    y, bh = 1.02, 0.52
    # main path, left to right: (centre x, width, text, fill, edge)
    boxes = [(0.34, 0.66, "question", "white", F.AXIS),
             (1.16, 0.74, "retriever\n(top $k$)", FIX, F.AXIS),
             (2.68, 0.62, "MiniLM\n(cheap)", "#ecebe7", MINI),
             (4.26, 0.86, "BGE\n(expensive)", "#dcdbd6", BGE),
             (5.90, 0.78, "generator\n(LLM)", "white", F.AXIS)]
    for x, w, t, fc, ec in boxes:
        box(ax, x, y, w, bh, t, fc, ec)
    edge = {t.split("\n")[0]: (x - w / 2, x + w / 2) for x, w, t, _, _ in boxes}
    gx = [1.91, 3.37, 5.07]
    for n, x in enumerate(gx, 1):
        gate(ax, x, y, n)
    # forward arrows: question -> retriever -> gate 1 -run-> MiniLM -> gate 2 -run-> BGE -> gate 3
    for x0, x1, lab in [(edge["question"][1], edge["retriever"][0], ""),
                        (edge["retriever"][1], gx[0] - R, ""), (gx[0] + R, edge["MiniLM"][0], "run"),
                        (edge["MiniLM"][1], gx[1] - R, ""), (gx[1] + R, edge["BGE"][0], "run"),
                        (edge["BGE"][1], gx[2] - R, "")]:
        arrow(ax, x0, y, x1, y)
        if lab:
            ax.text((x0 + x1) / 2, y + 0.04, lab, ha="center", va="bottom", fontsize=6.8, color=OURS)
    # every gate can stop: the order chosen so far goes down to one line into the generator
    by, gen = 0.2, 6.12
    exits = ["stops and keeps\nthe retriever order",
             "keeps MiniLM's order,\nor goes back",
             "keeps BGE's order,\nor an earlier one"]
    for x, lab in zip(gx, exits):
        ax.plot([x, x], [y - R, by], color=OURS, lw=1.1, ls=(0, (3, 2)), zorder=1)
        ax.text(x + 0.06, (y - R + by) / 2, lab, ha="left", va="center", fontsize=7.2, color=F.INK2,
                linespacing=1.15)
    ax.plot([gx[0], gen], [by, by], color=OURS, lw=1.1, ls=(0, (3, 2)), zorder=1)
    arrow(ax, gen, by, gen, y - bh / 2, color=OURS)
    ax.text(gen - 0.06, by - 0.04, "chosen order", ha="right", va="top", fontsize=6.8, color=OURS)
    F.save(fig, "f22_pipeline")


if __name__ == "__main__":
    main()
