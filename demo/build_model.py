"""Train ReTriage once and save its weights, so the demo starts without training.

Same splits, seeds and cost weights as src/compare_deciders.py. Every question in the demo is answered
by a model that did not see it in training or validation.

Run from the repo root (about 30 seconds on a CPU): python demo/build_model.py
"""
import json
import os
import sys

import numpy as np
from sklearn.model_selection import train_test_split

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
import rl_decider as R  # noqa: E402

RES = os.path.join(ROOT, "results")
R.USE_TITLES = True


def main():
    Q = R.load(os.path.join(RES, "rerank_per_query_title_k20_scores.jsonl"),
               os.path.join(RES, "rerank_per_query_title_k20.csv"), 0,
               os.path.join(RES, "titles_popqa_k20.jsonl"))
    strat = np.array([1 if q["wl"] == "WL2" else 0 for q in Q])
    models, held_out = [], {}
    for seed in range(5):
        tr, rest = train_test_split(np.arange(len(Q)), test_size=0.4, random_state=seed, stratify=strat)
        va, te = train_test_split(rest, test_size=0.5, random_state=seed, stratify=strat[rest])
        train, val = [Q[i] for i in tr], [Q[i] for i in va]
        best, by_lambda = None, {}
        for lam in R.LAMBDAS:
            d = R.FallbackDecider(train, lam, "MRR@10", seed)
            v = R.evaluate(val, d.decide, "cascade")["ALL"]["MRR@10"]
            if best is None or v > best[0] + 1e-9:
                best = (v, lam)
            by_lambda[str(lam)] = {
                "gates": [[p.tolist() for p in g.params] for g in (d.g1, d.g2, d.g3)],
                "mu": [m.tolist() for m in d.mu], "sd": [s.tolist() for s in d.sd]}
        models.append({"chosen_lambda": best[1], "by_lambda": by_lambda})
        for i in te:
            held_out.setdefault(str(Q[i]["id"]), seed)
    out = os.path.join(ROOT, "demo", "retriage_weights.json")
    with open(out, "w") as f:
        json.dump({"lambdas": R.LAMBDAS, "models": models, "held_out": held_out}, f)
    print("saved", out, "| held-out questions:", len(held_out),
          "| chosen cost weights:", [m["chosen_lambda"] for m in models])


if __name__ == "__main__":
    main()
