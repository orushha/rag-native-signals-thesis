"""Thesis figure f18 (RQ1/RQ2): questions fixed and broken at rank 1 by each strategy.

Fixed  = the retriever's first passage does not contain the answer, the strategy's first passage does.
Broken = the retriever's first passage contains the answer, the strategy's first passage does not.
Share of test questions (5 test splits of E13, pooled), answer-string label, k = 20.
Input: per-question results results/pq_e13_<data>.jsonl (compare_deciders.py --per-query).
Writes figures/f18_fix_break.pdf/.png and figures/data/f18_fix_break.csv.

Run from the repo root: python3 src/make_fixbreak_figure.py
"""
import csv
import json
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_thesis_figures as F  # noqa: E402

plt = F.plt
OURS = "#b4459b"
FIX, BREAK = "#1f6f5c", "#c4553a"
ROWS = [("always MiniLM", "Always-MiniLM", "Always-MiniLM"),
        ("always BGE (Jacob et al. setting)", "Always-BGE", "Always-BGE"),
        ("Self-RAG critic gate", "Self-RAG gate", "Self-RAG gate"),
        ("CRAG evaluator gate", "CRAG gate", "CRAG gate"),
        ("Genc et al. router (trained on TriviaQA)", "Adaptive Re-Ranking router", None),
        ("Genc et al. router", None, "Adaptive Re-Ranking router"),
        ("agreement rule", "Agreement rule", "Agreement rule"),
        ("ReTriage (offline)", "ReTriage", "ReTriage")]
DATA = [("PopQA", "results/pq_e13_popqa.jsonl"), ("TriviaQA", "results/pq_e13_trivia.jsonl")]


def counts(path):
    keep = {}
    by = defaultdict(dict)
    for line in open(path):
        r = json.loads(line)
        k = (r["seed"], r["id"])
        if r["method"] == "keep order (KO_T10)":
            keep[k] = r["Hit@1"]
        else:
            by[r["method"]][k] = r["Hit@1"]
    out = {}
    for m, d in by.items():
        n = len(d)
        fix = sum(1 for k, h in d.items() if h == 1 and keep[k] == 0)
        brk = sum(1 for k, h in d.items() if h == 0 and keep[k] == 1)
        out[m] = (fix / float(n), brk / float(n), n)
    return out


def main():
    F.style()
    fig, axes = plt.subplots(1, 2, figsize=(F.TEXTW, 3.0), sharey=False, gridspec_kw={"wspace": 0.22})
    rows_csv = [["dataset", "strategy", "fixed_share", "broken_share", "net_points", "test_rows"]]
    for ax, (ds, path) in zip(axes, DATA):
        items = []
        if os.path.exists(path):
            c = counts(path)
            for key, lab_p, lab_t in ROWS:
                lab = lab_p if ds == "PopQA" else lab_t
                if lab is None or key not in c:
                    continue
                items.append((lab, c[key]))
        else:  # per-question files stay on the cluster: redraw from the saved shares
            for r in csv.DictReader(open(os.path.join(F.OUT, "data", "f18_fix_break.csv"))):
                if r["dataset"] == ds:
                    lab = "Adaptive Re-Ranking router" if r["strategy"] == "Adaptive Re-Ranking" else r["strategy"]
                    items.append((lab, (float(r["fixed_share"]), float(r["broken_share"]), int(r["test_rows"]))))
        ys = list(range(len(items)))
        for (lab, (fx, br, n)), y in zip(items, ys):
            ax.barh(y, 100 * fx, height=0.62, color=FIX, lw=0, zorder=2)
            ax.barh(y, -100 * br, height=0.62, color=BREAK, lw=0, zorder=2)
            ax.text(100 * fx + 0.4, y, "%.1f" % (100 * fx), va="center", ha="left", fontsize=7.2, color=FIX)
            ax.text(-100 * br - 0.4, y, "%.1f" % (100 * br), va="center", ha="right", fontsize=7.2, color=BREAK)
            ax.text(1.02, y, "%+.1f" % (100 * (fx - br)), transform=ax.get_yaxis_transform(), va="center",
                    ha="left", fontsize=7.8, color=OURS if lab.startswith("ReTriage") else F.INK,
                    fontweight="bold")
            rows_csv.append([ds, lab, round(fx, 4), round(br, 4), round(100 * (fx - br), 2), n])
        ax.axvline(0, color=F.INK2, lw=0.8, zorder=3)
        ax.set_yticks(ys)
        ax.set_yticklabels([i[0] for i in items] if ds == "PopQA" else [])
        for t, (lab, _) in zip(ax.get_yticklabels(), items):
            if lab.startswith("ReTriage"):
                t.set_fontweight("bold")
                t.set_color(OURS)
        ax.set_ylim(len(items) - 0.4, -0.6)
        ax.set_xlim(-9, 19)
        ax.set_xticks([-5, 0, 5, 10, 15])
        ax.set_xticklabels(["5", "0", "5", "10", "15"])
        ax.text(1.02, -0.75, "net", transform=ax.get_yaxis_transform(), ha="left", va="bottom", fontsize=7.5,
                color=F.INK, fontweight="bold")
        ax.grid(axis="y", visible=False)
        ax.tick_params(axis="y", length=0)
        ax.spines["left"].set_visible(False)
        ax.set_title(ds, loc="left", fontsize=10, fontweight="bold")
        ax.text(-0.3, -0.75, "← broken", ha="right", va="bottom", fontsize=7.5, color=BREAK)
        ax.text(0.3, -0.75, "fixed →", ha="left", va="bottom", fontsize=7.5, color=FIX)
        ax.set_ylim(len(items) - 0.4, -1.1)
    fig.text(0.5, -0.03, "% of questions where the strategy's first passage gains (fixed) or loses (broken) the answer,"
             " compared with no reranking", ha="center", va="top", fontsize=7.8, color=F.INK2)
    F.save(fig, "f18_fix_break")
    os.makedirs(os.path.join(F.OUT, "data"), exist_ok=True)
    with open(os.path.join(F.OUT, "data", "f18_fix_break.csv"), "w", newline="") as f:
        csv.writer(f).writerows(rows_csv)


if __name__ == "__main__":
    main()
