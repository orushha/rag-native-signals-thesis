"""Thesis figures from the real result files (vector PDF + 300 dpi PNG preview).

Every number is read from results/ (per-query CSVs, *_scores.jsonl, analysis .txt files,
RQ3 jsonl); nothing is typed in. Run from the repo root:
    python3 src/make_thesis_figures.py            -> figures/*.pdf, figures/*.png
Figures (file name: what it shows):
  f1_fixed_strategies      Hit@1 of the four strategies per dataset, 95% bootstrap CI
  f2_rank_transitions      PopQA: retriever rank of the first relevant passage vs BGE rank
  f3_title_ablation        fixes and breaks at rank 1, passage text only vs title + text
  f4_demotion_types        why BGE and MiniLM demote the answer passage (PopQA, gold-page label)
  f5_score_gap             Hit@1 by retriever score-gap quintile (PopQA)
  f6_cost_quality          Hit@1 vs reranker time: fixed strategies, mixing line, routers, cascades
  f7_depth                 Hit@1, Hit@5 and gold-in-pool vs candidate depth k; reranker time vs k
  f8_rq3_answers           answer accuracy per strategy with 95% CI (PopQA, TriviaQA)
  f9_rq3_by_context        answer accuracy by where the relevant passage sits in what the generator read
  f10_retriever_quality    SciFact: rank 1 before and after reranking, two retrievers
Style: one colour per strategy everywhere (keep grey, MiniLM orange, BGE aqua, cascade blue),
plus a marker shape per strategy, direct labels, light grid, no dual axes.
"""
import csv
import json
import os
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import font_manager  # noqa: E402

R = "results"
OUT = "figures"
B, M = "bge-reranker-base", "ms-marco-MiniLM-L-6-v2"

INK, INK2, GRID, AXIS = "#0b0b0b", "#52514e", "#e6e5e0", "#a3a29c"
COL = {"keep": "#8a8984", "minilm": "#eb6834", "bge": "#1baf7a", "cascade": "#2a78d6"}
MK = {"keep": "o", "minilm": "s", "bge": "D", "cascade": "^"}
LAB = {"keep": "No reranking", "minilm": "Always-MiniLM", "bge": "Always-BGE", "cascade": "Agreement rule"}
DATASETS = [("PopQA", "rerank_per_query_title"), ("TriviaQA", "trivia_rerank_per_query_title"),
            ("SciFact", "scifact_msmarco_rerank_per_query_k10")]
TEXTW = 6.3  # inches, a typical LaTeX text width


def style():
    fam = "DejaVu Sans"
    names = {f.name for f in font_manager.fontManager.ttflist}
    for cand in ("Inter", "Source Sans 3", "Helvetica", "Arial"):
        if cand in names:
            fam = cand
            break
    plt.rcParams.update({
        "font.family": fam, "font.size": 8.5, "axes.titlesize": 9, "axes.labelsize": 8.5,
        "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8,
        "axes.edgecolor": AXIS, "axes.linewidth": 0.7, "axes.labelcolor": INK, "text.color": INK,
        "xtick.color": INK2, "ytick.color": INK2, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
        "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
        "pdf.fonttype": 42, "ps.fonttype": 42, "savefig.bbox": "tight", "savefig.pad_inches": 0.03,
        "figure.dpi": 150,
    })


def save(fig, name):
    os.makedirs(OUT, exist_ok=True)
    fig.savefig(os.path.join(OUT, name + ".pdf"))
    fig.savefig(os.path.join(OUT, name + ".png"), dpi=300)
    plt.close(fig)
    print("wrote", name)


def rows(name):
    return list(csv.DictReader(open(os.path.join(R, name + ".csv"), encoding="utf-8")))


def scores(name):
    return {str(json.loads(l)["id"]): json.loads(l) for l in open(os.path.join(R, name + "_scores.jsonl"), encoding="utf-8")}


def boot(x, n=2000, seed=0):
    x = np.asarray(x, dtype=float)
    idx = np.random.RandomState(seed).randint(0, len(x), size=(n, len(x)))
    m = x[idx].mean(axis=1)
    return x.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5)


def strategy_ranks(rs):
    keep = np.array([int(r["init_rank"]) for r in rs])
    mini = np.array([int(r["rank_" + M]) for r in rs])
    bge = np.array([int(r["rank_" + B]) for r in rs])
    agree = np.array([int(r["top1pos_" + M]) == 1 for r in rs]) if "top1pos_" + M in rs[0] else None
    casc = np.where(agree, mini, bge) if agree is not None else None
    return {"keep": keep, "minilm": mini, "bge": bge, "cascade": casc}


def seed_means(path):
    """Parse the 'Over seeds' table of router/cascade/e7b outputs -> {method: (hit1, ms)}."""
    out, on = {}, False
    for line in open(path, encoding="utf-8"):
        if line.startswith("Over seeds") or line.startswith("method") and "Hit@1" in line:
            on = True
            continue
        if on:
            m = re.match(r"^(\S+)\s+([\d.]+) \(\s*[\d.]+\)\s+[\d.]+ \(\s*[\d.]+\)\s+([\d.]+) \(", line)
            if m:
                out[m.group(1)] = (float(m.group(2)), float(m.group(3)))
    return out


def direct_label(ax, x, y, text, color, dx=4, dy=0, ha="left", va="center", size=7.5):
    ax.annotate(text, (x, y), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va,
                fontsize=size, color=INK2 if color is None else color)


# ------------------------------------------------------------------ F1
def f1():
    fig, axes = plt.subplots(1, 3, figsize=(TEXTW, 2.2), sharey=True)
    order = ["keep", "minilm", "bge", "cascade"]
    for ax, (dname, f) in zip(axes, DATASETS):
        rk = strategy_ranks(rows(f))
        for i, s in enumerate(order):
            m, lo, hi = boot(rk[s] == 1)
            ax.errorbar(i, m, yerr=[[m - lo], [hi - m]], fmt=MK[s], color=COL[s], ms=6, capsize=0, elinewidth=1.4)
            ax.annotate("%.3f" % m, (i, hi), xytext=(0, 3), textcoords="offset points", ha="center", va="bottom", fontsize=7, color=INK2)
        ax.set_xticks(range(4))
        ax.set_xticklabels(["No-rerank", "MiniLM", "BGE", "Rule"], fontsize=7)
        ax.set_title(dname, loc="left", fontweight="bold")
        ax.grid(axis="x", visible=False)
        ax.set_xlim(-0.6, 3.6)
    axes[0].set_ylabel("Hit@1 (top 10 reranked)")
    save(fig, "f1_fixed_strategies")


# ------------------------------------------------------------------ F2
def f2():
    rs = rows("rerank_per_query_title")
    lab = [str(i) for i in range(1, 11)] + ["none"]
    pos = lambda r: r - 1 if r > 0 else 10
    T = np.zeros((11, 11), dtype=int)
    for r in rs:
        T[pos(int(r["init_rank"])), pos(int(r["rank_" + B]))] += 1
    fig, ax = plt.subplots(figsize=(3.6, 3.3))
    show = np.where(T > 0, np.log10(T + 1), np.nan)
    ax.imshow(show, cmap=matplotlib.colors.LinearSegmentedColormap.from_list("b", ["#e9f1fb", "#2a78d6", "#0d3a73"]), aspect="equal")
    for i in range(11):
        for j in range(11):
            if T[i, j]:
                ax.text(j, i, str(T[i, j]), ha="center", va="center", fontsize=6.3,
                        color="white" if T[i, j] >= 40 else INK)
    ax.set_xticks(range(11)); ax.set_xticklabels(lab)
    ax.set_yticks(range(11)); ax.set_yticklabels(lab)
    ax.set_xlabel("Rank of first relevant passage after BGE")
    ax.set_ylabel("Rank before reranking (retriever)")
    ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(False)
    save(fig, "f2_rank_transitions")


# ------------------------------------------------------------------ F3
def f3():
    sets = [("Text only", "rerank_per_query"), ("Title + text", "rerank_per_query_title")]
    fig, ax = plt.subplots(figsize=(TEXTW * 0.62, 2.3))
    x = 0
    ticks, tl = [], []
    for model, key in [("MiniLM", M), ("BGE", B)]:
        for sname, f in sets:
            rs = rows(f)
            i = np.array([int(r["init_rank"]) for r in rs]); b = np.array([int(r["rank_" + key]) for r in rs])
            fix = int(((i != 1) & (b == 1)).sum()); brk = int(((i == 1) & (b != 1)).sum())
            c = COL["minilm"] if model == "MiniLM" else COL["bge"]
            ax.bar(x, fix, width=0.7, color=c)
            ax.bar(x, -brk, width=0.7, color=c, alpha=0.45, hatch="////", edgecolor="white", linewidth=0)
            ax.text(x, fix + 4, "+%d" % fix, ha="center", va="bottom", fontsize=7, color=INK2)
            ax.text(x, -brk - 4, "-%d" % brk, ha="center", va="top", fontsize=7, color=INK2)
            ax.text(x, max(fix, 0) + 22, "net %+d" % (fix - brk), ha="center", va="bottom", fontsize=7, color=INK, fontweight="bold")
            ticks.append(x); tl.append("%s\n%s" % (model, sname))
            x += 1
        x += 0.6
    ax.axhline(0, color=AXIS, linewidth=0.8)
    ax.set_xticks(ticks); ax.set_xticklabels(tl, fontsize=7.5)
    ax.set_ylabel("Questions (PopQA)")
    ax.set_ylim(-175, 185)
    ax.grid(axis="x", visible=False)
    save(fig, "f3_title_ablation")


# ------------------------------------------------------------------ F4
def f4():
    rs = rows("rerank_per_query_title")
    meta = {r["id"]: r for r in csv.DictReader(open(os.path.join(R, "rq1_meta_rerank_per_query_title.csv"), encoding="utf-8"))}
    cats = ["Same-name entity", "Right page, wrong paragraph", "Label artefact"]
    ccol = ["#2a78d6", "#7fb0ea", "#c3c2b7"]
    fig, ax = plt.subplots(figsize=(TEXTW, 1.9))
    for yi, (name, key) in enumerate([("BGE", B), ("MiniLM", M)]):
        cnt = [0, 0, 0]
        for r in rs:
            i, b = int(r["init_rank"]), int(r["rank_" + key])
            if i == 1 and b != 1:
                m = meta[r["id"]]
                kg, bg = m["keep_top1_gold"] == "1", m[key + "_top1_gold"] == "1"
                cnt[0 if kg and not bg else 1 if kg and bg else 2] += 1
        tot, left = sum(cnt), 0
        for k, c in enumerate(cnt):
            ax.barh(yi, c / tot, left=left, color=ccol[k], height=0.62, edgecolor="white", linewidth=1.5)
            if c / tot >= 0.12:
                ax.text(left + c / tot / 2, yi, "%d (%.0f%%)" % (c, 100 * c / tot), ha="center", va="center", fontsize=7,
                        color="white" if k == 0 else INK)
            else:
                ax.annotate("%d (%.0f%%)" % (c, 100 * c / tot), (left + c / tot / 2, yi - 0.31), xytext=(0, 3),
                            textcoords="offset points", ha="center", va="bottom", fontsize=6.5, color=INK2)
            left += c / tot
        ax.text(1.01, yi, "n = %d breaks" % tot, va="center", fontsize=7, color=INK2)
    ax.set_yticks([0, 1]); ax.set_yticklabels(["BGE", "MiniLM"])
    ax.invert_yaxis()
    ax.set_xlim(0, 1); ax.set_xticks([0, 0.25, 0.5, 0.75, 1]); ax.set_xticklabels(["0", "25%", "50%", "75%", "100%"])
    ax.grid(axis="y", visible=False)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in ccol]
    ax.legend(handles, cats, ncol=3, loc="lower left", bbox_to_anchor=(0, 1.0), fontsize=7.5, handlelength=1, columnspacing=1.2)
    save(fig, "f4_demotion_types")


# ------------------------------------------------------------------ F5
def f5():
    rs = rows("rerank_per_query_title")
    gap = np.array([float(r["gap12"]) for r in rs])
    rk = strategy_ranks(rs)
    qs = np.percentile(gap, [20, 40, 60, 80])
    bins = np.digitize(gap, qs)
    fig, ax = plt.subplots(figsize=(TEXTW * 0.6, 2.4))
    for s in ["keep", "minilm", "bge", "cascade"]:
        y = [np.mean(rk[s][bins == b] == 1) for b in range(5)]
        ax.plot(range(5), y, marker=MK[s], color=COL[s], lw=1.6, ms=5, label=LAB[s])
    ax.set_xticks(range(5)); ax.set_xticklabels(["Q1\nsmallest", "Q2", "Q3", "Q4", "Q5\nlargest"])
    ax.set_xlabel("Retriever score gap between passages 1 and 2 (quintiles)")
    ax.set_ylabel("Hit@1")
    ax.legend(loc="upper left", fontsize=7.2)
    save(fig, "f5_score_gap")


# ------------------------------------------------------------------ F6
def f6():
    files = [("PopQA", "title", "popqa_title"), ("TriviaQA", "trivia_title", "trivia_title"),
             ("SciFact", "scifact_msmarco_k10", "scifact_msmarco_k10")]
    fig, axes = plt.subplots(1, 3, figsize=(TEXTW, 2.5))
    for ax, (dname, tag, vtag) in zip(axes, files):
        ro = seed_means(os.path.join(R, "e4_router_%s.txt" % tag))
        ca = seed_means(os.path.join(R, "e4b_cascade_%s.txt" % tag))
        vv = seed_means(os.path.join(R, "e7b_vectors_%s.txt" % vtag)) if os.path.exists(os.path.join(R, "e7b_vectors_%s.txt" % vtag)) else {}
        fixed = [("keep", ca["keep"]), ("minilm", ca["always_cheap"]), ("bge", ca["always_exp"])]
        xs = [p[1][1] for p in fixed]; ys = [p[1][0] for p in fixed]
        ax.plot(xs, ys, ls=(0, (4, 3)), color=AXIS, lw=1.1, zorder=1)
        routers = [ro.get("gap_rule/max"), ro.get("lr_score/max"), ro.get("lr_query/max"), vv.get("router_vec_mlp")]
        for p in routers:
            if p:
                ax.scatter(p[1], p[0], s=22, color="#c3c2b7", edgecolor="white", linewidth=0.5, zorder=2)
        for key in ["lr_cascade/max"]:
            if key in ca:
                ax.scatter(ca[key][1], ca[key][0], s=26, marker="^", facecolor="white", edgecolor=COL["cascade"], linewidth=1.2, zorder=3)
        if vv.get("cascade_vec_mlp"):
            p = vv["cascade_vec_mlp"]
            ax.scatter(p[1], p[0], s=26, marker="^", facecolor="white", edgecolor=COL["cascade"], linewidth=1.2, zorder=3)
        for s, p in fixed:
            ax.scatter(p[1], p[0], s=34, marker=MK[s], color=COL[s], edgecolor="white", linewidth=0.6, zorder=4)
        ag = ca["agree_rule"]
        ax.scatter(ag[1], ag[0], s=48, marker="^", color=COL["cascade"], edgecolor="white", linewidth=0.6, zorder=5)
        direct_label(ax, fixed[2][1][1], fixed[2][1][0], "BGE", INK2, dx=0, dy=-7, ha="center", va="top", size=6.8)
        direct_label(ax, fixed[1][1][1], fixed[1][1][0], "MiniLM", INK2, dx=4, dy=-5, ha="left", va="top", size=6.8)
        direct_label(ax, fixed[0][1][1], fixed[0][1][0], "No-rerank", INK2, dx=4, dy=0, size=6.8)
        ax.set_title(dname, loc="left", fontweight="bold")
        ax.set_xlabel("Reranker ms per question")
        lo = min(ys + [p[0] for p in routers if p]) - 0.01
        hi = max(ys + [ag[0]]) + 0.012
        ax.set_ylim(lo, hi)
    axes[0].set_ylabel("Hit@1 (held-out, mean of 5 splits)")
    h = [plt.Line2D([], [], ls=(0, (4, 3)), color=AXIS),
         plt.Line2D([], [], ls="", marker="o", color="#c3c2b7", ms=5),
         plt.Line2D([], [], ls="", marker="^", markerfacecolor="white", markeredgecolor=COL["cascade"], ms=6),
         plt.Line2D([], [], ls="", marker="^", color=COL["cascade"], ms=6.5)]
    fig.legend(h, ["mixing fixed strategies", "pre-rerank routers (LR, MLP, gap rule)", "learned cascades (LR, MLP)", "Agreement rule (no training)"],
               ncol=4, loc="lower left", bbox_to_anchor=(0.0, 0.9), fontsize=7, handlelength=1.6, columnspacing=1.0)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    save(fig, "f6_cost_quality")


# ------------------------------------------------------------------ F7
def depth_table(path):
    out = {}
    for line in open(path, encoding="utf-8"):
        m = re.match(r"^\s*(\d+)\s+(keep|cheap|exp|cascade|oracle)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.na]+)", line)
        if m:
            out.setdefault(int(m.group(1)), {})[m.group(2)] = (float(m.group(3)), float(m.group(4)), m.group(6))
        m2 = re.match(r"^\s*(\d+)\s+answer anywhere in top-k: ([\d.]+)", line)
        if m2:
            out.setdefault(int(m2.group(1)), {})["pool"] = float(m2.group(2))
    return out


def f7():
    sets = [("PopQA", "e2e_depth_rerank_per_query_title_k20.txt"), ("TriviaQA", "e2e_depth_trivia_rerank_per_query_title_k20.txt"),
            ("SciFact", "e2e_depth_scifact_msmarco_rerank_per_query_k100.txt")]
    fig, axes = plt.subplots(2, 3, figsize=(TEXTW, 3.9), gridspec_kw={"height_ratios": [1.6, 1]})
    for j, (dname, f) in enumerate(sets):
        p = os.path.join(R, f)
        if not os.path.exists(p):
            continue
        D = depth_table(p)
        ks = sorted(k for k in D if "exp" in D[k] and k >= 3)
        ax = axes[0, j]
        ax.plot(ks, [D[k]["pool"] for k in ks], color=INK2, lw=1.2, ls=(0, (1, 1.6)), marker=".", label="answer in pool")
        ax.plot(ks, [D[k]["exp"][1] for k in ks], color=COL["bge"], lw=1.2, ls=(0, (4, 2)), marker=MK["bge"], ms=3.5, label="BGE Hit@5")
        for s, key in [("keep", "keep"), ("minilm", "cheap"), ("bge", "exp"), ("cascade", "cascade")]:
            ax.plot(ks, [D[k][key][0] for k in ks], color=COL[s], lw=1.6, marker=MK[s], ms=3.8, label=LAB[s] + " Hit@1")
        ax.set_xscale("log"); ax.set_xticks(ks); ax.set_xticklabels([str(k) for k in ks]); ax.minorticks_off()
        ax.set_title(dname, loc="left", fontweight="bold")
        ax.set_ylim(0.45, 0.98)
        ax2 = axes[1, j]
        for s, key in [("minilm", "cheap"), ("bge", "exp"), ("cascade", "cascade")]:
            ax2.plot(ks, [float(D[k][key][2]) for k in ks], color=COL[s], lw=1.4, marker=MK[s], ms=3.5)
        ax2.set_xscale("log"); ax2.set_yscale("log"); ax2.set_xticks(ks); ax2.set_xticklabels([str(k) for k in ks]); ax2.minorticks_off()
        ax2.set_xlabel("Candidates reranked (k)")
    axes[0, 0].set_ylabel("Share of questions")
    axes[1, 0].set_ylabel("Reranker ms per question")
    h, l = axes[0, 2].get_legend_handles_labels()
    fig.legend(h, l, ncol=3, loc="lower left", bbox_to_anchor=(0.0, 0.92), fontsize=7, handlelength=2, columnspacing=1.0)
    fig.tight_layout(rect=(0, 0, 1, 0.91))
    save(fig, "f7_depth")


# ------------------------------------------------------------------ F8, F9
def rq3(name):
    p = os.path.join(R, "rq3_%s_qwen7b.jsonl" % name)
    return [json.loads(l) for l in open(p, encoding="utf-8")] if os.path.exists(p) else None


def f8():
    sets = [("PopQA", rq3("popqa")), ("TriviaQA", rq3("trivia"))]
    fig, axes = plt.subplots(1, 2, figsize=(TEXTW * 0.8, 2.2))
    keys = [("keep", "keep"), ("minilm", "cheap"), ("bge", "exp"), ("cascade", "cascade")]
    for ax, (dname, Rq) in zip(axes, sets):
        for i, (s, k) in enumerate(keys):
            m, lo, hi = boot([r[k]["correct"] for r in Rq])
            ax.errorbar(i, m, yerr=[[m - lo], [hi - m]], fmt=MK[s], color=COL[s], ms=6, elinewidth=1.4, capsize=0)
            ax.annotate("%.3f" % m, (i, hi), xytext=(0, 3), textcoords="offset points", ha="center", va="bottom", fontsize=7, color=INK2)
        ax.set_xticks(range(4)); ax.set_xticklabels(["No-rerank", "MiniLM", "BGE", "Rule"], fontsize=7)
        ax.set_xlim(-0.6, 3.6); ax.grid(axis="x", visible=False)
        ax.set_title("%s (n = %s)" % (dname, format(len(Rq), ",")), loc="left", fontweight="bold")
    axes[0].set_ylabel("Answer accuracy")
    save(fig, "f8_rq3_answers")


def f9():
    Rq = rq3("popqa")
    rel = scores("rerank_per_query_title")
    keys = [("keep", "keep"), ("minilm", "cheap"), ("bge", "exp"), ("cascade", "cascade")]
    groups = ["relevant passage\nat rank 1", "relevant passage only\nat ranks 2 to 5", "no relevant passage\nin the top 5"]
    fig, ax = plt.subplots(figsize=(TEXTW * 0.72, 2.3))
    w = 0.19
    for i, (s, k) in enumerate(keys):
        vals, ns = [], []
        for g in range(3):
            sel = []
            for r in Rq:
                rr = rel[r["id"]]["relevant"]; ps = r[k]["passages"]
                t1, t5 = bool(rr[ps[0]]), any(rr[j] for j in ps)
                gg = 0 if t1 else 1 if t5 else 2
                if gg == g:
                    sel.append(r[k]["correct"])
            vals.append(np.mean(sel)); ns.append(len(sel))
        xs = np.arange(3) + (i - 1.5) * w
        ax.bar(xs, vals, width=w * 0.92, color=COL[s], label=LAB[s], hatch="" if s != "keep" else None)
        for x, v in zip(xs, vals):
            ax.text(x, v + 0.015, "%.2f" % v, ha="center", va="bottom", fontsize=6.3, color=INK2)
    ax.set_xticks(range(3)); ax.set_xticklabels(groups)
    ax.set_ylabel("Answer accuracy (PopQA)"); ax.set_ylim(0, 1.0); ax.grid(axis="x", visible=False)
    ax.legend(ncol=4, loc="lower left", bbox_to_anchor=(0, 1.0), fontsize=7, handlelength=1, columnspacing=1.0)
    save(fig, "f9_rq3_by_context")


# ------------------------------------------------------------------ F10
def f10():
    pairs = [("Unsupervised\nContriever", "scifact_rerank_per_query_k10"), ("Contriever-\nMS MARCO", "scifact_msmarco_rerank_per_query_k10")]
    fig, ax = plt.subplots(figsize=(TEXTW * 0.5, 2.3))
    for j, (name, f) in enumerate(pairs):
        if not os.path.exists(os.path.join(R, f + ".csv")):
            continue
        rk = strategy_ranks(rows(f))
        k1, b1 = np.mean(rk["keep"] == 1), np.mean(rk["bge"] == 1)
        ax.plot([0, 1], [k1, b1], color=COL["cascade"] if j else COL["keep"], lw=1.8, marker="o", ms=5)
        direct_label(ax, 0, k1, "%.3f" % k1, INK2, dx=-9, ha="right", size=7)
        direct_label(ax, 1, b1, "%.3f  %s" % (b1, name.replace("-\n", "-").replace("\n", " ")), COL["cascade"] if j else INK2, dx=6, dy=6 if j else -6, size=7)
    ax.set_xticks([0, 1]); ax.set_xticklabels(["Retriever order", "After BGE"])
    ax.set_xlim(-0.45, 2.2); ax.set_ylabel("Hit@1 (SciFact, k = 10)")
    ax.grid(axis="x", visible=False)
    save(fig, "f10_retriever_quality")


if __name__ == "__main__":
    style()
    for f in (f1, f2, f3, f4, f5, f6, f7, f8, f9, f10):
        try:
            f()
        except Exception as e:  # keep going so one missing file does not block the rest
            print("FAILED", f.__name__, repr(e))
