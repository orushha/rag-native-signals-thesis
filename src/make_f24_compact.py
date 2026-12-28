"""Thesis figure f24 (compact version): the comparison with Adaptive Re-Ranking on BEIR.

Per dataset, nDCG@10 of each strategy minus Always-MiniLM (BM25 top 50, test queries; 95% paired
bootstrap interval as a thin line). Learned steps are trained once on the pooled train splits of
SciFact, NFCorpus, FiQA and 10,000 MS MARCO queries. Same markers and colours as f15_compact, with
Always-m3 in the grey of the fixed strategies. Input: figures/data/f24_ar_transfer.csv (make_ar_figures.py f24).
Writes thesis/figures/f24_compact.pdf/.png.

Run from the repo root: python3 src/make_f24_compact.py
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_thesis_figures as F  # noqa: E402
from make_f15_compact import ROWS  # noqa: E402

plt = F.plt
STYLE = {r[0]: r[3:6] for r in ROWS}
METHODS = [("Always-m3", "Always-m3", ("#8f8e88", "D", "#8f8e88")),
           ("Adaptive Re-Ranking", "Adaptive Re-Ranking router", STYLE["Adaptive Re-Ranking router"]),
           ("Agreement rule", "Agreement rule", STYLE["Agreement rule"]),
           ("ReTriage", "ReTriage", STYLE["ReTriage"])]
DECIDERS = ("Adaptive Re-Ranking", "Agreement rule", "ReTriage")
DATA = [("scifact", "SciFact"), ("nfcorpus", "NFCorpus"), ("fiqa", "FiQA"), ("msmarco", "MS MARCO"),
        ("arguana", "ArguAna"), ("quora", "Quora"), ("dbpedia-entity", "DBPedia"), ("fever", "FEVER")]
YPOS = [0, 1, 2, 3, 5, 6, 7, 8]
SPREAD = 0.54


def main():
    F.style()
    rows = {(r["dataset"], r["method"]): r for r in csv.DictReader(open("figures/data/f24_ar_transfer.csv"))}
    fig, ax = plt.subplots(figsize=(F.TEXTW, 4.2))
    fig.subplots_adjust(top=0.88)
    handles = {}
    for (key, name), y0 in zip(DATA, YPOS):
        for i, (m, label, (c, mk, face)) in enumerate(METHODS):
            r = rows[(key, m)]
            d, lo, hi = float(r["diff_vs_minilm"]), float(r["lo"]), float(r["hi"])
            y = y0 + SPREAD * (i / (len(METHODS) - 1) - 0.5)
            ax.plot([lo, hi], [y, y], color=c, lw=0.9, alpha=0.7, zorder=2)
            big = m == "ReTriage"
            h = ax.scatter(d, y, s=52 if big else 36, marker=mk, facecolor=face, edgecolor=c, linewidth=1.2,
                           zorder=3)
            handles[label] = h
    ax.axvline(0, color=F.INK2, lw=0.9, zorder=1)
    ax.axhline(4, color="#d6d5d0", lw=0.8)
    ax.set_yticks(YPOS)
    ax.set_yticklabels([d[1] for d in DATA])
    ax.set_ylim(8.6, -0.95)
    for y, t in ((-0.88, "trained on these datasets"), (4.25, "zero-shot, not trained on")):
        ax.text(0.01, y, t, transform=ax.get_yaxis_transform(), ha="left", va="top", fontsize=7,
                color=F.INK2, style="italic")
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("nDCG@10 difference from Always-MiniLM (0 = as good as Always-MiniLM)")
    star = plt.Line2D([], [], marker="*", color="#e0a400", ls="none", ms=10)
    line = plt.Line2D([], [], color=F.INK2, lw=0.9)
    names = [m[1] for m in METHODS]
    fig.legend([handles[k] for k in names] + [line],
               names + ["95% interval"], ncol=5, loc="lower center",
               bbox_to_anchor=(0.5, 0.93), fontsize=6.6, frameon=False, markerscale=0.8, handletextpad=0.3,
               columnspacing=1.6, labelspacing=0.35)
    for ext in ("pdf", "png"):
        fig.savefig("thesis/figures/f24_compact.%s" % ext, dpi=300, bbox_inches="tight")


if __name__ == "__main__":
    main()
