"""Thesis figure f16 (compact version, RQ3): answer accuracy of every strategy, by passages read.

Qwen2.5-7B-Instruct answers from the top 1, 3 or 5 passages of each strategy's order (20 candidates,
test splits, mean of 5 seeds; results/e18_rq3_*.txt, == ALL block). One row of panels per dataset and
one column per number of passages. Each panel lists the strategies from top to bottom (names on the
left, once per row) with one marker at their answer accuracy, using the markers of f15_compact.
A dotted line marks No reranking, and a star the highest accuracy in the panel.
Writes figures/f16_compact.pdf/.png and figures/data/f16_panels.csv.

Run from the repo root: python3 src/make_f16_compact.py
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_thesis_figures as F  # noqa: E402
from make_answers_figure import FILES, read_acc  # noqa: E402
from make_f15_compact import ROWS  # noqa: E402

plt = F.plt
# the router trained on TriviaQA is the better router on both datasets (Section 6.2)
E18 = {"No reranking": ("keep order (KO_T10)", "keep order (KO_T10)"),
       "Always-MiniLM": ("always MiniLM", "always MiniLM"),
       "Always-BGE": ("always BGE (Jacob et al. setting)", "always BGE (Jacob et al. setting)"),
       "Self-RAG gate": ("Self-RAG critic gate", "Self-RAG critic gate"),
       "CRAG gate": ("CRAG evaluator gate", "CRAG evaluator gate"),
       "Adaptive Re-Ranking router": ("Genc et al. router (trained on TriviaQA)", "Genc et al. router"),
       "Agreement rule": ("agreement rule", "agreement rule"),
       "ReTriage": ("ReTriage (offline)", "ReTriage (offline)")}
# positions from the top, with a small gap between the three groups
YPOS = [0, 1, 2, 3.5, 4.5, 5.5, 7, 8]


def main():
    F.style()
    fig, axes = plt.subplots(2, 3, figsize=(F.TEXTW, 4.9), sharey=True,
                             gridspec_kw={"wspace": 0.12, "hspace": 0.55})
    out = [["dataset", "passages", "strategy", "accuracy_pct"]]
    for row, ds in enumerate(("PopQA", "TriviaQA")):
        for col, k in enumerate((1, 3, 5)):
            ax = axes[row, col]
            acc = read_acc(FILES[(ds, k)])
            vals = []
            for (label, _, _, c, mk, face, _), y in zip(ROWS, YPOS):
                a = 100.0 * acc[E18[label][0 if ds == "PopQA" else 1]]
                vals.append((label, a, y, c, mk, face))
                out.append([ds, k, label, "%.1f" % a])
            lo, hi = min(v[1] for v in vals), max(v[1] for v in vals)
            pad = max(0.6, 0.12 * (hi - lo))
            ax.set_xlim(lo - pad, hi + 2.2 * pad)
            ax.axvline(vals[0][1], color="#8f8e88", lw=0.8, ls=(0, (2, 2)), zorder=1)
            best = max(round(v[1], 1) for v in vals)
            for label, a, y, c, mk, face in vals:
                ax.plot([ax.get_xlim()[0], a], [y, y], color="#ecebe7", lw=0.8, zorder=1)
                big = label == "ReTriage"
                ax.scatter(a, y, s=58 if big else 38, marker=mk, facecolor=face, edgecolor=c,
                           linewidth=1.2, zorder=3)
                if round(a, 1) == best:
                    ax.annotate("\u2605", (a, y), xytext=(7, 0), textcoords="offset points", ha="left",
                                va="center", fontsize=9, color="#e0a400")
            ax.set_title("%s, %d passage%s" % (ds, k, "" if k == 1 else "s"), loc="left", fontsize=8,
                         fontweight="bold")
            ax.grid(axis="y", visible=False)
            ax.tick_params(axis="x", labelsize=7)
            if row == 1:
                ax.set_xlabel("answer accuracy (%)", fontsize=7.5)
        axes[row, 0].set_yticks(YPOS)
        axes[row, 0].set_yticklabels([r[0] for r in ROWS], fontsize=7.5)
        axes[row, 0].set_ylim(8.7, -0.7)
    star = plt.Line2D([], [], marker="*", color="#e0a400", ls="none", ms=9)
    ref = plt.Line2D([], [], ls=(0, (2, 2)), color="#8f8e88", lw=0.8)
    fig.legend([star, ref], ["highest accuracy in the panel", "accuracy of No reranking"], ncol=2,
               loc="lower center", bbox_to_anchor=(0.55, 0.965), fontsize=7, frameon=False,
               handletextpad=0.4, columnspacing=2.0)
    for ext in ("pdf", "png"):
        fig.savefig("thesis/figures/f16_panels.%s" % ext, dpi=220)
    with open("thesis/figures/data/f16_panels.csv", "w", newline="") as f:
        csv.writer(f).writerows(out)


if __name__ == "__main__":
    main()
