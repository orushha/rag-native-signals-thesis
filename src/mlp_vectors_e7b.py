"""E7 part 2, step 2: routers and cascades that also see Contriever vectors.

Per question, besides the scalar features of E4/E4b, the model gets
  - 6 cosines: question vs passage 1, 2, 3, and passage 1 vs 2, 1 vs 3, 2 vs 3
  - a 32-dimensional PCA of [q, p1, p2, p3, q * p1], fitted on the training split only
Models: logistic regression and an MLP (64, 32). Same splits, seeds, cost model and
operating points as E4 (pre-rerank router: keep / cheap / expensive) and E4b (cascade:
cheap always, expensive on demand).

Usage
  python3 src/mlp_vectors_e7b.py results/rerank_per_query_title.csv results/emb_popqa.npz --tag title
Writes results/e7b_vectors_<tag>.txt.
"""
import argparse
import os
import sys

import numpy as np
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from router_e4 import load, evaluate, utility_choice, pick, LAMBDAS  # noqa: E402
from cascade_e4b import cascade_features, evaluate_casc, evaluate_fixed  # noqa: E402
from transfer_e5 import splits  # noqa: E402


def unit(x):
    return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-9)


def vector_parts(csv_path, npz_path):
    import csv
    ids = [r["id"] for r in csv.DictReader(open(csv_path, encoding="utf-8"))]
    z = np.load(npz_path)
    pos = {str(i): k for k, i in enumerate(z["ids"])}
    missing = [i for i in ids if str(i) not in pos]
    if missing:
        sys.exit("%d ids missing from %s" % (len(missing), npz_path))
    idx = np.array([pos[str(i)] for i in ids])
    q, p = z["q"][idx], z["p"][idx]
    qu, pu = unit(q), unit(p)
    cos = np.stack([(qu * pu[:, 0]).sum(1), (qu * pu[:, 1]).sum(1), (qu * pu[:, 2]).sum(1),
                    (pu[:, 0] * pu[:, 1]).sum(1), (pu[:, 0] * pu[:, 2]).sum(1),
                    (pu[:, 1] * pu[:, 2]).sum(1)], axis=1)
    raw = np.hstack([q, p[:, 0], p[:, 1], p[:, 2], q * p[:, 0]])
    return cos, raw


def make(kind, seed):
    if kind == "lr":
        return LogisticRegression(C=0.5, max_iter=3000)
    return MLPClassifier(hidden_layer_sizes=(64, 32), alpha=1e-2, early_stopping=True,
                         max_iter=1000, random_state=seed)


def features(base, cos, raw, tr, seed):
    pca = PCA(n_components=32, random_state=seed).fit(StandardScaler().fit_transform(raw[tr]))
    sc_raw = StandardScaler().fit(raw[tr])
    X = np.hstack([base, cos, pca.transform(sc_raw.transform(raw))])
    return StandardScaler().fit(X[tr]).transform(X)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("npz")
    ap.add_argument("--tag", default="run")
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    args = ap.parse_args()

    D = load(args.csv)
    Xc, _, pos, _ = cascade_features(args.csv, D)
    cos, raw = vector_parts(args.csv, args.npz)
    rows = {}
    for seed in args.seeds:
        tr, va, te = splits(D, seed)
        cost = D["lat"][tr].mean(axis=0)
        target = max(evaluate_fixed(s, va, D)["hit1"] for s in range(3))
        r = {"always_cheap": evaluate_fixed(1, te, D), "always_exp": evaluate_fixed(2, te, D),
             "agree_rule": evaluate_casc(pos[te] != 1, te, D)}
        Xr = features(D["X_score"], cos, raw, tr, seed)   # pre-rerank: retriever + vectors
        Xk = features(Xc, cos, raw, tr, seed)             # cascade: + cheap-reranker features
        for kind in ("lr", "mlp"):
            # pre-rerank router over keep / cheap / expensive
            P = []
            for s in range(3):
                y = (D["ranks"][tr, s] == 1).astype(int)
                m = make(kind, seed).fit(Xr[tr], y)
                P.append(m.predict_proba(Xr)[:, 1])
            P = np.stack(P, axis=1)
            pts = [(l, evaluate(utility_choice(P[va], cost, l), va, D)["hit1"],
                    evaluate(utility_choice(P[va], cost, l), va, D)["ms"]) for l in LAMBDAS]
            best, _ = pick(pts, target)
            r["router_vec_%s" % kind] = evaluate(utility_choice(P[te], cost, best[0]), te, D)
            # cascade: call expensive when predicted gain is worth its time
            G = []
            for s in (1, 2):
                m = make(kind, seed).fit(Xk[tr], (D["ranks"][tr, s] == 1).astype(int))
                G.append(m.predict_proba(Xk)[:, 1])
            gain = G[1] - G[0]
            extra = D["lat"][tr, 2].mean()
            pts = [(l, evaluate_casc(gain[va] > l * extra, va, D)["hit1"],
                    evaluate_casc(gain[va] > l * extra, va, D)["ms"]) for l in LAMBDAS]
            best, _ = pick(pts, target)
            r["cascade_vec_%s" % kind] = evaluate_casc(gain[te] > best[0] * extra, te, D)
        rows[seed] = r

    order = ["always_cheap", "always_exp", "agree_rule", "router_vec_lr", "router_vec_mlp",
             "cascade_vec_lr", "cascade_vec_mlp"]
    lines = ["E7b vectors | %s | %s | seeds %s" % (args.csv, args.npz, args.seeds),
             "Operating point: best validation Hit@1 ('max').", "",
             "%-18s %16s %16s %16s" % ("method", "Hit@1", "MRR", "ms/query")]
    for m in order:
        h = np.array([rows[s][m]["hit1"] for s in args.seeds])
        q = np.array([rows[s][m]["mrr"] for s in args.seeds])
        t = np.array([rows[s][m]["ms"] for s in args.seeds])
        lines.append("%-18s %8.4f (%.4f) %8.4f (%.4f) %8.1f (%5.1f)" % (
            m, h.mean(), h.std(), q.mean(), q.std(), t.mean(), t.std()))
    print("\n".join(lines))
    with open(os.path.join("results", "e7b_vectors_%s.txt" % args.tag), "w") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
