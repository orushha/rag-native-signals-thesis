"""Thesis figure f15 (compact version): quality against time of every strategy in the main setting.

One panel per dataset. Each strategy is one marker: MRR@10 (test splits, mean of 5 seeds,
results/e13_compare_<data>.txt) against the time it adds per question (reranker time from the
scoring runs plus the decision step's own time on one NVIDIA A30, E20). The legend at the top
names every marker, so the panels carry no name labels. A star marks the highest MRR@10, and a
dashed line joins the strategies that no other strategy beats on both quality and time.
Writes figures/f15_compact.pdf/.png and figures/data/f15_compact.csv.

Run from the repo root: python3 src/make_f15_compact.py
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_thesis_figures as F  # noqa: E402
from make_overview_figure import read_all  # noqa: E402

plt = F.plt
OURS, RULE, OTHER, FIXED = "#b4459b", "#2a78d6", "#d97b29", "#8f8e88"

# label, row in e13 (PopQA), row in e13 (TriviaQA), colour, marker, face, decision ms on the A30
ROWS = [
    ("No reranking", "keep order (KO_T10)", "keep order (KO_T10)", FIXED, "o", "white", 0.0),
    ("Always-MiniLM", "always MiniLM", "always MiniLM", FIXED, "s", FIXED, 0.0),
    ("Always-BGE", "always BGE (Jacob et al. setting)", "always BGE (Jacob et al. setting)", FIXED, "D", FIXED, 0.0),
    ("Self-RAG gate", "Self-RAG critic gate", "Self-RAG critic gate", OTHER, "v", "white", 35.6),
    ("CRAG gate", "CRAG evaluator gate", "CRAG evaluator gate", OTHER, "^", "white", 1112.0),
    ("Adaptive Re-Ranking router", "Genc et al. router (trained on TriviaQA)", "Genc et al. router", OTHER, "p", "white", 6.0),
    ("Agreement rule", "agreement rule", "agreement rule", RULE, "^", RULE, 0.0),
    ("ReTriage", "ReTriage (offline)", "ReTriage (offline)", OURS, "o", OURS, 0.31),
]
YMAX = 250.0


def frontier(pts):
    """points (x = quality, y = time) that no other point beats on both, sorted by time."""
    keep = []
    for i, (x, y) in enumerate(pts):
        dominated = any((x2 >= x and y2 <= y) and (x2 > x or y2 < y) for j, (x2, y2) in enumerate(pts) if j != i)
        if not dominated:
            keep.append((x, y))
    return sorted(keep, key=lambda p: p[1])


def main():
    F.style()
    data = {"PopQA": read_all("results/e13_compare_popqa.txt"),
            "TriviaQA": read_all("results/e13_compare_trivia.txt")}
    fig, axes = plt.subplots(1, 2, figsize=(F.TEXTW, 3.1), sharey=True, gridspec_kw={"wspace": 0.08})
    out = [["dataset", "strategy", "MRR@10", "time_ms"]]
    handles = {}
    for ax, ds in zip(axes, ("PopQA", "TriviaQA")):
        pts = []
        for label, n_pop, n_tri, c, mk, face, dms in ROWS:
            mrr, rms = data[ds][n_pop if ds == "PopQA" else n_tri]
            t = rms + dms
            pts.append((label, mrr, t, c, mk, face))
            out.append([ds, label, "%.3f" % mrr, "%.0f" % t])
        fr = frontier([(round(p[1], 3), p[2]) for p in pts])
        ax.plot([p[0] for p in fr], [p[1] for p in fr], ls=(0, (4, 3)), color="#b9b8b1", lw=1.0, zorder=1)
        best = max(round(p[1], 3) for p in pts)
        for label, mrr, t, c, mk, face in pts:
            y = min(t, YMAX)
            big = label == "ReTriage"
            h = ax.scatter(mrr, y, s=95 if big else 60, marker=mk, facecolor=face, edgecolor=c,
                           linewidth=1.3, zorder=4 if big else 3)
            handles.setdefault(label, h)
            if t > YMAX:
                ax.annotate("%s ms" % format(int(round(t)), ","), (mrr, y), xytext=(8, 0),
                            textcoords="offset points", ha="left", va="center", fontsize=7, color=F.INK2)
            if round(mrr, 3) == best:
                ax.annotate("\u2605", (mrr, y), xytext=(8 if not big else 9, 0), textcoords="offset points",
                            ha="left", va="center", fontsize=11, color="#e0a400")
        ax.set_title(ds, loc="left", fontweight="bold")
        ax.set_xlim(0.595, 0.69)
        ax.set_ylim(-14, YMAX + 30)
        ax.set_xlabel("MRR@10 (0 to 1), higher is better")
    axes[0].set_ylabel("time added per question (ms),\nlower is better")
    star = plt.Line2D([], [], marker="*", color="#e0a400", ls="none", ms=10)
    blank = plt.Line2D([], [], ls="none")
    cols = [["No reranking", "Always-MiniLM", "Always-BGE", "BLANK"],
            ["Self-RAG gate", "CRAG gate", "Adaptive Re-Ranking router", "BLANK"],
            ["Agreement rule", "ReTriage", None, "FRONT"]]
    hs, ls = [], []
    for col in cols:
        for k in col:
            if k == "BLANK":
                hs.append(blank); ls.append("")
            elif k == "FRONT":
                hs.append(plt.Line2D([], [], ls=(0, (4, 3)), color="#b9b8b1", lw=1.0)); ls.append("best trade-offs")
            else:
                hs.append(handles[k] if k else star); ls.append(k if k else "highest MRR@10")
    fig.legend(hs, ls, ncol=3, loc="lower center", bbox_to_anchor=(0.5, 0.96), fontsize=6.6, frameon=False, markerscale=0.8,
               handletextpad=0.3, columnspacing=1.6, labelspacing=0.35)
    os.makedirs("thesis/figures/data", exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig("thesis/figures/f15_compact.%s" % ext, dpi=220)
    with open("thesis/figures/data/f15_compact.csv", "w", newline="") as f:
        csv.writer(f).writerows(out)
    for r in out:
        print(r)


if __name__ == "__main__":
    main()
