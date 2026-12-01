"""Thesis figure f13: quality against reranker time (cost-quality trade-off).

One panel per dataset (PopQA, TriviaQA), k = 20 passages reranked, test splits, mean of 5 seeds.
  ReTriage curve   the offline decider (titles + fallback) trained with each cost weight lambda
                   (0, 0.02, ..., 1); from results/e10_rl_<data>_k20_titles_fb.txt, "lambda curve"
  fixed points     keep order, always MiniLM, always BGE, agreement rule (same files)
  other papers     CRAG, Self-RAG and Genc et al. decision steps (PopQA only, from E13:
                   results/e13_compare_popqa.txt); reranker time only, their own decision time
                   is not on this axis (CRAG 923 ms, Self-RAG 46 ms per passage, Genc 8 ms)
Writes figures/f13_tradeoff.pdf/.png and figures/data/f13_tradeoff.csv.
Run from the repo root: python3 src/make_tradeoff_figure.py
"""
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_thesis_figures as F  # noqa: E402

plt = F.plt
OURS = "#b4459b"   # same ReTriage colour as f11 and f12
OTHER = "#5f5e5a"  # one neutral ink for the other papers; told apart by marker and direct label


def lambda_curve(path):
    pts = []
    for line in open(path):
        m = re.match(r"lambda (\S+)\s+val (\S+) \| test (\S+) \|\s+(\S+) ms", line)
        if m:
            pts.append((float(m.group(1)), float(m.group(3)), float(m.group(4))))
    return pts


def all_row(path, name, ncol_mrr, ncol_ms):
    """MRR@10 and ms of a method in the == ALL block of a result table."""
    in_all = False
    for line in open(path):
        if line.startswith("== "):
            in_all = line.strip() == "== ALL"
            continue
        if in_all and line.startswith(name):
            parts = line[len(name):].split()
            return float(parts[ncol_mrr]), float(parts[ncol_ms])
    raise SystemExit("%s not found in %s" % (name, path))


def main():
    F.style()
    panels = [("PopQA", "results/e10_rl_popqa_k20_titles_fb.txt"),
              ("TriviaQA", "results/e10_rl_trivia_k20_titles_fb.txt")]
    fixed = [("keep", "keep order", "No-rerank"), ("minilm", "always MiniLM", "MiniLM"),
             ("bge", "always BGE", "BGE"), ("cascade", "agreement cascade", "Rule")]
    others = [("CRAG evaluator gate", "CRAG", "v"), ("Self-RAG critic gate", "Self-RAG", "<"),
              ("Genc et al. router (trained on TriviaQA)", "Genc et al.", ">")]
    fig, axes = plt.subplots(1, 2, figsize=(F.TEXTW, 3.0), sharey=False)
    rows = [["dataset", "method", "lambda", "MRR@10", "rerank_ms"]]
    for ax, (name, path) in zip(axes, panels):
        curve = lambda_curve(path)
        xs, ys = [c[2] for c in curve], [c[1] for c in curve]
        ax.plot(xs, ys, "-P", color=OURS, lw=2, ms=7, mec="white", mew=1.0, zorder=4,
                label="ReTriage, one point per\ncost weight \u03bb (0 to 1)")
        for lam, y, x in curve:
            rows.append([name, "ReTriage", lam, y, x])
        lo = min(curve, key=lambda c: c[2])
        hi = max(curve, key=lambda c: c[2])
        ax.annotate("%s = %g" % ("\u03bb", hi[0]), (hi[2], hi[1]), xytext=(4, -12),
                    textcoords="offset points", color=OURS, fontsize=8)
        for key, row, lab in fixed:
            y, x = all_row(path, row, 2, 5)
            rows.append([name, lab, "", y, x])
            ax.plot([x], [y], F.MK[key], color=F.COL[key], ms=7, mec="white", mew=1.0, zorder=5)
            off = {"keep": (6, 3), "minilm": (-4, -13) if name == "PopQA" else (-12, 7),
                   "bge": (-10, -14), "cascade": (-12, 6)}[key]
            ax.annotate(lab, (x, y), xytext=off, textcoords="offset points", fontsize=8, color="#3d3d3a")
        if name == "PopQA":
            for row, lab, mk in others:
                y, x = all_row("results/e13_compare_popqa.txt", row, 2, 4)
                rows.append([name, lab, "", y, x])
                ax.plot([x], [y], mk, color=OTHER, ms=6, mfc="white", mew=1.3, zorder=5)
                off = {"CRAG": (6, -3), "Self-RAG": (6, -3), "Genc et al.": (-20, -13)}[lab]
                ax.annotate(lab, (x, y), xytext=off, textcoords="offset points", fontsize=8, color=OTHER)
        xmax = max(r[4] for r in rows[1:] if r[0] == name)
        ax.set_xlim(-10, xmax * 1.12)
        ax.legend(loc="lower right", frameon=False, fontsize=8, labelcolor=OURS, handlelength=1.5)
        ax.set_title(name)
        ax.set_xlabel("reranker time per question (ms)")
        ax.grid(axis="y", color="#e6e5e0", lw=0.8)
        ax.set_axisbelow(True)
    axes[0].set_ylabel("MRR@10 (test)")
    fig.tight_layout()
    F.save(fig, "f13_tradeoff")
    os.makedirs(os.path.join(F.OUT, "data"), exist_ok=True)
    with open(os.path.join(F.OUT, "data", "f13_tradeoff.csv"), "w", newline="") as f:
        csv.writer(f).writerows(rows)


if __name__ == "__main__":
    main()
