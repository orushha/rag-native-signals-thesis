"""E14: decision steps at several reranking depths k (CPU, replay of saved scores).

Question: does reranking more candidates (k = 20, 50, 100) change which decision step is best,
and how much reranker time does ReTriage save as k grows?

For each k the first k retriever candidates are reranked (MiniLM, BGE). Metrics at 10 and 20.
Rows: keep order, always MiniLM, always BGE, agreement rule, ReTriage (FallbackDecider,
lambda chosen on validation, same as compare_deciders.py), oracle (best path per question,
ties to the cheapest). "Pool ceiling" = share of questions with a relevant passage anywhere in
the k candidates: no reordering can do better than this on Hit.
Reranker time: measured at the CSV's n_ctx and scaled linearly to k (rl_decider.load).
Same 60/20/20 splits stratified by WL (seeds 0 to 4, mean over seeds).
No title signals (the BEIR files have none).

Usage:
python src/depth_deciders.py --data results/scifact_msmarco_rerank_per_query_k100_scores.jsonl \
    --csv results/scifact_msmarco_rerank_per_query_k100.csv --ks 20 50 100 --tag scifact_msmarco
"""
import argparse
import json

import numpy as np
from sklearn.model_selection import train_test_split

import rl_decider as R

COLS = ["Hit@10", "MRR@10", "nDCG@10", "MRR@20", "Recall@20"]


def run_k(Q, seeds, pq=None, k=0):
    strat = np.array([1 if q["wl"] == "WL2" else 0 for q in Q])
    table, lam_used = {}, []
    for seed in seeds:
        idx = np.arange(len(Q))
        tr, rest = train_test_split(idx, test_size=0.4, random_state=seed, stratify=strat)
        va, te = train_test_split(rest, test_size=0.5, random_state=seed, stratify=strat[rest])
        train, val, test = [Q[i] for i in tr], [Q[i] for i in va], [Q[i] for i in te]
        rows = {
            "keep order": (lambda q: "keep", "fixed"),
            "always MiniLM": (lambda q: "minilm", "fixed"),
            "always BGE": (lambda q: "bge", "fixed"),
            "agreement rule": (R.agreement, "cascade"),
            "oracle": (R.oracle_fn("MRR@10"), "fixed"),
        }
        for name, (fn, mode) in rows.items():
            table.setdefault(name, []).append(R.evaluate(test, fn, mode))
            if pq is not None:
                pq += [dict(r, seed=seed, method=name, k=k) for r in R.per_query(test, fn, mode)]
        best = None
        for lam in R.LAMBDAS:
            d = R.FallbackDecider(train, lam, "MRR@10", seed)
            v = R.evaluate(val, d.decide, "cascade")["ALL"]["MRR@10"]
            if best is None or v > best[0] + 1e-9:
                best = (v, d, lam)
        lam_used.append(best[2])
        table.setdefault("ReTriage (offline)", []).append(R.evaluate(test, best[1].decide, "cascade"))
        if pq is not None:
            pq += [dict(r, seed=seed, method="ReTriage (offline)", k=k) for r in R.per_query(test, best[1].decide, "cascade")]
    return table, lam_used


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--csv", required=True)
    ap.add_argument("--ks", type=int, nargs="+", default=[20, 50, 100])
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    ap.add_argument("--scale-free", action="store_true", help="scale-free state (E17)")
    ap.add_argument("--expensive", default="", help="expensive reranker name in the score files (E21: bge-reranker-v2-m3); default BGE base")
    ap.add_argument("--per-query", default="", help="also write per-question results here (for bootstrap_ci.py)")
    ap.add_argument("--tag", default="")
    args = ap.parse_args()
    R.SCALE_FREE = args.scale_free
    if args.expensive:
        R.B = args.expensive  # the "BGE" path is now this reranker
    R.USE_TITLES = False
    pq = [] if args.per_query else None
    L = []
    p = L.append
    p("E14 decision steps by reranking depth k | %s | test splits, mean of seeds %s" % (args.data, args.seeds))
    p("metrics at 10 and 20; ms = reranker time per question, scaled linearly from the measured n_ctx to k")
    for k in args.ks:
        Q = R.load(args.data, args.csv, k)
        ceiling = np.mean([1.0 if sum(q["rel"]) else 0.0 for q in Q])
        n_wl1 = sum(1 for q in Q if q["wl"] == "WL1")
        table, lam_used = run_k(Q, args.seeds, pq, k)
        for g in ("ALL", "WL1", "WL2"):
            p("")
            p("== k = %d | %s | %d questions (WL1 %d) | pool ceiling (relevant anywhere in the %d) %.3f | ReTriage lambdas %s"
              % (k, g, len(Q), n_wl1, k, ceiling, lam_used))
            p("%-22s" % "method" + "".join("%10s" % c for c in COLS) + "%10s%8s%8s" % ("ms", "MiniLM", "BGE"))
            for name, runs in table.items():
                a = lambda m: float(np.mean([r[g][m] for r in runs]))
                p("%-22s" % name + "".join("%10.3f" % a(c) for c in COLS)
                  + "%10.1f%8.2f%8.2f" % (a("ms"), a("minilm_calls"), a("bge_calls")))
    text = "\n".join(L)
    print(text)
    if pq is not None:
        with open(args.per_query, "w") as f:
            for r in pq:
                f.write(json.dumps(r) + "\n")
    if args.tag:
        with open("results/e14_depth_%s.txt" % args.tag, "w") as f:
            f.write(text + "\n")


if __name__ == "__main__":
    main()
