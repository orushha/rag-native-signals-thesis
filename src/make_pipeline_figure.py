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
MINI, BGE, FIX = "#eb6834", "#1baf7a", "#f1f0ec"


def box(ax, x, y, w, h, text, fc, ec, size=7.5):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.05",
                                fc=fc, ec=ec, lw=1.0, zorder=2))
    ax.text(x, y, text, ha="center", va="center", fontsize=size, color=F.INK, zorder=3, linespacing=1.15)


R = 0.23  # gate half-width, inches


def gate(ax, x, y, n):
    ax.add_patch(Polygon([(x, y + R), (x + R, y), (x, y - R), (x - R, y)], closed=True, fc="white",
                         ec=OURS, lw=1.5, zorder=2))
    ax.text(x, y, "gate\n%d" % n, ha="center", va="center", fontsize=6.3, color=OURS, fontweight="bold",
            zorder=3, linespacing=0.95)


def arrow(ax, x0, y0, x1, y1, color=None, ls="-"):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), zorder=1,
                arrowprops=dict(arrowstyle="-|>", color=color or F.INK2, lw=0.9, ls=ls,
                                shrinkA=0, shrinkB=0, mutation_scale=8))


def main():
    F.style()
    W, H = F.TEXTW, 2.25
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.set_aspect("equal")
    ax.axis("off")
    y, bh = 1.5, 0.5
    # main path, left to right: (centre x, width, text, fill, edge)
    boxes = [(0.33, 0.58, "question", "white", F.AXIS),
             (1.14, 0.86, "retriever\n20 candidates", FIX, F.AXIS),
             (2.55, 0.62, "MiniLM\n(cheap)", "#fde3d6", MINI),
             (3.96, 0.78, "BGE\n(expensive)", "#d3f0e3", BGE),
             (5.66, 1.1, "generator reads\nthe top passages", "white", F.AXIS)]
    for x, w, t, fc, ec in boxes:
        box(ax, x, y, w, bh, t, fc, ec)
    gx = [1.82, 3.16, 4.62]
    for n, x in enumerate(gx, 1):
        gate(ax, x, y, n)
    # forward arrows: question -> retriever -> gate 1 -run-> MiniLM -> gate 2 -run-> BGE -> gate 3
    for x0, x1, lab in [(0.62, 0.71, ""), (1.57, gx[0] - R, ""), (gx[0] + R, 2.24, "run"),
                        (2.86, gx[1] - R, ""), (gx[1] + R, 3.57, "run"), (4.35, gx[2] - R, "")]:
        arrow(ax, x0, y, x1, y)
        if lab:
            ax.text(x0 + 0.015, y + 0.03, lab, ha="left", va="bottom", fontsize=5.6, color=OURS)
    # every gate can stop: the order chosen so far goes down to one line into the generator
    by = 0.78
    exits = ["stop: keep the\nretriever order",
             "stop: MiniLM order,\nor back to retriever",
             "BGE order, or back to\nMiniLM or retriever"]
    for x, lab in zip(gx, exits):
        ax.plot([x, x], [y - R, by], color=OURS, lw=1.0, ls=(0, (3, 2)), zorder=1)
        ax.text(x + 0.06, (y - R + by) / 2, lab, ha="left", va="center", fontsize=6, color=F.INK2,
                linespacing=1.1)
    ax.plot([gx[0], 5.66], [by, by], color=OURS, lw=1.0, ls=(0, (3, 2)), zorder=1)
    arrow(ax, 5.66, by, 5.66, y - bh / 2, color=OURS)
    ax.text(5.72, (by + y - bh / 2) / 2, "chosen\norder", ha="left", va="center", fontsize=5.6, color=OURS)
    ax.text(W / 2, 2.02, "ReTriage = the three gates: one small network each, 653 parameters in total, "
            "about 0.3 ms per question on a CPU", ha="center", va="center", fontsize=7.3, color=OURS,
            fontweight="bold")
    ax.text(W / 2, 0.42, "Each gate sees only signals from the steps already run: score gaps, agreement "
            "between orders,\nand whether passage titles match the question. A reranker is paid for only "
            "when a gate says run.", ha="center", va="center", fontsize=6.6, color=F.INK2, linespacing=1.3)
    F.save(fig, "f22_pipeline")


if __name__ == "__main__":
    main()
