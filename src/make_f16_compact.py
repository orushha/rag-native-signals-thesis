"""Thesis figure f16 (compact version, RQ3): answer accuracy of every strategy, by passages read.

Qwen2.5-7B-Instruct answers from the top 1, 3 or 5 passages of each strategy's order (20 candidates,
test splits, mean of 5 seeds; results/e18_rq3_*.txt, == ALL block). One panel per dataset, one row
per number of passages, one marker per strategy with the same markers as f15_compact. Within a row
the markers are spread slightly in height so they do not hide each other. A star marks the highest
accuracy in each row. The two panels have their own x-axis ranges.
Writes figures/f16_compact.pdf/.png and figures/data/f16_compact.csv.
(src/make_f16_panels.py draws the same numbers as six small panels.)

Run from the repo root: python3 src/make_f16_compact.py
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_thesis_figures as F  # noqa: E402
from make_answers_figure import FILES, read_acc  # noqa: E402
from make_f15_compact import ROWS  # noqa: E402
from make_f16_panels import E18  # noqa: E402

plt = F.plt
SPREAD = 0.68


def main():
    F.style()
    fig, axes = plt.subplots(1, 2, figsize=(F.TEXTW, 3.9), sharey=True, gridspec_kw={"wspace": 0.08})
    out = [["dataset", "passages", "strategy", "accuracy_pct"]]
    handles = {}
    n = len(ROWS)
    for ax, ds in zip(axes, ("PopQA", "TriviaQA")):
        for r, k in enumerate((1, 3, 5)):
            acc = read_acc(FILES[(ds, k)])
            vals = []
            for i, (label, _, _, c, mk, face, _) in enumerate(ROWS):
                a = 100.0 * acc[E18[label][0 if ds == "PopQA" else 1]]
                y = r + SPREAD * (i / (n - 1) - 0.5)
                vals.append((label, a, y, c, mk, face))
                out.append([ds, k, label, "%.1f" % a])
            best = max(round(v[1], 1) for v in vals)
            ax.axhspan(r - 0.5, r + 0.5, color="#f7f7f5" if r % 2 == 0 else "white", zorder=0, lw=0)
            for label, a, y, c, mk, face in vals:
                big = label == "ReTriage"
                h = ax.scatter(a, y, s=70 if big else 42, marker=mk, facecolor=face, edgecolor=c,
                               linewidth=1.2, zorder=4 if big else 3)
                handles.setdefault(label, h)
                if round(a, 1) == best:
                    ax.annotate("\u2605", (a, y), xytext=(7, 0), textcoords="offset points", ha="left",
                                va="center", fontsize=9.5, color="#e0a400", zorder=5)
        ax.set_title(ds, loc="left", fontweight="bold")
        ax.set_xlabel("answer accuracy (%), higher is better")
        ax.grid(axis="y", visible=False)
    axes[0].set_yticks([0, 1, 2])
    axes[0].set_yticklabels(["1 passage", "3 passages", "5 passages"])
    axes[0].set_ylim(2.5, -0.5)
    axes[0].set_ylabel("passages read by the generator")
    star = plt.Line2D([], [], marker="*", color="#e0a400", ls="none", ms=10)
    cols = [["No reranking", "Always-MiniLM", "Always-BGE"],
            ["Self-RAG gate", "CRAG gate", "Adaptive Re-Ranking router"],
            ["Agreement rule", "ReTriage", None]]
    hs, ls = [], []
    for col in cols:
        for k in col:
            hs.append(handles[k] if k else star)
            ls.append(k if k else "highest accuracy in the row")
    fig.legend(hs, ls, ncol=3, loc="lower center", bbox_to_anchor=(0.5, 0.96), fontsize=6.6, frameon=False,
               markerscale=0.8, handletextpad=0.3, columnspacing=1.6, labelspacing=0.35)
    for ext in ("pdf", "png"):
        fig.savefig("thesis/figures/f16_compact.%s" % ext, dpi=220)
    with open("thesis/figures/data/f16_compact.csv", "w", newline="") as f:
        csv.writer(f).writerows(out)


if __name__ == "__main__":
    main()
