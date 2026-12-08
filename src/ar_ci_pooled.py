"""E25: paired bootstrap 95% intervals for the pooled (transfer) comparison (CPU, cached results).

ReTriage and the Adaptive Re-Ranking router are trained on the pooled train splits of --train-ds
(ReTriage: lambda chosen on validation per seed, as ar_replication.retriage; router: the pooled
prediction file, 5 seeds). Per test query: nDCG@10, averaged over seeds for the learned ones.
Differences A minus B are resampled over test queries (10,000 draws); * = interval excludes 0.

Usage: python src/ar_ci_pooled.py --train-ds scifact nfcorpus fiqa msmarco \
           --ds scifact nfcorpus fiqa msmarco arguana quora dbpedia-entity fever \
           --pooled results/ar_router_pooled.jsonl
Python 3.6 compatible.
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ar_replication as A  # noqa: E402
import rl_decider as R  # noqa: E402

PAIRS = [("ReTriage", "Adaptive Re-Ranking"), ("Agreement rule", "Adaptive Re-Ranking"),
         ("ReTriage", "Agreement rule"), ("ReTriage", "Always-MiniLM"), ("ReTriage", "Always-m3"),
         ("Adaptive Re-Ranking", "Always-MiniLM")]


def per_query(test, choose):
    return np.array([q["met"][(lambda c: c[0] if isinstance(c, tuple) else c)(choose(q))]["nDCG@10"]
                     for q in test])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--train-ds", nargs="+", required=True)
    ap.add_argument("--ds", nargs="+", required=True)
    ap.add_argument("--pooled", required=True)
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    ap.add_argument("--draws", type=int, default=10000)
    ap.add_argument("--dump", default="", help="write per-query nDCG@10 of every method to this JSON (for f24)")
    a = ap.parse_args()
    dump = {}
    pooled = [q for d in a.train_ds for q in A.load(d, "train")]
    preds = {}
    for line in open(a.pooled):
        r = json.loads(line)
        preds.setdefault(r["ds"], {}).setdefault(r.get("seed", 0), {})[str(r["id"])] = r["pred"]
    rng = np.random.RandomState(0)
    for ds in a.ds:
        test = A.load(ds, "dev" if ds == "msmarco" else "test")
        A.retriage(pooled, test, a.seeds)   # learns once (cached), then reused per dataset
        decs = [A._TRAINED[(id(pooled), s, "MRR@10")][2] for s in a.seeds]
        S = {"Always-MiniLM": per_query(test, lambda q: "minilm"),
             "Always-m3": per_query(test, lambda q: "bge"),
             "Agreement rule": per_query(test, R.agreement),
             "Adaptive Re-Ranking": np.mean([per_query(test, lambda q, p=p: p[str(q["id"])])
                                             for p in preds[ds].values()], 0),
             "ReTriage": np.mean([per_query(test, d.decide) for d in decs], 0)}
        dump[ds] = dict((k, [float(x) for x in v]) for k, v in S.items())
        print("\n== %s (%d test queries), nDCG@10: %s" % (ds, len(test), ", ".join(
            "%s %.3f" % (k, v.mean()) for k, v in S.items())))
        idx = rng.randint(0, len(test), size=(a.draws, len(test)))
        for x, y in PAIRS:
            d = S[x] - S[y]
            lo, hi = np.percentile(d[idx].mean(1), [2.5, 97.5])
            print("  %-20s - %-20s %+.3f [%+.3f, %+.3f]%s" % (x, y, d.mean(), lo, hi,
                                                            " *" if lo > 0 or hi < 0 else ""), flush=True)
    if a.dump:
        with open(a.dump, "w") as f:
            json.dump(dump, f)


if __name__ == "__main__":
    main()
