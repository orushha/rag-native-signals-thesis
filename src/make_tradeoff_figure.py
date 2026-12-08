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


# label placement per dataset and point: (dx, dy, ha) in points
LABELS = {
    "PopQA": {"keep": (7, 2, "left"), "minilm": (6, -13, "left"), "bge": (6, -14, "right"),
              "cascade": (-8, -3, "right")},
    "TriviaQA": {"keep": (7, 2, "left"), "minilm": (-8, -7, "right"), "bge": (6, -14, "right"),
                 "cascade": (-8, -3, "right")},
}
OTHER_LABELS = {"CRAG gate": (7, -3, "left"), "Self-RAG gate": (7, -3, "left"), "Adaptive Re-Ranking": (7, -13, "left")}


def main():
    F.style()
    panels = [("PopQA", "results/e10_rl_popqa_k20_titles_fb.txt"),
              ("TriviaQA", "results/e10_rl_trivia_k20_titles_fb.txt")]
    fixed = [("keep", "keep order", "No reranking"), ("minilm", "always MiniLM", "Always-MiniLM"),
             ("bge", "always BGE", "Always-BGE"), ("cascade", "agreement cascade", "Agreement rule")]
    others = [("CRAG evaluator gate", "CRAG gate", "v"), ("Self-RAG critic gate", "Self-RAG gate", "<"),
              ("Genc et al. router (trained on TriviaQA)", "Adaptive Re-Ranking", ">")]
    fig, axes = plt.subplots(1, 2, figsize=(F.TEXTW, 3.0), gridspec_kw={"wspace": 0.22})
    rows = [["dataset", "method", "lambda", "MRR@10", "rerank_ms"]]
    for ax, (name, path) in zip(axes, panels):
        curve = lambda_curve(path)
        xs, ys = [c[2] for c in curve], [c[1] for c in curve]
        ax.plot(xs, ys, "-o", color=OURS, lw=1.8, ms=4, mec="white", mew=0.8, zorder=4)
        for lam, y, x in curve:
            rows.append([name, "ReTriage", lam, y, x])
        hi = max(curve, key=lambda c: c[2])
        ax.annotate("\u03bb = 0", (hi[2], hi[1]), xytext=(5, -11), textcoords="offset points",
                    color=OURS, fontsize=7.5)
        for key, row, lab in fixed:
            y, x = all_row(path, row, 2, 5)
            rows.append([name, lab, "", y, x])
            ax.plot([x], [y], F.MK[key], color=F.COL[key], ms=7, mec="white", mew=1.0, zorder=5)
            dx, dy, ha = LABELS[name][key]
            text = "Always-\nMiniLM" if (name, key) == ("TriviaQA", "minilm") else lab
            ax.annotate(text, (x, y), xytext=(dx, dy), textcoords="offset points", fontsize=7.5,
                        color=F.INK, ha=ha, linespacing=1.0)
        if name == "PopQA":
            for row, lab, mk in others:
                y, x = all_row("results/e13_compare_popqa.txt", row, 2, 4)
                rows.append([name, lab, "", y, x])
                ax.plot([x], [y], mk, color=OTHER, ms=6, mfc="white", mew=1.3, zorder=5)
                dx, dy, ha = OTHER_LABELS[lab]
                ax.annotate(lab, (x, y), xytext=(dx, dy), textcoords="offset points", fontsize=7.5,
                            color=OTHER, ha=ha)
        pts = [r for r in rows[1:] if r[0] == name]
        xmax = max(r[4] for r in pts)
        ymin, ymax = min(r[3] for r in pts), max(r[3] for r in pts)
        pad = (ymax - ymin) * 0.08
        ax.set_xlim(-0.09 * xmax, xmax * 1.06)
        ax.set_ylim(ymin - pad, ymax + pad)
        ax.set_title(name, loc="left", fontsize=8.5)
        ax.set_xlabel("reranker time per question (ms)")
        ax.grid(axis="y", color="#e6e5e0", lw=0.8)
        ax.grid(axis="x", visible=False)
        ax.set_axisbelow(True)
    axes[0].set_ylabel("MRR@10")
    from matplotlib.lines import Line2D
    hs = [Line2D([], [], color=OURS, lw=1.8, marker="o", ms=4, mec="white",
                 label="ReTriage: one point per cost weight \u03bb (1 at left, 0 at right)"),
          Line2D([], [], ls="", marker="v", color=OTHER, mfc="white", mew=1.3, ms=6,
                 label="other papers' decision steps (PopQA)")]
    fig.legend(handles=hs, loc="lower center", bbox_to_anchor=(0.5, -0.15), ncol=2, fontsize=7.5,
               frameon=False, handlelength=2.0, columnspacing=1.8)
    F.save(fig, "f13_tradeoff")
    os.makedirs(os.path.join(F.OUT, "data"), exist_ok=True)
    with open(os.path.join(F.OUT, "data", "f13_tradeoff.csv"), "w", newline="") as f:
        csv.writer(f).writerows(rows)


if __name__ == "__main__":
    main()
