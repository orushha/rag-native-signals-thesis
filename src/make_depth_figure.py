"""Thesis figure f20 (RQ1): reranking more candidates (depth k = 20, 50, 100) on SciFact.

Left: share of claims with a relevant abstract anywhere among the k candidates (the pool ceiling),
and share with one in the top 10 (Hit@10) after each strategy. Right: reranker time per claim.
SciFact (300 claims, Contriever-MS MARCO, qrels), test splits of 5 seeds; reranker time measured at
k = 100 and scaled linearly to k (depth_deciders.py). bge-reranker-v2-m3 from E21.
Input: results/e14_depth_scifact_msmarco.txt and results/e14_depth_m3_scifact_msmarco.txt.
Writes figures/f20_depth.pdf/.png and figures/data/f20_depth.csv.

Run from the repo root: python3 src/make_depth_figure.py
"""
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_thesis_figures as F  # noqa: E402

plt = F.plt
KS = [20, 50, 100]


def parse(path):
    """k -> {"ceiling": x, method: (Hit@10, MRR@10, ms)} from the == k | ALL blocks."""
    out, k = {}, None
    for line in open(path):
        m = re.match(r"== k = (\d+) \| ALL .* pool ceiling \(relevant anywhere in the \d+\) ([\d.]+)", line)
        if m:
            k = int(m.group(1))
            out[k] = {"ceiling": float(m.group(2))}
            continue
        if line.startswith("=="):
            k = None
            continue
        if k and line.strip() and not line.startswith("method"):
            name = line[:22].strip()
            p = line[22:].split()
            out[k][name] = (float(p[0]), float(p[1]), float(p[5]))
    return out


def main():
    F.style()
    base = parse("results/e14_depth_scifact_msmarco.txt")
    m3 = parse("results/e14_depth_m3_scifact_msmarco.txt")
    lines = [("always m3", m3, "always BGE", "#3d3c39", "h", "Always-m3"),
             ("always BGE", base, "always BGE", "#8f8e88", "D", "Always-BGE"),
             ("always MiniLM", base, "always MiniLM", "#b9b8b1", "s", "Always-MiniLM"),
             ("keep", base, "keep order", "#7c7b76", "", "No reranking")]
    rows = [["k", "series", "Hit@10", "MRR@10", "reranker_ms"]]
    fig, (axl, axr) = plt.subplots(1, 2, figsize=(F.TEXTW, 2.9), gridspec_kw={"wspace": 0.3})
    ceil = [100 * base[k]["ceiling"] for k in KS]
    axl.plot(KS, ceil, color=F.INK, lw=2.0, ls=(0, (4, 2)), marker="D", ms=5, zorder=4)
    axl.annotate("", xy=(100, 85.8), xytext=(100, 94.6),
                 arrowprops=dict(arrowstyle="<->", color=F.INK2, lw=0.8))
    axl.text(97, 89.0, "gap\ngrows", ha="right", va="center", fontsize=7.5, color=F.INK2)
    for k, c in zip(KS, ceil):
        rows.append([k, "pool ceiling", c / 100, "", ""])
    label_y = {}
    for key, src, row, col, mk, lab in lines:
        hit = [100 * src[k][row][0] for k in KS]
        ms = [src[k][row][2] for k in KS]
        for k, h, mm, mr in zip(KS, hit, ms, [src[k][row][1] for k in KS]):
            rows.append([k, lab, h / 100, mr, mm])
        ls = (0, (1, 2)) if key == "keep" else "-"
        axl.plot(KS, hit, color=col, lw=1.8, ls=ls, marker=mk or None, ms=5, zorder=3, label=lab)
        label_y[lab] = hit[-1]
        if key != "keep":
            axr.plot(KS, ms, color=col, lw=1.8, marker=mk, ms=5, zorder=3)
            axr.text(KS[-1] + 4, ms[-1], "%s ms" % format(int(round(ms[-1])), ","), va="center", ha="left",
                     fontsize=7.5, color=col)
    axl.set_xticks(KS)
    axl.set_xlim(15, 105)
    axl.set_ylim(74, 98)
    axl.yaxis.set_major_formatter(F.matplotlib.ticker.PercentFormatter(100, decimals=0))
    axl.set_xlabel("candidates reranked (k)")
    axl.set_title("Claims with a relevant abstract in the top 10", loc="left", fontsize=8.5)
    axr.set_xticks(KS)
    axr.set_xlim(15, 105)
    axr.set_ylim(0, 3300)
    axr.set_xlabel("candidates reranked (k)")
    axr.set_title("Reranker time per claim (ms)", loc="left", fontsize=8.5)
    axr.yaxis.set_major_formatter(F.matplotlib.ticker.FuncFormatter(lambda v, _: format(int(v), ",")))
    from matplotlib.lines import Line2D
    hs = [Line2D([], [], color=F.INK, lw=2.0, ls=(0, (4, 2)), marker="D", ms=5, label="ceiling (anywhere among the k)")]
    hs += [Line2D([], [], color=col, lw=1.8, ls=(0, (1, 2)) if key == "keep" else "-", marker=mk or None, ms=5,
                  label=lab) for key, _, _, col, mk, lab in lines]
    fig.subplots_adjust(top=0.74)
    fig.legend(handles=hs, loc="lower center", bbox_to_anchor=(0.5, 0.86), ncol=3, fontsize=6.8, frameon=False,
               handlelength=2.2, columnspacing=1.6)
    F.save(fig, "f20_depth")
    os.makedirs(os.path.join(F.OUT, "data"), exist_ok=True)
    with open(os.path.join(F.OUT, "data", "f20_depth.csv"), "w", newline="") as f:
        csv.writer(f).writerows(rows)


if __name__ == "__main__":
    main()
