"""Thesis figure f19 (RQ1, new version): causes of broken rankings on PopQA.

BGE: the hand reading of all 62 BGE breaks (results/rq1_bge_breaks_k20_hand.csv, column by_hand).
MiniLM: the automatic classification by page title (figures/data/f19_demotion_types.csv, written by
make_demotion_figure.py), since its breaks were not read by hand.
Groups: A label artefact, B right page without the answer string, C entity confusion (similar name),
D unrelated page. Writes thesis/figures/f19_causes.pdf/.png and thesis/figures/data/f19_causes.csv.

Run from the repo root: python3 src/make_f19_causes.py
"""
import collections
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_thesis_figures as F  # noqa: E402

plt = F.plt
CATS = [("A", "label artefact (not a real loss)", "#c9c8c2", F.INK),
        ("B", "right page, but no answer string", "#9cc3e8", F.INK),
        ("C", "similar name (entity confusion)", "#c4553a", "white"),
        ("D", "unrelated page", "#7c7b76", "white")]
AUTO = {"label artefact (not a real loss)": "A", "same page, other paragraph": "B",
        "similar-name page (entity confusion)": "C", "unrelated page": "D"}


def main():
    F.style()
    hand = collections.Counter(r["by_hand"] for r in csv.DictReader(open("results/rq1_bge_breaks_k20_hand.csv")))
    auto = collections.Counter()
    for r in csv.DictReader(open("figures/data/f19_demotion_types.csv")):
        if r["reranker"] == "MiniLM":
            auto[AUTO[r["category"]]] = int(r["breaks"])
    bars = [("BGE, read by hand", hand), ("MiniLM, automatic", auto)]
    fig, ax = plt.subplots(figsize=(F.TEXTW * 0.85, 1.35))
    out = [["reranker", "group", "breaks", "share"]]
    for y, (name, cnt) in enumerate(bars):
        total = sum(cnt.values())
        left = 0.0
        for key, label, col, ink in CATS:
            n = cnt.get(key, 0)
            w = 100.0 * n / total
            ax.barh(y, w, left=left, color=col, edgecolor="white", linewidth=1.2, height=0.6)
            if n:
                ax.text(left + w / 2, y, "%d" % n, ha="center", va="center", fontsize=7.3, color=ink)
            out.append([name, label, n, "%.3f" % (n / total)])
            left += w
        ax.text(101.5, y, "%d breaks" % total, ha="left", va="center", fontsize=7.3, color=F.INK2)
    ax.set_yticks([0, 1])
    ax.set_yticklabels([b[0] for b in bars], fontsize=8)
    ax.set_ylim(1.5, -0.5)
    ax.set_xlim(0, 100)
    ax.set_xticks([0, 20, 40, 60, 80, 100])
    ax.set_xticklabels(["0%", "20%", "40%", "60%", "80%", "100%"])
    ax.set_xlabel("share of the breaks of each reranker")
    ax.grid(axis="y", visible=False)
    hs = [plt.Rectangle((0, 0), 1, 1, color=c[2]) for c in CATS]
    fig.legend(hs, [c[1] for c in CATS], ncol=4, loc="lower center", bbox_to_anchor=(0.55, 0.9),
               fontsize=6.8, frameon=False, handlelength=1.1, handletextpad=0.4, columnspacing=1.3)
    os.makedirs("thesis/figures/data", exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig("thesis/figures/f19_causes.%s" % ext, dpi=300)
    with open("thesis/figures/data/f19_causes.csv", "w", newline="") as f:
        csv.writer(f).writerows(out)
    for r in out:
        print(r)


if __name__ == "__main__":
    main()
