"""Adaptive Re-Ranking replication: ReTriage cost-quality curve (one point per lambda, mean of 5 seeds, test split).
Usage: python src/ar_curve.py scifact nfcorpus fiqa msmarco  (writes to stdout)"""
import sys, numpy as np
sys.path.insert(0, "src")
import ar_replication as A, rl_decider as R
from sklearn.model_selection import train_test_split
for ds in sys.argv[1:]:
    train = A.load(ds, "train"); test = A.load(ds, "dev" if ds == "msmarco" else "test")
    strat = np.array([1 if q["wl"] == "WL2" else 0 for q in train])
    res = {l: [] for l in R.LAMBDAS}
    for seed in range(5):
        tr, va = train_test_split(np.arange(len(train)), test_size=0.2, random_state=seed, stratify=strat)
        tq = [train[i] for i in tr]
        for lam in R.LAMBDAS:
            dec = R.FallbackDecider(tq, lam, "MRR@10", seed)
            res[lam].append(A.summarise(test, dec.decide, "cascade"))
    for lam in R.LAMBDAS:
        m = np.mean(res[lam], axis=0)
        print("%s lambda %-5g nDCG@10 %.3f MRR@10 %.3f ms %.1f MiniLM %.0f%% m3 %.0f%%" % (ds, lam, m[0], m[1], m[2], 100*m[4], 100*m[5]), flush=True)
