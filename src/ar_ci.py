"""Adaptive Re-Ranking replication: paired bootstrap 95% intervals on the test split (CPU).

For each dataset, per test query: nDCG@10 of a strategy, averaged over the 5 seeds where the strategy
is learned (ReTriage at a given lambda, the Adaptive Re-Ranking router). Differences A minus B are
resampled over queries (10,000 draws). Fixed strategies and the agreement rule need no seeds.
Usage: python src/ar_ci.py --ds scifact nfcorpus fiqa --lam scifact=0.2 nfcorpus=0.05 fiqa=0.1
"""
import argparse
import json
import os
import sys

import numpy as np
from sklearn.model_selection import train_test_split

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ar_replication as A  # noqa: E402
import rl_decider as R  # noqa: E402


def per_query(test, choose):
    return np.array([q["met"][(lambda c: c[0] if isinstance(c, tuple) else c)(choose(q))]["nDCG@10"] for q in test])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ds", nargs="+", required=True)
    ap.add_argument("--lam", nargs="+", default=[], help="ds=lambda for ReTriage")
    ap.add_argument("--draws", type=int, default=10000)
    a = ap.parse_args()
    lams = dict(x.split("=") for x in a.lam)
    rng = np.random.RandomState(0)
    for ds in a.ds:
        train, test = A.load(ds, "train"), A.load(ds, "dev" if ds == "msmarco" else "test")
        S = {"No reranking (BM25)": per_query(test, lambda q: "keep"), "Always-MiniLM": per_query(test, lambda q: "minilm"),
             "Always-m3": per_query(test, lambda q: "bge"), "Agreement rule": per_query(test, R.agreement)}
        rp = "results/ar_router_%s.jsonl" % ds
        if os.path.exists(rp):
            preds = {}
            for line in open(rp):
                r = json.loads(line)
                preds.setdefault(r["seed"], {})[str(r["id"])] = r["pred"]
            S["Adaptive Re-Ranking"] = np.mean([per_query(test, lambda q, p=p: p[str(q["id"])]) for p in preds.values()], 0)
        lam = float(lams.get(ds, 0))
        strat = np.array([1 if q["wl"] == "WL2" else 0 for q in train])
        runs = []
        for seed in range(5):
            tr, _ = train_test_split(np.arange(len(train)), test_size=0.2, random_state=seed, stratify=strat)
            dec = R.FallbackDecider([train[i] for i in tr], lam, "MRR@10", seed)
            runs.append(per_query(test, dec.decide))
        S["ReTriage (lambda %g)" % lam] = np.mean(runs, 0)
        rt = "ReTriage (lambda %g)" % lam
        print("\n== %s (%d test queries), nDCG@10 difference ReTriage minus B, 95%% interval" % (ds, len(test)))
        idx = rng.randint(0, len(test), size=(a.draws, len(test)))
        for b in S:
            if b == rt:
                continue
            d = S[rt] - S[b]
            boot = d[idx].mean(1)
            lo, hi = np.percentile(boot, [2.5, 97.5])
            print("%-22s %+.3f [%+.3f, %+.3f]%s" % (b, d.mean(), lo, hi, " *" if lo > 0 or hi < 0 else ""))


if __name__ == "__main__":
    main()
