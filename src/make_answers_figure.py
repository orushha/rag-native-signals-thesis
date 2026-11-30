"""Thesis figure f16 (RQ3): how much reranking improves the answers, by passages read.

Qwen2.5-7B-Instruct answers from the top 1, 3 or 5 passages of the order each strategy chose
(20 candidates reranked). Bars = answer accuracy of the strategy minus answer accuracy without
reranking (keep order), in percentage points; test splits, mean of 5 seeds.
Input: results/e18_rq3_<data>[_qwen7b_k20_n1|_n3].txt (E18, E22), == ALL block, column "acc".
Writes figures/f16_answers_by_passages.pdf/.png and figures/data/f16_answers_by_passages.csv.

Run from the repo root: python3 src/make_answers_figure.py
"""
import csv
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_thesis_figures as F  # noqa: E402

plt = F.plt
OURS, RULE = "#b4459b", "#2a78d6"
METHODS = [("always MiniLM", "Always MiniLM", "#c9c8c2"),
           ("always BGE (Jacob et al. setting)", "Always BGE", "#7c7b76"),
           ("agreement rule", "Agreement rule (67 to 84% of BGE's time)", RULE),
           ("ReTriage (offline)", "ReTriage, ours (44 to 50% of BGE's time)", OURS)]
FILES = {("PopQA", 1): "results/e18_rq3_popqa_qwen7b_k20_n1.txt",
         ("PopQA", 3): "results/e18_rq3_popqa_qwen7b_k20_n3.txt",
         ("PopQA", 5): "results/e18_rq3_popqa.txt",
         ("TriviaQA", 1): "results/e18_rq3_trivia_qwen7b_k20_n1.txt",
         ("TriviaQA", 3): "results/e18_rq3_trivia_qwen7b_k20_n3.txt",
         ("TriviaQA", 5): "results/e18_rq3_trivia.txt"}


def read_acc(path):
    out, on = {}, False
    for line in open(path):
        if line.startswith("== "):
            on = line.strip() == "== ALL"
            continue
        if on and line.strip() and not line.startswith("method"):
            out[line[:44].strip()] = float(line[44:].split()[0])
    return out


def read_ci(path):
    """95% interval of ReTriage minus keep order (answer accuracy) from the -- ALL bootstrap block."""
    on = False
    for line in open(path):
        if line.startswith("-- "):
            on = line.strip() == "-- ALL"
            continue
        if on and line.startswith("ReTriage (offline)") and "keep order" in line:
            inside = line.split("[")[1].split("]")[0].split(",")
            return float(inside[0]), float(inside[1])
    raise SystemExit("no interval in " + path)


def main():
    F.style()
    rows = [["dataset", "passages", "strategy", "accuracy", "accuracy_keep_order", "gain_points"]]
    fig, axes = plt.subplots(1, 2, figsize=(F.TEXTW, 3.0), sharey=True, gridspec_kw={"wspace": 0.06})
    ns = [1, 3, 5]
    w = 0.19
    for ax, ds in zip(axes, ("PopQA", "TriviaQA")):
        keeps = []
        for i, n in enumerate(ns):
            acc = read_acc(FILES[(ds, n)])
            keep = acc["keep order (KO_T10)"]
            top = max(100 * (acc[k] - keep) for k, _, _ in METHODS)
            for j, (key, label, c) in enumerate(METHODS):
                g = 100 * (acc[key] - keep)
                rows.append([ds, n, label, acc[key], keep, round(g, 1)])
                x = i + (j - 1.5) * w
                ax.bar(x, g, width=w * 0.92, color=c, zorder=2, lw=0)
                if c == OURS:
                    lo, hi = read_ci(FILES[(ds, n)])
                    ax.plot([x, x], [100 * lo, 100 * hi], color=F.INK, lw=1.0, zorder=4)
                    ax.plot([x - w * 0.18, x + w * 0.18], [100 * lo] * 2, color=F.INK, lw=1.0, zorder=4)
                    ax.plot([x - w * 0.18, x + w * 0.18], [100 * hi] * 2, color=F.INK, lw=1.0, zorder=4)
                    yl = 100 * hi + 0.15 if g >= 0 else 100 * lo - 0.15
                    ax.text(x, yl, "%+.1f" % g, ha="center", va="bottom" if g >= 0 else "top",
                            fontsize=7.5, color=OURS, fontweight="bold")
            keeps.append(keep)
        ax.axhline(0, color=F.INK2, lw=0.8, zorder=3)
        ax.set_xticks(range(len(ns)))
        ax.set_xticklabels(["1 passage", "3 passages", "5 passages"])

        ax.text(0, 1.0, "without reranking: " + " / ".join("%.1f" % (100 * k) for k in keeps) + "% correct", transform=ax.transAxes, ha="left", va="bottom",
                fontsize=7, color=F.INK2)
        ax.tick_params(axis="x", length=0, pad=4)
        ax.set_title(ds, loc="left", fontsize=10, fontweight="bold", pad=14)
        ax.grid(axis="x", visible=False)
        ax.set_ylim(-3.0, 8.6)
    axes[0].set_ylabel("extra correct answers vs no reranking\n(percentage points)")
    axes[1].text(1.0, 0.0, "black line: 95% interval for ReTriage", transform=axes[1].transAxes,
                 ha="right", va="bottom", fontsize=7, color=F.INK2)
    fig.text(0.5, -0.01, "number of passages given to the generator (Qwen2.5-7B), out of 20 retrieved",
             ha="center", va="top", fontsize=8, color=F.INK2)
    from matplotlib.patches import Patch
    fig.legend(handles=[Patch(color=c, label=l) for _, l, c in METHODS], loc="lower center",
               bbox_to_anchor=(0.5, -0.215), fontsize=8, frameon=False, ncol=2, handlelength=1.2,
               columnspacing=1.6)
    F.save(fig, "f16_answers_by_passages")
    os.makedirs(os.path.join(F.OUT, "data"), exist_ok=True)
    with open(os.path.join(F.OUT, "data", "f16_answers_by_passages.csv"), "w", newline="") as f:
        csv.writer(f).writerows(rows)


if __name__ == "__main__":
    main()
