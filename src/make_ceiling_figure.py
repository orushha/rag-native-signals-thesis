"""Thesis figure f17 (RQ1): where the answer passage is, before and after reranking (the pool ceiling).

For every question: the rank of the first passage that contains an answer string among the 20
retrieved, in the retriever's order and after reranking all 20 with BGE base. Grouped as rank 1,
ranks 2 to 10, ranks 11 to 20, or not among the 20. All questions of each dataset (PopQA long-tail
1,399; TriviaQA 11,313), answer-string label, title + text, k = 20.
Writes figures/f17_pool_ceiling.pdf/.png and figures/data/f17_pool_ceiling.csv.

Run from the repo root: python3 src/make_ceiling_figure.py
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_thesis_figures as F  # noqa: E402
import rl_decider as R  # noqa: E402

plt = F.plt
DATA = [("PopQA", "results/rerank_per_query_title_k20_scores.jsonl", "results/rerank_per_query_title_k20.csv"),
        ("TriviaQA", "results/trivia_rerank_per_query_title_k20_scores.jsonl",
         "results/trivia_rerank_per_query_title_k20.csv")]
# categories: label, colour (one hue, darker = closer to the top; grey = out of reach)
CATS = [("rank 1", "#1f6f5c"), ("ranks 2 to 10", "#5fae96"), ("ranks 11 to 20", "#b9dfd0"),
        ("not among the 20 retrieved", "#d9d8d3")]


def bucket(order, rel):
    for pos, i in enumerate(order):
        if rel[i]:
            return 0 if pos == 0 else (1 if pos < 10 else 2)
    return 3


def main():
    F.style()
    rows_csv = [["dataset", "order", "category", "questions", "share"]]
    bars = []  # (dataset, row label, shares)
    for name, data, csvp in DATA:
        Q = R.load(data, csvp, 0)
        for lab, key in (("No reranking", "keep"), ("Always-BGE", "bge")):
            counts = [0, 0, 0, 0]
            for q in Q:
                counts[bucket(q["orders"][key], q["rel"])] += 1
            shares = [c / float(len(Q)) for c in counts]
            bars.append((name, lab, shares, len(Q)))
            for (cat, _), c, s in zip(CATS, counts, shares):
                rows_csv.append([name, lab, cat, c, round(s, 4)])
    fig, ax = plt.subplots(figsize=(F.TEXTW, 3.3))
    ys, y, prev = [], 0.0, None
    for name, lab, _, _ in bars:
        if prev is not None and name != prev:
            y += 0.55
        ys.append(y)
        y += 1.35
        prev = name
    for (name, lab, shares, n), yy in zip(bars, ys):
        left = 0.0
        for k, ((cat, c), s) in enumerate(zip(CATS, shares)):
            ax.barh(yy, s, left=left, height=0.68, color=c, lw=0, zorder=2,
                    hatch="////" if k == 3 else None, edgecolor="#a3a29c" if k == 3 else None)
            if s >= 0.05:
                ax.text(left + s / 2, yy, "%d%%" % round(100 * s), ha="center", va="center", fontsize=8,
                        color="white" if k in (0, 1) else F.INK, fontweight="bold" if k in (0, 3) else "normal")
            left += s
    ax.set_yticks(ys)
    ax.set_yticklabels([b[1] for b in bars])
    for name in ("PopQA", "TriviaQA"):
        idx = [i for i, b in enumerate(bars) if b[0] == name]
        n = bars[idx[0]][3]
        ax.text(-0.01, ys[idx[0]] - 0.62, "%s (%s questions)" % (name, format(n, ",")),
                transform=ax.get_yaxis_transform(), ha="right", va="bottom", fontsize=9, fontweight="bold")
    gray_left = 1 - bars[0][2][3]
    ax.annotate("not retrieved, so no reranker\ncan fix these questions", xy=(gray_left + bars[0][2][3] / 2, ys[0] - 0.36),
                xytext=(gray_left + bars[0][2][3] / 2, ys[0] - 1.05), ha="center", va="bottom", fontsize=7.5,
                color=F.INK2, arrowprops=dict(arrowstyle="-", color=F.INK2, lw=0.8))
    for name in ("PopQA", "TriviaQA"):
        idx = [i for i, b in enumerate(bars) if b[0] == name]
        gain = 100 * (bars[idx[1]][2][0] - bars[idx[0]][2][0])
        ax.text(bars[idx[1]][2][0] + 0.005, ys[idx[1]] - 0.675, "+%d percentage points at rank 1" % round(gain), ha="left",
                va="center", fontsize=7, color="#1f6f5c")
    ax.set_ylim(ys[-1] + 0.55, -1.3)
    ax.set_xlim(0, 1)
    ax.xaxis.set_major_formatter(F.matplotlib.ticker.PercentFormatter(1.0))
    ax.set_xlabel("share of questions, by the rank of the first passage that contains the answer")
    ax.grid(axis="y", visible=False)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    from matplotlib.patches import Patch
    handles = [Patch(facecolor=c, label=l, hatch="////" if i == 3 else None, edgecolor="#a3a29c" if i == 3 else c)
               for i, (l, c) in enumerate(CATS)]
    fig.subplots_adjust(top=0.84)
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.55, 0.93), ncol=4, fontsize=7,
               frameon=False, handlelength=1.2, columnspacing=1.4)
    F.save(fig, "f17_pool_ceiling")
    os.makedirs(os.path.join(F.OUT, "data"), exist_ok=True)
    with open(os.path.join(F.OUT, "data", "f17_pool_ceiling.csv"), "w", newline="") as f:
        csv.writer(f).writerows(rows_csv)


if __name__ == "__main__":
    main()
