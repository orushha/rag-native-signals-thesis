"""Thesis figure f15: quality and time of every strategy, side by side (the main result at a glance).

One row per strategy, two panels per dataset:
  left   ranking quality, MRR@10 (test splits, mean of 5 seeds; results/e13_compare_<data>.txt)
  right  time added per question: reranker time (from the scoring runs) plus the decision step's own
         time measured on one NVIDIA A30 (E20, results/e20_latency_a30.txt; ReTriage on a CPU)
Genc et al. router: the version trained on TriviaQA on both datasets. Bars that do not fit are cut
and labelled with their value. Writes figures/f15_overview.pdf/.png and figures/data/f15_overview.csv.

Run from the repo root: python3 src/make_overview_figure.py
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_thesis_figures as F  # noqa: E402

plt = F.plt
OURS, RULE, PAPER, FIXED = "#b4459b", "#2a78d6", "#52514e", "#a3a29c"

# label, row name in e13_compare (PopQA, TriviaQA), colour, decision-step ms on the A30 (E20)
ROWS = [
    ("Keep retriever order", "keep order (KO_T10)", "keep order (KO_T10)", FIXED, 0.0),
    ("Always MiniLM", "always MiniLM", "always MiniLM", FIXED, 0.0),
    ("Always BGE", "always BGE (Jacob et al. setting)", "always BGE (Jacob et al. setting)", FIXED, 0.0),
    ("Self-RAG critic as gate", "Self-RAG critic gate", "Self-RAG critic gate", PAPER, 35.6),
    ("CRAG evaluator as gate", "CRAG evaluator gate", "CRAG evaluator gate", PAPER, 1112.0),
    ("Genc et al. router", "Genc et al. router (trained on TriviaQA)", "Genc et al. router", PAPER, 6.0),
    ("Agreement rule", "agreement rule", "agreement rule", RULE, 0.0),
    ("ReTriage (ours)", "ReTriage (offline)", "ReTriage (offline)", OURS, 0.31),
]
GROUPS = [("Fixed strategies", 0), ("Decision steps", 3)]


def read_all(path):
    """method name -> (MRR@10, rerank ms) from the == ALL block."""
    out, on = {}, False
    for line in open(path):
        if line.startswith("== "):
            on = line.strip() == "== ALL"
            continue
        if on and line.strip() and not line.startswith("method"):
            name = line[:42].strip()
            parts = line[42:].split()
            out[name] = (float(parts[2]), float(parts[4]))
    return out


def main():
    F.style()
    data = {"PopQA": read_all("results/e13_compare_popqa.txt"),
            "TriviaQA": read_all("results/e13_compare_trivia.txt")}
    # rows top to bottom, with a gap between the two groups
    ys, y = [], 0.0
    for i in range(len(ROWS)):
        if i == GROUPS[1][1]:
            y += 0.7
        ys.append(y)
        y += 1.0
    fig, axes = plt.subplots(2, 2, figsize=(F.TEXTW, 5.6), gridspec_kw={"width_ratios": [1, 1], "wspace": 0.08,
                                                                        "hspace": 0.42})
    TMAX = 300.0
    rows_csv = [["dataset", "strategy", "MRR@10", "reranker_ms", "decision_ms", "total_ms"]]
    for r, ds in enumerate(("PopQA", "TriviaQA")):
        axq, axt = axes[r]
        col = 1 if ds == "PopQA" else 2
        vals = []
        for label, n_pop, n_tri, c, dms in ROWS:
            mrr, rms = data[ds][n_pop if ds == "PopQA" else n_tri]
            vals.append((label, c, mrr, rms, dms))
            rows_csv.append([ds, label, mrr, rms, dms, rms + dms])
        bge = [v for v in vals if v[0] == "Always BGE"][0][2]
        # highlight band behind ReTriage's row
        for ax in (axq, axt):
            ax.axhspan(ys[-1] - 0.5, ys[-1] + 0.5, color="#f6ecf4", zorder=0, lw=0)
        # quality: dots, with a dashed line at always BGE
        axq.axvline(bge, color=F.AXIS, lw=0.8, ls=(0, (3, 2)), zorder=1)
        for (label, c, mrr, rms, dms), yy in zip(vals, ys):
            axq.plot([mrr], [yy], "o", ms=7, color=c, mec="white", mew=1.0, zorder=3)
            axq.text(mrr + 0.003, yy, "%.3f" % mrr, va="center", ha="left", fontsize=7.5,
                     color=F.INK if c in (OURS, RULE) else F.INK2,
                     fontweight="bold" if c == OURS else "normal")
        axq.set_xlim(0.585, 0.705)
        axq.set_yticks(ys)
        axq.set_yticklabels([v[0] for v in vals])
        for t, v in zip(axq.get_yticklabels(), vals):
            if v[1] == OURS:
                t.set_fontweight("bold")
                t.set_color(OURS)
        if r == 0:
            axq.set_title("Ranking quality, MRR@10\n(higher is better \u2192)", loc="left", fontsize=8.5)
        axq.text(-0.02, 1.0 if r == 0 else 1.02, ds, transform=axq.transAxes, ha="right", va="bottom",
                 fontsize=10, fontweight="bold", color=F.INK)
        axq.text(bge - 0.002, (ys[2] + ys[3]) / 2, "always-BGE level", ha="right", va="center", fontsize=7,
                 color=F.INK2)
        # time: reranker time + decision-step time, stacked
        for (label, c, mrr, rms, dms), yy in zip(vals, ys):
            shown_r = min(rms, TMAX)
            shown_d = min(dms, max(TMAX - shown_r, 0))
            axt.barh(yy, shown_r, height=0.62, color=c, alpha=0.85, zorder=2, lw=0)
            if dms > 0:
                axt.barh(yy, shown_d, left=shown_r, height=0.62, color="white", edgecolor=c,
                         hatch="////", lw=0.8, zorder=2)
            total = rms + dms
            if total > TMAX:
                axt.text(TMAX + 4, yy, "%s ms" % format(int(round(total)), ","), va="center", ha="left",
                         fontsize=7.5, color=F.INK2, clip_on=False)
            else:
                axt.text(total + 4, yy, "%d ms" % round(total), va="center", ha="left", fontsize=7.5,
                         color=F.INK if c in (OURS, RULE) else F.INK2,
                         fontweight="bold" if c == OURS else "normal")
        axt.set_xlim(0, TMAX)
        axt.set_yticks(ys)
        axt.set_yticklabels([])
        axt.tick_params(axis="y", length=0)
        if r == 0:
            axt.set_title("Time added per question, ms\n(\u2190 lower is better)", loc="left", fontsize=8.5)
        for ax in (axq, axt):
            ax.set_ylim(ys[-1] + 0.6, -0.6)
            ax.grid(axis="y", visible=False)
            ax.tick_params(axis="y", length=0)
            ax.spines["left"].set_visible(False)
    # legend for the time bars, once
    from matplotlib.patches import Patch
    handles = [Patch(facecolor=F.INK2, alpha=0.85, label="reranking"),
               Patch(facecolor="white", edgecolor=F.INK2, hatch="////", label="decision step itself")]
    axes[0][1].legend(handles=handles, loc="upper right", fontsize=7.5, frameon=False, handlelength=1.6)
    F.save(fig, "f15_overview")
    os.makedirs(os.path.join(F.OUT, "data"), exist_ok=True)
    with open(os.path.join(F.OUT, "data", "f15_overview.csv"), "w", newline="") as f:
        csv.writer(f).writerows(rows_csv)


if __name__ == "__main__":
    main()
