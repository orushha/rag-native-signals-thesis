"""E5: transfer of routers and cascades across datasets.

Train on a source dataset (its 60% train split, lambda/threshold tuned on its 20%
validation split), then apply unchanged to the target dataset's test splits (the same
seeded 60/20/20 splits as E4/E4b, so numbers are comparable with in-domain training).

Methods: lr_score (pre-rerank router), lr_cascade (cascade, with per-passage features),
margin_rule (cascade, threshold tuned on source), agree_rule (no training, for reference).
Operating point: 'max' (best source-validation Hit@1).

Usage
  python3 src/transfer_e5.py --source results/rerank_per_query_title.csv \
      --target results/trivia_rerank_per_query_title.csv --tag popqa_to_trivia
Writes results/e5_transfer_<tag>.txt. Python 3.6 compatible.
"""
import argparse
import os
import sys

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from router_e4 import load, oracle_choice, rr, PerStrategyLR, utility_choice, LAMBDAS  # noqa: E402
from cascade_e4b import cascade_features, evaluate_casc, evaluate_fixed, PCTS  # noqa: E402


def splits(D, seed):
    y = oracle_choice(D["ranks"])
    strat = np.where(D["ranks"].max(axis=1) == 0, 3, y)
    idx = np.arange(len(D["question"]))
    tr, rest = train_test_split(idx, test_size=0.4, random_state=seed, stratify=strat)
    va, te = train_test_split(rest, test_size=0.5, random_state=seed, stratify=strat[rest])
    return tr, va, te


def eval_route(choice, idx, D):
    r = D["ranks"][idx, choice]
    return np.mean(r == 1), rr(r).mean(), D["lat"][idx, choice].mean()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", required=True)
    ap.add_argument("--target", required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    args = ap.parse_args()

    S, T = load(args.source), load(args.target)
    if S["names"] != T["names"]:
        sys.exit("Reranker names differ: %s vs %s" % (S["names"], T["names"]))
    XS, _, posS, marS = cascade_features(args.source, S)
    XT, _, posT, marT = cascade_features(args.target, T)

    res = {}
    for seed in args.seeds:
        s_tr, s_va, _ = splits(S, seed)
        _, _, t_te = splits(T, seed)
        cost = S["lat"][s_tr].mean(axis=0)
        row = {}
        for name, s in [("keep", 0), ("always_cheap", 1), ("always_exp", 2)]:
            e = evaluate_fixed(s, t_te, T)
            row[name] = (e["hit1"], e["mrr"], e["ms"])
        e = evaluate_casc(posT[t_te] != 1, t_te, T)
        row["agree_rule"] = (e["hit1"], e["mrr"], e["ms"])

        # lr_score router trained on source
        m = PerStrategyLR("score").fit(S, s_tr)
        Pva = m.proba(S, s_va)
        lam = max(LAMBDAS, key=lambda l: (round(eval_route(utility_choice(Pva, cost, l), s_va, S)[0], 10),
                                          -eval_route(utility_choice(Pva, cost, l), s_va, S)[2]))
        row["lr_score/max"] = eval_route(utility_choice(m.proba(T, t_te), cost, lam), t_te, T)

        # margin rule tuned on source
        ts = sorted(set([np.percentile(marS[s_tr], p) for p in PCTS] + [np.inf]))
        best_t = max(ts, key=lambda t: (round(evaluate_casc(marS[s_va] < t, s_va, S)["hit1"], 10),
                                        -evaluate_casc(marS[s_va] < t, s_va, S)["ms"]))
        e = evaluate_casc(marT[t_te] < best_t, t_te, T)
        row["margin_rule/max"] = (e["hit1"], e["mrr"], e["ms"])

        # lr cascade trained on source
        sc = StandardScaler().fit(XS[s_tr])
        P = {}
        for s in (1, 2):
            clf = LogisticRegression(C=1.0, max_iter=2000).fit(sc.transform(XS[s_tr]),
                                                               (S["ranks"][s_tr, s] == 1).astype(int))
            P[s] = (clf.predict_proba(sc.transform(XS[s_va]))[:, 1], clf.predict_proba(sc.transform(XT[t_te]))[:, 1])
        extra = S["lat"][s_tr, 2].mean()
        g_va, g_te = P[2][0] - P[1][0], P[2][1] - P[1][1]
        lam = max(LAMBDAS, key=lambda l: (round(evaluate_casc(g_va > l * extra, s_va, S)["hit1"], 10),
                                          -evaluate_casc(g_va > l * extra, s_va, S)["ms"]))
        e = evaluate_casc(g_te > lam * extra, t_te, T)
        row["lr_cascade/max"] = (e["hit1"], e["mrr"], e["ms"])
        res[seed] = row

    lines = ["E5 transfer | train on %s | test on %s | seeds %s" % (args.source, args.target, args.seeds),
             "Target test splits are the same seeded splits as the in-domain runs.", "",
             "%-18s %16s %16s %16s" % ("method", "Hit@1", "MRR", "ms/query")]
    for mth in ["keep", "always_cheap", "always_exp", "agree_rule", "margin_rule/max",
                "lr_score/max", "lr_cascade/max"]:
        v = np.array([res[s][mth] for s in args.seeds])
        lines.append("%-18s %8.4f (%.4f) %8.4f (%.4f) %8.1f (%5.1f)" % (
            mth, v[:, 0].mean(), v[:, 0].std(), v[:, 1].mean(), v[:, 1].std(), v[:, 2].mean(), v[:, 2].std()))
    print("\n".join(lines))
    with open(os.path.join("results", "e5_transfer_%s.txt" % args.tag), "w") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
