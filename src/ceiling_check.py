"""E10d: how much can ANY decider learn from the score signals?

A full-information model (gradient boosting, 5-fold cross-validation) sees every score signal
after both MiniLM and BGE have run, with no cost, and picks keep / MiniLM / BGE per question.
If even this cannot beat the agreement rule, no decider built on these signals can.

Usage: python src/ceiling_check.py <scores.jsonl> <per-query.csv> [max_questions] [titles.jsonl]
(with a titles file, the title signals of E11 are added to the inputs)
"""
import sys

import numpy as np
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.model_selection import KFold

import rl_decider as R


def main(data, csv_path, limit=0, titles=""):
    R.USE_TITLES = bool(titles)
    Q = R.load(data, csv_path, 0, titles)
    if limit:
        Q = Q[:limit]
    X = np.array([R.feat_gate3(q) for q in Q])
    Y = np.array([[q["met"][s]["MRR@10"] for s in ("keep", "minilm", "bge")] for q in Q])
    pred = np.zeros_like(Y)
    for tr, te in KFold(5, shuffle=True, random_state=0).split(X):
        for j in range(3):
            m = GradientBoostingRegressor(n_estimators=200, max_depth=3, learning_rate=0.05,
                                          subsample=0.8, random_state=0)
            m.fit(X[tr], Y[tr, j] - Y[tr, 1])
            pred[te, j] = m.predict(X[te])
    full = Y[np.arange(len(Y)), pred.argmax(1)].mean()
    agree = np.mean([Y[i, 1] if q["orders"]["minilm"][0] == 0 else Y[i, 2] for i, q in enumerate(Q)])
    print("questions %d | MRR@10: full-information model %.3f | agreement rule %.3f | always BGE %.3f | oracle %.3f"
          % (len(Q), full, agree, Y[:, 2].mean(), Y.max(1).mean()))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 0,
         sys.argv[4] if len(sys.argv) > 4 else "")
