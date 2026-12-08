"""E29: does the question type help ReTriage decide? (PopQA, CPU, saved scores only)

Thesis Figure 6.4 shows that reranking helps some PopQA question types (relations: composer,
director, author) far more than others (country), while ReTriage does not see the type. Here
ReTriage is trained exactly as in the main comparison (compare_deciders.py: titles, fallback,
60/20/20 stratified splits, five seeds, lambda chosen by validation MRR@10), once as it is and once
with the question's relation added to every gate's state as a one-hot vector (relations with fewer
than --min questions grouped as "other"). Both versions are tested on the same test splits.
Reported: MRR@10, reranker ms, share of questions that end in BGE's order, and a paired bootstrap
95% interval of the MRR@10 difference over unique test questions (as bootstrap_ci.py).

Usage: python src/qtype_e29.py
Python 3.6 compatible.
"""
import argparse
import json
import os
import sys
from collections import Counter, defaultdict

import numpy as np
from sklearn.model_selection import train_test_split

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rl_decider as R  # noqa: E402

FULL1 = R.feat_gate1


def train_best(train, val, seed):
    best = None
    for lam in R.LAMBDAS:
        d = R.FallbackDecider(train, lam, "MRR@10", seed)
        v = R.evaluate(val, d.decide, "cascade")["ALL"]["MRR@10"]
        if best is None or v > best[0] + 1e-9:
            best = (v, d, lam)
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="results/rerank_per_query_title_k20_scores.jsonl")
    ap.add_argument("--csv", default="results/rerank_per_query_title_k20.csv")
    ap.add_argument("--titles", default="results/titles_popqa_k20.jsonl")
    ap.add_argument("--gold", default="results/popqa_gold_page_k20.jsonl", help="has the relation (prop) per question")
    ap.add_argument("--min", type=int, default=30)
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    ap.add_argument("--draws", type=int, default=10000)
    ap.add_argument("--out", default="results/e29_qtype_popqa.txt")
    a = ap.parse_args()
    R.USE_TITLES = True
    Q = R.load(a.data, a.csv, 0, a.titles)
    prop = {}
    for line in open(a.gold):
        r = json.loads(line)
        prop[str(r["id"])] = r["prop"]
    size = Counter(prop[str(q["id"])] for q in Q)
    types = sorted(t for t, n in size.items() if n >= a.min) + ["other"]
    onehot = {}
    for q in Q:
        t = prop[str(q["id"])]
        t = t if size[t] >= a.min else "other"
        onehot[str(q["id"])] = [1.0 if t == x else 0.0 for x in types]

    def with_type(q):
        return FULL1(q) + onehot[str(q["id"])]

    strat = np.array([1 if q["wl"] == "WL2" else 0 for q in Q])
    res = defaultdict(list)   # variant -> list of (seed, evaluate output)
    perq = defaultdict(dict)  # variant -> {(seed, id): MRR@10}
    lams = defaultdict(list)
    for seed in a.seeds:
        idx = np.arange(len(Q))
        tr, rest = train_test_split(idx, test_size=0.4, random_state=seed, stratify=strat)
        va, te = train_test_split(rest, test_size=0.5, random_state=seed, stratify=strat[rest])
        train, val, test = [Q[i] for i in tr], [Q[i] for i in va], [Q[i] for i in te]
        for name in ("ReTriage", "ReTriage + question type"):
            R.feat_gate1 = with_type if name.endswith("type") else FULL1
            v, d, lam = train_best(train, val, seed)
            lams[name].append(lam)
            res[name].append(R.evaluate(test, d.decide, "cascade")["ALL"])
            for r in R.per_query(test, d.decide, "cascade"):
                perq[name][(seed, str(r["id"]))] = r["MRR@10"]
        R.feat_gate1 = FULL1
    lines = ["E29 question type as a ReTriage signal | PopQA k = 20, titles + fallback | test splits, seeds %s"
             % a.seeds, "relation types used (>= %d questions): %s" % (a.min, ", ".join(types)), ""]
    lines.append("%-26s %8s %9s %9s %9s  lambdas" % ("variant", "MRR@10", "Hit@10", "ms", "BGE calls"))
    for name in ("ReTriage", "ReTriage + question type"):
        e = res[name]
        lines.append("%-26s %8.3f %9.3f %9.1f %8.0f%%  %s" % (
            name, np.mean([x["MRR@10"] for x in e]), np.mean([x["Hit@10"] for x in e]),
            np.mean([x["ms"] for x in e]), 100 * np.mean([x["bge_calls"] for x in e]),
            "/".join("%g" % l for l in lams[name])))
    # paired bootstrap over unique questions (each seed's test rows weighted by how often its question is drawn)
    keys = sorted(perq["ReTriage"])
    ids = sorted(set(k[1] for k in keys))
    pos = {i: n for n, i in enumerate(ids)}
    diff_sum, cnt = np.zeros(len(ids)), np.zeros(len(ids))
    for k in keys:
        diff_sum[pos[k[1]]] += perq["ReTriage + question type"][k] - perq["ReTriage"][k]
        cnt[pos[k[1]]] += 1
    rng = np.random.RandomState(0)
    boots = []
    for _ in range(a.draws):
        s = rng.randint(0, len(ids), len(ids))
        boots.append(diff_sum[s].sum() / cnt[s].sum())
    lo, hi = np.percentile(boots, [2.5, 97.5])
    d = diff_sum.sum() / cnt.sum()
    lines += ["", "MRR@10, with type minus without: %+.4f [%+.4f, %+.4f]%s  (%d unique test questions)"
              % (d, lo, hi, " *" if lo > 0 or hi < 0 else "", len(ids))]
    open(a.out, "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
