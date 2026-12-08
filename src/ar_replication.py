"""Adaptive Re-Ranking replication (Genc et al., ICTIR 2026), step 3: the comparison table (CPU).

Their setup: BM25 top 50, light reranker MiniLM (L6), heavy reranker bge-reranker-v2-m3; official
train split for learning, official test split (dev for MS MARCO) for evaluation; graded nDCG@10.
Inputs (from rerank_beir.sh and bm25_beir.sh, pushed from the HPC):
  results/ar_<ds>_bm25_k50_<split>_scores.jsonl   per-passage reranker scores
  results/ar_<ds>_bm25_k50_<split>.csv            per-query reranker times
  results/ar_<ds>_bm25_k50_<split>_grades.jsonl   relevance grades of the 50 candidates + all judged grades
Strategies on the test split:
  No reranking (BM25), Always-MiniLM, Always-m3 (fixed); Agreement rule (MiniLM, then m3 if the top passage
  changed); ReTriage (three gates, trained on the train split, lambda chosen on a validation part of
  the train split, 5 seeds); Oracle (best option per query by their utility, ties to the cheaper).
  The Adaptive Re-Ranking router is added from its prediction file when it exists (--router).
Their labels (paper, Eq. 1 and 2): eff = (nDCG@10 + MRR@10) / 2;
  util = (1 - lambda) eff + lambda (1 - t / max t over the three options of that query), lambda = 0.05.
  Here t is the reranker time (BM25 time is the same for every option and not measured).
nDCG@10 is graded with linear gains and the ideal ranking over all judged documents (as in
pytrec_eval, used by BEIR). MRR@10 counts a document as relevant if its grade is above 0.

Usage: python src/ar_replication.py --ds scifact nfcorpus fiqa [--router results/ar_router_{ds}.jsonl]
       pooled / out-of-domain: --train-ds scifact nfcorpus fiqa msmarco --ds arguana quora ... --pooled results/ar_router_pooled.jsonl
Python 3.6 compatible; numpy and scikit-learn only.
"""
import argparse
import json
import math
import os
import sys

import numpy as np
from sklearn.model_selection import train_test_split

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rl_decider as R  # noqa: E402

R.B = "bge-reranker-v2-m3"   # the paper's heavy reranker; ReTriage's "bge" path is m3 here
LAM_PAPER = 0.05
# Their Table 3(a): nDCG@10 for BM25, L6, BGE (= m3), Router, Oracle
PAPER = {"fiqa": (.238, .327, .371, .306, .403), "nfcorpus": (.314, .330, .324, .337, .370),
         "msmarco": (.220, .388, .390, .363, .439), "scifact": (.658, .676, .720, .697, .756)}


def ndcg10(order, grades, judged):
    dcg = sum(grades[i] / math.log2(r + 2) for r, i in enumerate(order[:10]))
    idcg = sum(g / math.log2(r + 2) for r, g in enumerate(judged[:10]))
    return dcg / idcg if idcg else 0.0


def mrr10(order, grades):
    for r, i in enumerate(order[:10]):
        if grades[i] > 0:
            return 1.0 / (r + 1)
    return 0.0


def load(ds, split):
    base = "results/ar_%s_bm25_k50_%s" % (ds, split)
    Q = R.load(base + "_scores.jsonl", base + ".csv", 50)
    G = {}
    for line in open(base + "_grades.jsonl"):
        r = json.loads(line)
        G[str(r["id"])] = r
    for q in Q:
        g = G[str(q["id"])]
        grades, judged = g["grades"], g["judged"]
        if [1 if x > 0 else 0 for x in grades] != list(q["rel"]):
            raise SystemExit("grades do not match the relevance flags at %s %s %s" % (ds, split, q["id"]))
        t = {"keep": 0.0, "minilm": q["lat_m"], "bge": q["lat_b"]}
        tmax = max(t.values()) or 1.0
        q["util"] = {}
        for p, o in q["orders"].items():
            nd, mr = ndcg10(o, grades, judged), mrr10(o, grades)
            q["met"][p]["nDCG@10"] = nd          # graded, replaces the binary version
            q["met"][p]["MRR@10"] = mr
            q["met"][p]["util"] = (1 - LAM_PAPER) * (nd + mr) / 2 + LAM_PAPER * (1 - t[p] / tmax)
    return Q


def best_util(q):
    best = max(q["met"][p]["util"] for p in ("keep", "minilm", "bge"))
    for p in ("keep", "minilm", "bge"):   # ties go to the cheaper option
        if q["met"][p]["util"] == best:
            return p


def summarise(test, choose, mode):
    """mean nDCG@10, MRR@10, mean and median reranker ms, share of MiniLM and m3 calls."""
    nd, mr, ms, cm, cb = [], [], [], [], []
    for q in test:
        e = R.evaluate([q], choose, mode)["ALL"]
        nd.append(e["nDCG@10"]); mr.append(e["MRR@10"]); ms.append(e["ms"])
        cm.append(e["minilm_calls"]); cb.append(e["bge_calls"])
    return [np.mean(nd), np.mean(mr), np.mean(ms), np.median(ms), np.mean(cm), np.mean(cb)]


_TRAINED = {}


def retriage(train, test, seeds, metric="MRR@10"):
    """Per seed: learn on 80% of train for each lambda, keep the lambda with the best validation
    metric. The learned deciders are kept, so a pooled train set is learned once for all test sets."""
    rows, lams = [], []
    strat = np.array([1 if q["wl"] == "WL2" else 0 for q in train])
    for seed in seeds:
        key = (id(train), seed, metric)
        if key not in _TRAINED:
            tr, va = train_test_split(np.arange(len(train)), test_size=0.2, random_state=seed, stratify=strat)
            tr_q, va_q = [train[i] for i in tr], [train[i] for i in va]
            best = None
            for lam in R.LAMBDAS:
                dec = R.FallbackDecider(tr_q, lam, metric, seed)
                v = R.evaluate(va_q, dec.decide, "cascade")["ALL"][metric]
                if best is None or v > best[0] + 1e-9:
                    best = (v, lam, dec)
            _TRAINED[key] = best
        best = _TRAINED[key]
        lams.append(best[1])
        rows.append(summarise(test, best[2].decide, "cascade"))
    return list(np.mean(rows, axis=0)), lams


def router_rows(test, path, ds=None):
    """Mean over the seeds in the router's prediction file (one line per seed and test query).
    A pooled file holds several datasets; then only the lines of dataset ds are used."""
    preds = {}
    for line in open(path):
        r = json.loads(line)
        if ds and r.get("ds", ds) != ds:
            continue
        preds.setdefault(r.get("seed", 0), {})[str(r["id"])] = r["pred"]
    rows = [summarise(test, lambda q, p=p: p[str(q["id"])], "fixed") for p in preds.values()]
    return list(np.mean(rows, axis=0))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ds", nargs="+", default=["scifact", "nfcorpus", "fiqa"])
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    ap.add_argument("--pooled", default="", help="prediction file of the pooled router (all datasets)")
    ap.add_argument("--router", default="", help="prediction file pattern with {ds}, e.g. results/ar_router_{ds}.jsonl")
    ap.add_argument("--train-ds", nargs="+", default=[],
                    help="pooled: learn ReTriage on these datasets' train splits together (as the pooled router)")
    ap.add_argument("--scale-free", action="store_true", help="ReTriage reads only scale-free signals (E17)")
    a = ap.parse_args()
    R.SCALE_FREE = a.scale_free
    pooled_train = [q for d in a.train_ds for q in load(d, "train")]
    head = "%-24s %8s %8s %9s %9s %7s %7s   %s" % ("strategy", "nDCG@10", "MRR@10", "ms mean", "ms med",
                                                  "MiniLM", "m3", "paper nDCG@10")
    for ds in a.ds:
        test_split = "dev" if ds == "msmarco" else "test"
        train = pooled_train or load(ds, "train")
        test = load(ds, test_split)
        lab = [best_util(q) for q in train]
        print("\n== %s: %d train queries%s, %d %s queries; labels on train (their utility, lambda 0.05): "
              "BM25 %.1f%%, MiniLM %.1f%%, m3 %.1f%%" % (ds, len(train), " (pooled)" if pooled_train else "",
              len(test), test_split,
              *[100.0 * lab.count(p) / len(lab) for p in ("keep", "minilm", "bge")]), flush=True)
        print(head)
        p = PAPER.get(ds, ("",) * 5)
        rows = [("No reranking (BM25)", summarise(test, lambda q: "keep", "fixed"), p[0]),
                ("Always-MiniLM", summarise(test, lambda q: "minilm", "fixed"), p[1]),
                ("Always-m3", summarise(test, lambda q: "bge", "fixed"), p[2]),
                ("Agreement rule", summarise(test, R.agreement, "cascade"), "")]
        if a.router and os.path.exists(a.router.format(ds=ds)):
            rows.append(("Adaptive Re-Ranking", router_rows(test, a.router.format(ds=ds), ds), p[3]))
        if a.pooled and os.path.exists(a.pooled):
            rows.append(("Adaptive Re-Ranking, pooled", router_rows(test, a.pooled, ds), ""))
        rt, lams = retriage(train, test, a.seeds)
        rows.append(("ReTriage%s (lambda %s)" % (", pooled" if pooled_train else "", "/".join("%g" % l for l in lams)), rt, ""))
        rows.append(("Oracle (utility)", summarise(test, best_util, "fixed"), p[4]))
        for name, r, pv in rows:
            print("%-24s %8.3f %8.3f %9.1f %9.1f %6.0f%% %6.0f%%   %s"
                  % (name, r[0], r[1], r[2], r[3], 100 * r[4], 100 * r[5], ("%.3f" % pv) if pv != "" else ""))


if __name__ == "__main__":
    main()
