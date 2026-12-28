"""Thesis figure f13 (compact version): the cost weight lambda moves ReTriage along a quality-time curve.

Same axes, markers and colours as f15_compact (MRR@10 across, time per question up). ReTriage is one
pink point per cost weight lambda (0, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5, 1), joined by a line; only the
two ends carry a lambda label. The fixed strategies and the Agreement rule are shown for reference.
Input: figures/data/f13_tradeoff.csv (make_tradeoff_figure.py; reranker time from the scoring runs).
Writes thesis/figures/f13_compact.pdf/.png.

Run from the repo root: python3 src/make_f13_compact.py
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_thesis_figures as F  # noqa: E402
from make_f15_compact import ROWS  # noqa: E402

plt = F.plt
SHOW = ["No reranking", "Always-MiniLM", "Always-BGE", "Agreement rule"]
STYLE = {r[0]: r[3:6] for r in ROWS}
OURS = STYLE["ReTriage"][0]


def main():
    F.style()
    rows = list(csv.DictReader(open("figures/data/f13_tradeoff.csv")))
    fig, axes = plt.subplots(1, 2, figsize=(F.TEXTW, 3.0), sharey=True, gridspec_kw={"wspace": 0.08})
    handles = {}
    for ax, ds in zip(axes, ("PopQA", "TriviaQA")):
        curve = sorted([(float(r["lambda"]), float(r["MRR@10"]), float(r["rerank_ms"]))
                        for r in rows if r["dataset"] == ds and r["method"] == "ReTriage"])
        ax.plot([c[1] for c in curve], [c[2] for c in curve], color=OURS, lw=1.3, zorder=2)
        h = ax.scatter([c[1] for c in curve], [c[2] for c in curve], s=26, color=OURS, zorder=3)
        handles["ReTriage"] = h
        for lam, x, y in (curve[0], curve[-1]):
            ax.annotate("\u03bb = %g" % lam, (x, y), xytext=(-6, 6) if lam == 0 else (8, -10),
                        textcoords="offset points", ha="right" if lam == 0 else "left", va="center", fontsize=7, color=OURS)
        for r in rows:
            if r["dataset"] == ds and r["method"] in SHOW:
                c, mk, face = STYLE[r["method"]]
                h = ax.scatter(float(r["MRR@10"]), float(r["rerank_ms"]), s=46, marker=mk, facecolor=face,
                               edgecolor=c, linewidth=1.2, zorder=4)
                handles[r["method"]] = h
        ax.set_title(ds, loc="left", fontweight="bold")
        ax.set_xlim(0.595, 0.685)
        ax.set_ylim(-26, 215)
        ax.set_xlabel("MRR@10 (0 to 1), higher is better")
    axes[0].set_ylabel("reranker time per question (ms),\nlower is better")
    names = SHOW + ["ReTriage"]
    labels = names[:-1] + ["ReTriage, one point per cost weight \u03bb"]
    fig.legend([handles[k] for k in names], labels, ncol=3, loc="lower center", bbox_to_anchor=(0.5, 0.95),
               fontsize=6.6, frameon=False, markerscale=0.8, handletextpad=0.3, columnspacing=1.6,
               labelspacing=0.35)
    for ext in ("pdf", "png"):
        fig.savefig("thesis/figures/f13_compact.%s" % ext, dpi=300)


if __name__ == "__main__":
    main()
