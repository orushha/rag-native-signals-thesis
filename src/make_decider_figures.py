"""Thesis figures for the decision model (E12, E12b), same style as make_thesis_figures.py.

Re-runs the online streams (deterministic seeds, CPU, about 2 minutes) and writes:
  f11_online_learning   PopQA stream: MRR@10 per window relative to always BGE (top) and
                        reranker time per window (bottom) for the frozen, cold and warm deciders,
                        the agreement rule and always MiniLM
  f12_workloads         MRR@10 on WL1 and WL2 per method, PopQA and TriviaQA streams
plus figures/data/f11_online_learning.csv and f12_workloads.csv with the plotted numbers.
Run from the repo root: python3 src/make_decider_figures.py
"""
import csv
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_thesis_figures as F  # noqa: E402
import online_decider as O  # noqa: E402
import rl_decider as R  # noqa: E402
from sklearn.model_selection import train_test_split  # noqa: E402

plt = F.plt
OURS = "#b4459b"  # validated with the four strategy colours (dataviz validator, CVD adjacent pass)
COL = dict(F.COL, ours=OURS)
METRIC = "MRR@10"


def streams(data, csv_path, titles, src, src_csv, src_titles, seeds, src_epochs, lam=0.02, eps=0.05):
    R.USE_TITLES = True
    Q = R.load(data, csv_path, 0, titles)
    S = R.load(src, src_csv, 0, src_titles)
    sstrat = np.array([1 if q["wl"] == "WL2" else 0 for q in S])
    runs = {}
    for seed in seeds:
        qs = [Q[i] for i in np.random.RandomState(seed).permutation(len(Q))]
        tr, _ = train_test_split(np.arange(len(S)), test_size=0.4, random_state=seed, stratify=sstrat)
        src_train = [S[i] for i in tr]
        warm = R.FallbackDecider(src_train, lam, METRIC, seed, hidden=8, epochs=src_epochs)
        frozen = R.FallbackDecider(src_train, lam, METRIC, seed, hidden=8, epochs=src_epochs)
        res = {
            "keep": O.fixed_stream(qs, lambda q: "keep", METRIC),
            "minilm": O.fixed_stream(qs, lambda q: "minilm", METRIC),
            "bge": O.fixed_stream(qs, lambda q: "bge", METRIC),
            "cascade": O.fixed_stream(qs, R.agreement, METRIC),
            "frozen": O.stream(frozen, qs, 0.0, False, seed),
            "cold": O.stream(O.cold_decider(qs, lam, METRIC, seed, 8), qs, eps, True, seed),
            "warm": O.stream(warm, qs, eps, True, seed),
        }
        for k, v in res.items():
            runs.setdefault(k, []).append(v)
    return runs


def windows(runs, key, n_win, col):
    arr = np.array([[x[col] for x in r] for r in runs[key]])  # seeds x positions
    m = arr.mean(0)
    edges = np.linspace(0, len(m), n_win + 1).astype(int)
    return np.array([m[a:b].mean() for a, b in zip(edges[:-1], edges[1:])]), edges


def f11(runs):
    n_win = 7
    base, edges = windows(runs, "bge", n_win, 0)
    x = (edges[:-1] + edges[1:]) / 2.0
    lines = [("warm", "ReTriage, online warm (from TriviaQA)", OURS, "-", "o"),
             ("cold", "ReTriage, online cold", OURS, "--", "v"),
             ("frozen", "ReTriage, frozen (TriviaQA)", OURS, ":", "x"),
             ("cascade", "Agreement rule", COL["cascade"], "-", "^"),
             ("minilm", "Always MiniLM", COL["minilm"], "-", "s")]
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(F.TEXTW, 4.4), sharex=True,
                                 gridspec_kw={"height_ratios": [1.6, 1]})
    a1.axhline(0, color=COL["bge"], lw=1.2, label="Always BGE (reference)")
    out = [["window_mid"] + [k for k, *_ in lines] + ["bge_mrr"]]
    vals = {}
    for k, lab, c, ls, mk in lines:
        q, _ = windows(runs, k, n_win, 0)
        ms, _ = windows(runs, k, n_win, 1)
        vals[k] = (q, ms)
        a1.plot(x, q - base, color=c, ls=ls, marker=mk, ms=3.5, lw=1.3, label=lab)
        a2.plot(x, ms, color=c, ls=ls, marker=mk, ms=3.5, lw=1.3)
    bms, _ = windows(runs, "bge", n_win, 1)
    a2.plot(x, bms, color=COL["bge"], marker="D", ms=3.5, lw=1.2)
    a1.legend(loc="upper center", bbox_to_anchor=(0.5, 1.32), ncol=3, fontsize=7.5, handlelength=2.4)
    a1.set_ylabel("MRR@10 minus always BGE")
    a2.set_ylabel("Reranker ms per question")
    a2.set_xlabel("Position in the PopQA question stream (window means, %d windows)" % n_win)
    a1.set_xlim(0, edges[-1])
    for i, xm in enumerate(x):
        out.append([int(xm)] + ["%.4f" % vals[k][0][i] for k, *_ in lines] + ["%.4f" % base[i]])
    F.save(fig, "f11_online_learning")
    return out


def wl(runs, key, w):
    return float(np.mean([np.mean([x[0] for x in r if x[2] == w]) for r in runs[key]]))


def f12(pop, tri):
    keys = [("keep", "No-rerank"), ("minilm", "MiniLM"), ("bge", "BGE"),
            ("cascade", "Rule"), ("warm", "ReTriage")]
    marker = dict(F.MK, warm="P")
    fig, axes = plt.subplots(2, 2, figsize=(F.TEXTW, 4.3))
    out = [["dataset", "workload"] + [k for k, _ in keys]]
    rowlab = {"WL1": "WL1: retriever not right\nMRR@10", "WL2": "WL2: retriever right\nMRR@10"}
    for ci, (name, runs) in enumerate([("PopQA", pop), ("TriviaQA", tri)]):
        for ri, w in enumerate(["WL1", "WL2"]):
            ax = axes[ri, ci]
            vals = [wl(runs, k, w) for k, _ in keys]
            out.append([name, w] + ["%.4f" % v for v in vals])
            for xi, ((k, _), v) in enumerate(zip(keys, vals)):
                ax.plot([xi], [v], marker=marker[k], ms=7, color=COL.get(k, OURS), ls="none",
                        markeredgecolor="white", markeredgewidth=0.6)
                ax.text(xi, v, "  %.3f" % v, va="center", ha="left", fontsize=7, color=F.INK2)
            lo, hi = min(vals), max(vals)
            pad = (hi - lo) * 0.18 + 0.004
            ax.set_ylim(lo - pad, hi + pad)
            ax.set_xlim(-0.5, len(keys) - 0.2)
            ax.set_xticks(range(len(keys)))
            ax.set_xticklabels([lab for _, lab in keys] if ri == 1 else [""] * len(keys), fontsize=7.5)
            ax.grid(axis="x", visible=False)
            if ci == 0:
                ax.set_ylabel(rowlab[w])
            if ri == 0:
                ax.set_title(name, fontsize=8.5)
    fig.subplots_adjust(hspace=0.12, wspace=0.25)
    F.save(fig, "f12_workloads")
    return out


def write_csv(rows, name):
    os.makedirs(os.path.join(F.OUT, "data"), exist_ok=True)
    with open(os.path.join(F.OUT, "data", name + ".csv"), "w", newline="") as f:
        csv.writer(f).writerows(rows)


def main():
    F.style()
    pop = streams("results/rerank_per_query_title_k20_scores.jsonl", "results/rerank_per_query_title_k20.csv",
                  "results/titles_popqa_k20.jsonl", "results/trivia_rerank_per_query_title_k20_scores.jsonl",
                  "results/trivia_rerank_per_query_title_k20.csv", "results/titles_trivia_k20.jsonl",
                  [0, 1, 2, 3, 4], 10)
    tri = streams("results/trivia_rerank_per_query_title_k20_scores.jsonl", "results/trivia_rerank_per_query_title_k20.csv",
                  "results/titles_trivia_k20.jsonl", "results/rerank_per_query_title_k20_scores.jsonl",
                  "results/rerank_per_query_title_k20.csv", "results/titles_popqa_k20.jsonl",
                  [0, 1, 2], 40)
    write_csv(f11(pop), "f11_online_learning")
    write_csv(f12(pop, tri), "f12_workloads")


if __name__ == "__main__":
    main()
