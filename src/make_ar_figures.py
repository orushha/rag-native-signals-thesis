"""Thesis figures f23 and f24: the comparison with Adaptive Re-Ranking (Genc et al., 2026) on BEIR.

f23  Cost and quality on the four datasets of the Adaptive Re-Ranking paper (BM25 top 50, test
     splits, MS MARCO dev). One panel per dataset: nDCG@10 against mean reranker time per query.
     ReTriage curve: one point per cost weight lambda (results/e24_ar_retriage_curve.txt, mean of
     5 seeds). Points: No reranking, Always-MiniLM, Always-m3, Agreement rule, and the Adaptive
     Re-Ranking router trained on that dataset (results/e24_ar_replication_beir.txt).
f24  Transfer. Both learned decision steps trained once on the pooled train splits of SciFact,
     NFCorpus, FiQA and MS MARCO, tested on those four and on four zero-shot datasets. Per dataset:
     nDCG@10 minus Always-MiniLM, with 95% paired bootstrap intervals (10,000 draws over test
     queries), from results/e25_pooled_perquery.json (written by src/ar_ci_pooled.py --dump).
Writes figures/f23_ar_tradeoff.pdf/.png, figures/f24_ar_transfer.pdf/.png and their data CSVs.
Run from the repo root: python3 src/make_ar_figures.py
"""
import csv
import json
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_thesis_figures as F  # noqa: E402

plt = F.plt
OURS = "#b4459b"   # ReTriage colour, as in f11 to f13
OTHER = "#5f5e5a"  # other papers' decision steps, as in f13
NAMES = {"keep": "No reranking (BM25)", "minilm": "Always-MiniLM", "bge": "Always-m3", "cascade": "Agreement rule"}
ROWS = {"keep": "No reranking", "minilm": "Always-MiniLM", "bge": "Always-m3", "cascade": "Agreement rule"}
TITLES = {"scifact": "SciFact", "nfcorpus": "NFCorpus", "fiqa": "FiQA", "msmarco": "MS MARCO (dev)",
          "arguana": "ArguAna", "quora": "Quora", "dbpedia-entity": "DBPedia", "fever": "FEVER"}
ROW = re.compile(r"^(\S.*?)\s+(\d\.\d{3})\s+(\d\.\d{3})\s+([\d.]+)\s+([\d.]+)\s+(\d+)%\s+(\d+)%")


def table(path):
    """{dataset: {row name: (nDCG@10, mean ms)}} from an ar_replication.py result file."""
    out, ds = {}, None
    for line in open(path):
        if line.startswith("== "):
            ds = line[3:].split(":")[0].strip()
            out[ds] = {}
        m = ROW.match(line)
        if m and ds:
            out[ds][m.group(1).strip()] = (float(m.group(2)), float(m.group(4)))
    return out


def find(rows, prefix):
    for k, v in rows.items():
        if k.startswith(prefix):
            return v
    raise SystemExit("row %r not found" % prefix)


def curve(path):
    pts = {}
    for line in open(path):
        m = re.match(r"(\S+) lambda (\S+)\s+nDCG@10 (\S+) MRR@10 \S+ ms (\S+)", line)
        if m:
            pts.setdefault(m.group(1), []).append((float(m.group(2)), float(m.group(3)), float(m.group(4))))
    return pts


# label offsets (points) and alignment per dataset and point, chosen by looking at the figure
LAB = {
    "scifact": {"keep": (6, -10, "left"), "minilm": (8, -3, "left"), "bge": (-7, -3, "right"),
                "cascade": (0, 7, "center"), "ar": (7, 1, "left"), "rt": (4, -19, "left")},
    "nfcorpus": {"keep": (6, -3, "left"), "minilm": (6, 3, "left"), "bge": (-6, -13, "center"),
                 "cascade": (0, -13, "center"), "ar": (6, 5, "left"), "rt": (-3, -21, "right")},
    "fiqa": {"keep": (6, -3, "left"), "minilm": (8, -11, "left"), "bge": (-7, 5, "right"),
             "cascade": (-7, 5, "right"), "ar": (6, -10, "left"), "rt": (4, -19, "left")},
    "msmarco": {"keep": (6, -3, "left"), "minilm": (6, 6, "left"), "bge": (-7, -12, "right"),
                "cascade": (0, 7, "center"), "ar": (6, 4, "left"), "rt": (-2, -19, "right")},
}


def f23():
    tab = table("results/e24_ar_replication_beir.txt")
    cur = curve("results/e24_ar_retriage_curve.txt")
    fig, axes = plt.subplots(2, 2, figsize=(F.TEXTW, 5.0), gridspec_kw={"wspace": 0.2, "hspace": 0.42})
    rows = [["dataset", "method", "lambda", "nDCG@10", "rerank_ms"]]
    for ax, ds in zip(axes.flat, ["scifact", "nfcorpus", "fiqa", "msmarco"]):
        c = sorted(cur[ds], key=lambda p: p[2])
        ax.plot([p[2] for p in c], [p[1] for p in c], "-o", color=OURS, lw=1.8, ms=3.5, mec="white",
                mew=0.7, zorder=4)
        for lam, y, x in c:
            rows.append([ds, "ReTriage", lam, y, x])
        top = c[-1]
        dx, dy, ha = LAB[ds]["rt"]
        ax.annotate("ReTriage\nλ = 0", (top[2], top[1]), xytext=(dx, dy), textcoords="offset points",
                    color=OURS, fontsize=7, linespacing=1.0, ha=ha)
        for key in ("keep", "minilm", "bge", "cascade"):
            y, x = find(tab[ds], ROWS[key])
            rows.append([ds, NAMES[key], "", y, x])
            ax.plot([x], [y], F.MK[key], color=F.COL[key], ms=6.5, mec="white", mew=1.0, zorder=5)
            dx, dy, ha = LAB[ds][key]
            ax.annotate(NAMES[key].replace(" (BM25)", ""), (x, y), xytext=(dx, dy), textcoords="offset points",
                        fontsize=7, color=F.INK, ha=ha)
        y, x = find(tab[ds], "Adaptive Re-Ranking")
        rows.append([ds, "Adaptive Re-Ranking", "", y, x])
        ax.plot([x], [y], ">", color=OTHER, ms=6, mfc="white", mew=1.3, zorder=5)
        dx, dy, ha = LAB[ds]["ar"]
        ax.annotate("Adaptive Re-Ranking", (x, y), xytext=(dx, dy), textcoords="offset points", fontsize=7,
                    color=OTHER, ha=ha)
        pts = [r for r in rows[1:] if r[0] == ds]
        xmax = max(r[4] for r in pts)
        ymin, ymax = min(r[3] for r in pts), max(r[3] for r in pts)
        pad = (ymax - ymin) * 0.12
        ax.set_xlim(-0.06 * xmax, xmax * 1.08)
        ax.set_ylim(ymin - pad, ymax + pad)
        ax.set_title(TITLES[ds], loc="left", fontsize=8.5)
        ax.grid(axis="y", color=F.GRID, lw=0.8)
        ax.grid(axis="x", visible=False)
        ax.set_axisbelow(True)
    for ax in axes[1]:
        ax.set_xlabel("reranker time per query (ms, V100)")
    for ax in axes[:, 0]:
        ax.set_ylabel("nDCG@10")
    from matplotlib.lines import Line2D
    hs = [Line2D([], [], color=OURS, lw=1.8, marker="o", ms=3.5, mec="white",
                 label="ReTriage: one point per cost weight λ (high λ at left, λ = 0 at right)"),
          Line2D([], [], ls="", marker=">", color=OTHER, mfc="white", mew=1.3, ms=6,
                 label="Adaptive Re-Ranking router, trained on the same dataset")]
    fig.legend(handles=hs, loc="lower center", bbox_to_anchor=(0.5, -0.05), ncol=1, fontsize=7.5,
               frameon=False, handlelength=2.0)
    F.save(fig, "f23_ar_tradeoff")
    with open(os.path.join(F.OUT, "data", "f23_ar_tradeoff.csv"), "w", newline="") as f:
        csv.writer(f).writerows(rows)


def f24(draws=10000):
    pq = json.load(open("results/e25_pooled_perquery.json"))
    order = ["scifact", "nfcorpus", "fiqa", "msmarco", "arguana", "quora", "dbpedia-entity", "fever"]
    methods = [("Always-m3", "Always-m3", F.COL["bge"], "D", "white"),
               ("Agreement rule", "Agreement rule", F.COL["cascade"], "^", None),
               ("ReTriage", "ReTriage", OURS, "o", None),
               ("Adaptive Re-Ranking", "Adaptive Re-Ranking", OTHER, ">", "white")]
    rng = np.random.RandomState(0)
    fig, ax = plt.subplots(figsize=(F.TEXTW, 4.4))
    rows = [["dataset", "method", "diff_vs_minilm", "lo", "hi", "minilm_nDCG@10"]]
    ys = {}
    y = 0.0
    for i, ds in enumerate(order):
        if i == 4:
            y += 0.7   # gap between the training datasets and the unseen ones
        ys[ds] = y
        y += 1.0
    off = {"Always-m3": -0.27, "Agreement rule": -0.09, "ReTriage": 0.09, "Adaptive Re-Ranking": 0.27}
    for ds in order:
        base = np.array(pq[ds]["Always-MiniLM"])
        idx = rng.randint(0, len(base), size=(draws, len(base)))
        for key, lab, col, mk, mfc in methods:
            d = np.array(pq[ds][key]) - base
            lo, hi = np.percentile(d[idx].mean(1), [2.5, 97.5])
            yy = ys[ds] + off[key]
            ax.plot([lo, hi], [yy, yy], color=col, lw=1.6, solid_capstyle="round", zorder=3)
            ax.plot([d.mean()], [yy], mk, color=col, ms=5.5, mec=col if mfc else "white", mfc=mfc or col,
                    mew=1.2 if mfc else 0.8, zorder=4)
            rows.append([ds, lab, round(float(d.mean()), 4), round(float(lo), 4), round(float(hi), 4),
                         round(float(base.mean()), 4)])
    ax.axvline(0, color=F.COL["minilm"], lw=1.2, zorder=2)
    ax.text(0.002, -0.85, "Always-MiniLM", color=F.COL["minilm"], fontsize=7, ha="left", va="center")
    ax.set_yticks([ys[d] for d in order])
    ax.set_yticklabels(["%s\n(%s)" % (TITLES[d].replace(" (dev)", ""), "{:,} queries".format(len(pq[d]["Always-MiniLM"])))
                        for d in order], fontsize=7.5, linespacing=1.0)
    ax.set_ylim(ys[order[-1]] + 0.6, -1.15)
    ax.axhline((ys["msmarco"] + ys["arguana"]) / 2, color=F.GRID, lw=0.8)
    ax.text(1.0, ys["scifact"] - 0.55, "datasets in the pooled training set (their test splits)", transform=ax.get_yaxis_transform(),
            ha="right", fontsize=7, color=F.INK2, style="italic")
    ax.text(1.0, ys["arguana"] - 0.55, "zero-shot datasets: no training queries from them", transform=ax.get_yaxis_transform(),
            ha="right", fontsize=7, color=F.INK2, style="italic")
    ax.set_xlabel("nDCG@10 difference from Always-MiniLM (dot: mean; line: 95% interval)")
    ax.grid(axis="x", color=F.GRID, lw=0.8)
    ax.grid(axis="y", visible=False)
    ax.set_axisbelow(True)
    from matplotlib.lines import Line2D
    hs = [Line2D([], [], color=col, lw=1.6, marker=mk, ms=5.5, mfc=mfc or col, mec=col if mfc else "white",
                 label=lab + (" (pooled training)" if lab in ("ReTriage", "Adaptive Re-Ranking") else ""))
          for key, lab, col, mk, mfc in methods]
    fig.legend(handles=hs, loc="lower center", bbox_to_anchor=(0.55, -0.07), ncol=4, fontsize=7,
               frameon=False, handlelength=1.8, columnspacing=1.2)
    F.save(fig, "f24_ar_transfer")
    with open(os.path.join(F.OUT, "data", "f24_ar_transfer.csv"), "w", newline="") as f:
        csv.writer(f).writerows(rows)


if __name__ == "__main__":
    F.style()
    os.makedirs(os.path.join(F.OUT, "data"), exist_ok=True)
    which = sys.argv[1:] or ["f23", "f24"]
    if "f23" in which:
        f23()
    if "f24" in which:
        f24()
