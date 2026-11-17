"""E4: first held-out router experiment (rerank-or-proceed).

Per question, choose one strategy: keep (retriever order), the cheap reranker,
or the expensive reranker. Every method is tuned on train/validation only and
scored once on test.

Methods
  fixed      keep, always cheap, always expensive
  oracle     best strategy per question with answers known (upper bound)
  gap_rule   gap12 >= t_hi -> keep; t_lo <= gap12 < t_hi -> cheap; gap12 < t_lo -> expensive
  lr_score   logistic regression on retriever score features (s1, gap12, gap15, score_std)
  lr_query   logistic regression on the question text only (TF-IDF words + char n-grams)
             = query-only router baseline (no retrieval signal)

Learned routers (lr_*) predict, for each strategy s, P(s puts a relevant passage at
rank 1 | x) with one binary model per strategy, then choose
    argmax_s  P_s(x) - lambda * cost_s       (cost_s = mean ms/query on train)
lambda = 0 maximises predicted quality; larger lambda trades quality for cost.

Two operating points per tuned method, both picked on validation only:
  max    the setting with the highest validation Hit@1 (ties: lower cost)
  match  the cheapest setting whose validation Hit@1 is at least that of the
         best fixed strategy on validation (if none, reported as n/a)

Splits: 60/20/20, stratified by oracle label, several seeds. Seed 0 is the main
table; the summary over seeds shows how stable the result is.

Usage
  python3 src/router_e4.py results/rerank_per_query_title.csv --tag title
Writes results/e4_router_<tag>.txt (printed report) and results/e4_router_<tag>.csv.
Python 3.6 compatible (HPC: numpy 1.19, scikit-learn 0.24).
"""
import argparse
import csv
import os
import sys

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_union
from sklearn.preprocessing import StandardScaler

SCORE_FEATS = ["s1", "gap12", "gap15", "score_std"]
PCTS = list(range(0, 101, 5))
LAMBDAS = [0.0] + list(np.logspace(-5, -1, 25))


# ---------------------------------------------------------------- data
def load(path, cheap=None, expensive=None):
    with open(path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    models = [c[len("rank_"):] for c in rows[0] if c.startswith("rank_")]
    if len(models) != 2:
        sys.exit("Expected exactly 2 rerankers in %s, found %s" % (path, models))
    lat = {m: np.array([float(r["lat_" + m]) for r in rows]) for m in models}
    if cheap is None:
        cheap, expensive = sorted(models, key=lambda m: lat[m].mean())
    D = {
        "question": [r["question"] for r in rows],
        "ranks": np.stack([np.array([int(float(r["init_rank"])) for r in rows]),
                           np.array([int(float(r["rank_" + cheap])) for r in rows]),
                           np.array([int(float(r["rank_" + expensive])) for r in rows])], axis=1),
        "lat": np.stack([np.zeros(len(rows)), lat[cheap], lat[expensive]], axis=1),
        "X_score": np.array([[float(r[k]) for k in SCORE_FEATS] for r in rows]),
        "names": ["keep", cheap, expensive],
    }
    return D


def rr(r):
    return np.where(r > 0, 1.0 / np.maximum(r, 1), 0.0)


def oracle_choice(ranks):
    """Cheapest strategy with the best reciprocal rank (all-miss -> keep)."""
    rrs = rr(ranks)
    best = rrs.max(axis=1, keepdims=True)
    return np.argmax(rrs >= best - 1e-12, axis=1)  # first = cheapest


def evaluate(choice, idx, D):
    r = D["ranks"][idx, choice]
    ms = D["lat"][idx, choice]
    return {"hit1": np.mean(r == 1), "hit5": np.mean((r >= 1) & (r <= 5)),
            "mrr": rr(r).mean(), "ms": ms.mean(),
            "pct_cheap": np.mean(choice == 1), "pct_exp": np.mean(choice == 2),
            "hit1_vec": (r == 1).astype(float)}


# ---------------------------------------------------------------- methods
def gap_rule_choices(gap, t_lo, t_hi):
    c = np.zeros(len(gap), dtype=int)
    c[gap < t_hi] = 1
    c[gap < t_lo] = 2
    return c


def gap_rule_grid(gap_train):
    ts = sorted(set([-np.inf] + [np.percentile(gap_train, p) for p in PCTS[1:-1]] + [np.inf]))
    return [(lo, hi) for i, lo in enumerate(ts) for hi in ts[i:]]


class PerStrategyLR(object):
    """One binary logistic regression per strategy: P(rank 1 | x)."""

    def __init__(self, kind):
        self.kind = kind

    def _features(self, D, idx, fit):
        if self.kind == "score":
            X = D["X_score"][idx]
            if fit:
                self.scaler = StandardScaler().fit(X)
            return self.scaler.transform(X)
        texts = [D["question"][i] for i in idx]
        if fit:
            self.vec = make_union(
                TfidfVectorizer(lowercase=True, ngram_range=(1, 2), min_df=2),
                TfidfVectorizer(lowercase=True, analyzer="char_wb", ngram_range=(3, 5), min_df=2))
            return self.vec.fit_transform(texts)
        return self.vec.transform(texts)

    def fit(self, D, idx, C=1.0):
        X = self._features(D, idx, fit=True)
        self.models = []
        for s in range(3):
            y = (D["ranks"][idx, s] == 1).astype(int)
            if y.min() == y.max():  # degenerate; constant predictor
                self.models.append(float(y[0]))
                continue
            m = LogisticRegression(C=C, max_iter=2000)
            m.fit(X, y)
            self.models.append(m)
        return self

    def proba(self, D, idx):
        X = self._features(D, idx, fit=False)
        cols = []
        for m in self.models:
            if isinstance(m, float):
                cols.append(np.full(len(idx), m))
            else:
                cols.append(m.predict_proba(X)[:, 1])
        return np.stack(cols, axis=1)


def utility_choice(P, cost, lam):
    return np.argmax(P - lam * cost[None, :], axis=1)


def pick(points, target):
    """points: list of (setting, hit1, ms). Return (max_point, match_point or None)."""
    best = max(points, key=lambda p: (round(p[1], 10), -p[2]))
    ok = [p for p in points if p[1] >= target - 1e-12]
    match = min(ok, key=lambda p: (p[2], -p[1])) if ok else None
    return best, match


# ---------------------------------------------------------------- one seed
def run_seed(D, seed, C_score=1.0, C_query=1.0):
    n = len(D["question"])
    y_or = oracle_choice(D["ranks"])
    strat = np.where(D["ranks"].max(axis=1) == 0, 3, y_or)  # 3 = nothing in top-k
    idx = np.arange(n)
    tr, rest = train_test_split(idx, test_size=0.4, random_state=seed, stratify=strat)
    va, te = train_test_split(rest, test_size=0.5, random_state=seed, stratify=strat[rest])
    cost = D["lat"][tr].mean(axis=0)

    out = {}
    for s, name in enumerate(["keep", "always_cheap", "always_exp"]):
        out[name] = (evaluate(np.full(len(te), s), te, D), "-")
    out["oracle"] = (evaluate(y_or[te], te, D), "-")

    fixed_val = [evaluate(np.full(len(va), s), va, D)["hit1"] for s in range(3)]
    target = max(fixed_val)

    # gap rule
    g_tr, g_va, g_te = D["X_score"][tr, 1], D["X_score"][va, 1], D["X_score"][te, 1]
    pts = []
    for lo, hi in gap_rule_grid(g_tr):
        e = evaluate(gap_rule_choices(g_va, lo, hi), va, D)
        pts.append(((lo, hi), e["hit1"], e["ms"]))
    best, match = pick(pts, target)
    out["gap_rule/max"] = (evaluate(gap_rule_choices(g_te, *best[0]), te, D),
                           "t_lo=%.4f t_hi=%.4f" % best[0])
    out["gap_rule/match"] = ((evaluate(gap_rule_choices(g_te, *match[0]), te, D),
                              "t_lo=%.4f t_hi=%.4f" % match[0]) if match else (None, "n/a"))

    # learned routers
    for name, kind, C in [("lr_score", "score", C_score), ("lr_query", "query", C_query)]:
        model = PerStrategyLR(kind).fit(D, tr, C=C)
        P_va, P_te = model.proba(D, va), model.proba(D, te)
        pts = []
        for lam in LAMBDAS:
            e = evaluate(utility_choice(P_va, cost, lam), va, D)
            pts.append((lam, e["hit1"], e["ms"]))
        best, match = pick(pts, target)
        out[name + "/max"] = (evaluate(utility_choice(P_te, cost, best[0]), te, D),
                              "lambda=%.2g" % best[0])
        out[name + "/match"] = ((evaluate(utility_choice(P_te, cost, match[0]), te, D),
                                 "lambda=%.2g" % match[0]) if match else (None, "n/a"))
    return out, (len(tr), len(va), len(te)), target


def paired_ci(a, b, n_boot=2000, seed=0):
    rng = np.random.RandomState(seed)
    d = a - b
    idx = rng.randint(0, len(d), size=(n_boot, len(d)))
    m = d[idx].mean(axis=1)
    return d.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5)


# ---------------------------------------------------------------- main
ORDER = ["keep", "always_cheap", "always_exp", "gap_rule/max", "gap_rule/match",
         "lr_score/max", "lr_score/match", "lr_query/max", "lr_query/match", "oracle"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--tag", default="run")
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    ap.add_argument("--outdir", default="results")
    ap.add_argument("--extra", default=None, help="CSV with id + extra feature columns for lr_score")
    args = ap.parse_args()

    D = load(args.csv)
    if args.extra:
        with open(args.csv, encoding="utf-8") as f:
            ids = [r["id"] for r in csv.DictReader(f)]
        with open(args.extra, encoding="utf-8") as f:
            ex = list(csv.DictReader(f))
        cols = [c for c in ex[0] if c != "id"]
        by_id = dict((str(r["id"]), r) for r in ex)
        E = np.array([[float(by_id[str(i)][c]) for c in cols] for i in ids])
        D["X_score"] = np.hstack([D["X_score"], E])
        print("Extra lr_score features: " + ", ".join(cols))
    lines = []

    def say(s=""):
        print(s)
        lines.append(s)

    say("E4 router | file: %s | questions: %d" % (args.csv, len(D["question"])))
    say("Strategies: keep < %s (cheap) < %s (expensive)" % (D["names"][1], D["names"][2]))
    say("Split 60/20/20 stratified by oracle label; seeds: %s" % args.seeds)
    say("")

    per_seed = {}
    csv_rows = []
    for seed in args.seeds:
        res, sizes, target = run_seed(D, seed)
        per_seed[seed] = res
        if seed == args.seeds[0]:
            say("Main table: seed %d (train %d, val %d, test %d). Test set, scored once." % ((seed,) + sizes))
            say("Best fixed Hit@1 on validation (the 'match' target): %.4f" % target)
            say("%-16s %7s %7s %7s %9s %8s %8s  %s" % (
                "method", "Hit@1", "Hit@5", "MRR", "ms/query", "%cheap", "%exp", "setting"))
            for m in ORDER:
                e, setting = res[m]
                if e is None:
                    say("%-16s %7s" % (m, "n/a"))
                    continue
                say("%-16s %7.4f %7.4f %7.4f %9.1f %7.1f%% %7.1f%%  %s" % (
                    m, e["hit1"], e["hit5"], e["mrr"], e["ms"],
                    100 * e["pct_cheap"], 100 * e["pct_exp"], setting))
            say("")
            say("Paired bootstrap, Hit@1 on the seed-%d test set (2000 resamples):" % seed)
            ref = res["always_exp"][0]["hit1_vec"]
            for m in ORDER:
                e, _ = res[m]
                if e is None or m == "always_exp":
                    continue
                d, lo, hi = paired_ci(e["hit1_vec"], ref)
                say("  %-16s minus always_exp: %+.4f  [%+.4f, %+.4f]" % (m, d, lo, hi))
            say("")
        for m in ORDER:
            e, setting = res[m]
            if e is None:
                continue
            csv_rows.append([seed, m, "%.4f" % e["hit1"], "%.4f" % e["hit5"], "%.4f" % e["mrr"],
                             "%.2f" % e["ms"], "%.4f" % e["pct_cheap"], "%.4f" % e["pct_exp"], setting])

    say("Over seeds %s: mean (sd) on each seed's test set" % args.seeds)
    say("%-16s %16s %16s %16s %4s" % ("method", "Hit@1", "MRR", "ms/query", "n"))
    for m in ORDER:
        es = [per_seed[s][m][0] for s in args.seeds if per_seed[s][m][0] is not None]
        if not es:
            say("%-16s %16s" % (m, "n/a"))
            continue
        h = np.array([e["hit1"] for e in es])
        r = np.array([e["mrr"] for e in es])
        t = np.array([e["ms"] for e in es])
        say("%-16s %8.4f (%.4f) %8.4f (%.4f) %8.1f (%5.1f) %4d" % (
            m, h.mean(), h.std(), r.mean(), r.std(), t.mean(), t.std(), len(es)))
    say("")
    say("Notes: 'max' = best validation Hit@1; 'match' = cheapest setting reaching the best")
    say("fixed strategy's validation Hit@1. Oracle is an upper bound (answers known).")
    say("Router overhead (features, LR) is not included in ms/query; it is negligible next to")
    say("a cross-encoder call but should be measured before final reporting.")

    if not os.path.isdir(args.outdir):
        os.makedirs(args.outdir)
    with open(os.path.join(args.outdir, "e4_router_%s.txt" % args.tag), "w") as f:
        f.write("\n".join(lines) + "\n")
    with open(os.path.join(args.outdir, "e4_router_%s.csv" % args.tag), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["seed", "method", "hit1", "hit5", "mrr", "ms", "pct_cheap", "pct_exp", "setting"])
        w.writerows(csv_rows)


if __name__ == "__main__":
    main()
