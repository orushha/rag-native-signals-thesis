"""Thesis figure f21 (RQ1): how much reranking helps depends on the type of question (PopQA).

One row per relation (question type, raw PopQA `prop`), sorted by the gain from BGE: MRR@10 without
reranking (grey dot) and with always-BGE (green dot), joined by a line, with the gain written on the
right, and the share of those questions that ReTriage sends to BGE. Test rows of the 5 splits of the
main comparison; relations with fewer than 40 questions grouped as "other".
Input: results/e23_relations_popqa.txt (relation_breakdown.py).
Writes figures/f21_relations.pdf/.png and figures/data/f21_relations.csv.

Run from the repo root: python3 src/make_relation_figure.py
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_thesis_figures as F  # noqa: E402

plt = F.plt
KEEP, BGE, OURS = "#a3a29c", "#1f6f5c", "#b4459b"


def parse(path):
    rows, share, part = {}, {}, 1
    for line in open(path):
        if line.startswith("share of questions"):
            part = 2
            continue
        p = line.split()
        if part == 1 and len(p) >= 9 and p[0] not in ("E23", "relation"):
            name = line[:14].strip()
            q = line[14:].split()
            rows[name] = {"n": int(q[0]), "keep": float(q[1]), "bge": float(q[3])}
        if part == 2 and "BGE" in line:
            name = line[:14].strip()
            share[name] = float(line.split("BGE")[1])
    return rows, share


def main():
    F.style()
    rows, share = parse("results/e23_relations_popqa.txt")
    rel = [r for r in rows if r not in ("ALL", "other")]
    rel.sort(key=lambda r: rows[r]["bge"] - rows[r]["keep"])
    fig, ax = plt.subplots(figsize=(F.TEXTW, 3.6))
    out = [["relation", "test_rows", "MRR@10_keep", "MRR@10_always_BGE", "gain", "ReTriage_to_BGE_share"]]
    for y, r in enumerate(rel):
        k, b = rows[r]["keep"], rows[r]["bge"]
        g = b - k
        ax.plot([k, b], [y, y], color=BGE if g > 0 else "#c4553a", lw=2.2, alpha=0.55, zorder=2,
                solid_capstyle="round")
        ax.plot([k], [y], "o", ms=7, color=KEEP, zorder=3)
        ax.plot([b], [y], "o", ms=7, color=BGE, zorder=3)
        ax.text(1.02, y, "%+.3f" % g, transform=ax.get_yaxis_transform(), va="center", ha="left", fontsize=8,
                color=F.INK, fontweight="bold" if abs(g) >= 0.08 else "normal")
        ax.text(1.16, y, "%d%%" % round(100 * share[r]), transform=ax.get_yaxis_transform(), va="center",
                ha="left", fontsize=8, color=OURS)
        out.append([r, rows[r]["n"], k, b, round(g, 3), share[r]])
    ax.set_yticks(range(len(rel)))
    ax.set_yticklabels(["%s (%d)" % (r, rows[r]["n"]) for r in rel])
    ax.set_ylim(len(rel) - 0.4, -1.3)
    ax.set_xlim(0.2, 1.0)
    ax.set_xlabel("MRR@10 on PopQA questions of this type")
    ax.grid(axis="y", visible=False)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.text(1.02, -1.0, "gain from\nBGE", transform=ax.get_yaxis_transform(), ha="left", va="center", fontsize=7.5,
            color=F.INK, fontweight="bold")
    ax.text(1.16, -1.0, "ReTriage\nuses BGE", transform=ax.get_yaxis_transform(), ha="left", va="center",
            fontsize=7.5, color=OURS, fontweight="bold")
    from matplotlib.lines import Line2D
    ax.legend(handles=[Line2D([], [], ls="", marker="o", ms=7, color=KEEP, label="no reranking"),
                       Line2D([], [], ls="", marker="o", ms=7, color=BGE, label="always BGE")],
              loc="lower right", fontsize=8, frameon=False, ncol=2, bbox_to_anchor=(1.0, 1.0))
    F.save(fig, "f21_relations")
    os.makedirs(os.path.join(F.OUT, "data"), exist_ok=True)
    with open(os.path.join(F.OUT, "data", "f21_relations.csv"), "w", newline="") as f:
        csv.writer(f).writerows(out)


if __name__ == "__main__":
    main()
