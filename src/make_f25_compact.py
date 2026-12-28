"""Thesis figure f25 (compact version): router and ReTriage trained with 10,000 and 50,000 MS MARCO queries.

Same layout, markers and colours as f24_compact. Per dataset, nDCG@10 minus Always-MiniLM. For the
router and ReTriage an arrow runs from the 10k model (hollow marker) to the 50k model (filled marker).
The Agreement rule needs no training and has one marker. Input: figures/data/f25_ar_trainsize.csv
(make_ar_figures.py f25). Writes thesis/figures/f25_compact.pdf/.png.

Run from the repo root: python3 src/make_f25_compact.py
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_thesis_figures as F  # noqa: E402
from make_f15_compact import ROWS  # noqa: E402
from make_f24_compact import DATA, YPOS  # noqa: E402

plt = F.plt
STYLE = {r[0]: r[3:6] for r in ROWS}
METHODS = [("Adaptive Re-Ranking", STYLE["Adaptive Re-Ranking router"]),
           ("Agreement rule", STYLE["Agreement rule"]),
           ("ReTriage", STYLE["ReTriage"])]
OFFSET = {"Adaptive Re-Ranking": -0.22, "Agreement rule": 0.0, "ReTriage": 0.22}


def main():
    F.style()
    rows = {(r["dataset"], r["method"], r["pool"]): float(r["diff_vs_minilm"])
            for r in csv.DictReader(open("figures/data/f25_ar_trainsize.csv"))}
    fig, ax = plt.subplots(figsize=(F.TEXTW, 4.2))
    fig.subplots_adjust(top=0.88)
    for (key, _), y0 in zip(DATA, YPOS):
        for m, (c, mk, _) in METHODS:
            y = y0 + OFFSET[m]
            if m == "Agreement rule":
                ax.scatter(rows[(key, m, "none")], y, s=40, marker=mk, color=c, zorder=3)
                continue
            a, b = rows[(key, m, "10k")], rows[(key, m, "50k")]
            ax.annotate("", (b, y), (a, y), arrowprops=dict(arrowstyle="-|>", color=c, lw=0.9,
                                                            shrinkA=4, shrinkB=4), zorder=2)
            ax.scatter(a, y, s=40, marker=mk, facecolor="white", edgecolor=c, linewidth=1.2, zorder=3)
            ax.scatter(b, y, s=40, marker=mk, facecolor=c, edgecolor=c, linewidth=1.2, zorder=3)
    ax.axvline(0, color=F.INK2, lw=0.9, zorder=1)
    ax.axhline(4, color="#d6d5d0", lw=0.8)
    ax.set_yticks(YPOS)
    ax.set_yticklabels([d[1] for d in DATA])
    ax.set_ylim(8.6, -0.95)
    for y, t in ((-0.88, "in the training pool"), (4.25, "zero-shot, not trained on")):
        ax.text(0.01, y, t, transform=ax.get_yaxis_transform(), ha="left", va="top", fontsize=7,
                color=F.INK2, style="italic")
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("nDCG@10 difference from Always-MiniLM (0 = as good as Always-MiniLM)")
    c_r, mk_r, _ = STYLE["Adaptive Re-Ranking router"]
    c_t, mk_t, _ = STYLE["ReTriage"]
    c_a, mk_a, _ = STYLE["Agreement rule"]
    hs = [plt.Line2D([], [], marker=mk_r, color=c_r, ls="none", ms=6),
          plt.Line2D([], [], marker=mk_t, color=c_t, ls="none", ms=6),
          plt.Line2D([], [], marker=mk_a, color=c_a, ls="none", ms=6),
          plt.Line2D([], [], marker="o", mfc="white", mec=F.INK2, ls="none", ms=6),
          plt.Line2D([], [], marker="o", color=F.INK2, ls="none", ms=6)]
    fig.legend(hs, ["Adaptive Re-Ranking router", "ReTriage", "Agreement rule (no training)",
                    "trained with 10,000 queries", "trained with 50,000 queries"],
               ncol=3, loc="lower center", bbox_to_anchor=(0.5, 0.92), fontsize=6.6, frameon=False,
               handletextpad=0.3, columnspacing=1.2)
    for ext in ("pdf", "png"):
        fig.savefig("thesis/figures/f25_compact.%s" % ext, dpi=300, bbox_inches="tight")


if __name__ == "__main__":
    main()
