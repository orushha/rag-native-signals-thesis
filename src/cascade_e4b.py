"""E4b: cascade router. Always run the cheap reranker, then decide whether the
expensive reranker is worth calling, using what the cheap one did.

Why: E4 showed that features available before any reranker runs (retriever
scores, question text) do no better than mixing always-cheap and always-expensive.
A cascade can also look at the cheap reranker's output.

Per question the cascade pays the cheap reranker's time, then either
  - stops and uses the cheap reranker's order, or
  - calls the expensive reranker and uses its order (pays both times).

Methods (same splits and protocol as E4: tuned on train/validation, scored once on test)
  agree_rule    call expensive only if the cheap reranker's top-1 differs from the
                retriever's top-1 (no tuning)
  margin_rule   call expensive only if the cheap reranker's top-1 vs top-2 score
                margin is below t (t tuned on validation)
  lr_cascade    logistic regression P(rank 1) for "cheap order" and "expensive order"
                from retriever + cheap-reranker features; call expensive when
                P_exp - P_cheap > lambda * extra_cost (lambda tuned on validation)
  oracle_casc   call expensive only when it gets rank 1 and the cheap order does not
                (upper bound for this cascade)

Features after the cheap reranker: s1, gap12, gap15, score_std (retriever),
agree (cheap top-1 == retriever top-1), top1pos_cheap, margin_cheap, and, if the
*_scores.jsonl file exists next to the CSV: the cheap reranker's score std, the gap
between its top score and its score for the retriever's top passage, and Kendall tau
between retriever order and cheap order.

Usage
  python3 src/cascade_e4b.py results/rerank_per_query_title.csv --tag title
Writes results/e4b_cascade_<tag>.txt and .csv. Python 3.6 compatible.
"""
import argparse
import csv
import json
import os
import sys

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from router_e4 import load, oracle_choice, rr, paired_ci, pick  # noqa: E402

LAMBDAS = [0.0] + list(np.logspace(-5, -1, 25))
PCTS = list(range(0, 101, 5))


def kendall_tau(order_a, order_b):
    """Kendall tau between two rankings of the same items (no ties)."""
    pos_b = {item: i for i, item in enumerate(order_b)}
    seq = [pos_b[x] for x in order_a]
    n = len(seq)
    conc = disc = 0
    for i in range(n):
        for j in range(i + 1, n):
            if seq[i] < seq[j]:
                conc += 1
            else:
                disc += 1
    return (conc - disc) / float(max(conc + disc, 1))


def cascade_features(path, D):
    with open(path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    cheap, exp = D["names"][1], D["names"][2]
    need = ["top1pos_" + cheap, "margin_" + cheap]
    if any(k not in rows[0] for k in need):
        sys.exit("CSV lacks %s. Re-run rerank_eval.py (commit ea33a65 or later)." % need)
    top1pos = np.array([int(r["top1pos_" + cheap]) for r in rows])
    margin = np.array([float(r["margin_" + cheap]) for r in rows])
    cols = [D["X_score"], (top1pos == 1).astype(float)[:, None],
            top1pos[:, None].astype(float), margin[:, None]]
    names = ["s1", "gap12", "gap15", "score_std", "agree", "top1pos_cheap", "margin_cheap"]

    sp = os.path.splitext(path)[0] + "_scores.jsonl"
    if os.path.exists(sp):
        by_id = {}
        with open(sp, encoding="utf-8") as f:
            for line in f:
                rec = json.loads(line)
                by_id[str(rec["id"])] = rec
        extra = []
        for r in rows:
            rec = by_id[str(r["id"])]
            s = np.array(rec["scores_" + cheap], dtype=float)
            order = list(np.argsort(-s, kind="stable"))
            extra.append([s.std(), s.max() - s[0], kendall_tau(list(range(len(s))), order)])
        cols.append(np.array(extra))
        names += ["cheap_score_std", "cheap_max_minus_r1", "tau_retriever_cheap"]
        print("Using per-passage scores from", sp)
    else:
        print("No scores file at %s; using CSV features only." % sp)
    return np.hstack(cols), names, top1pos, margin


def add_extra(csv_path, extra_path, X, names):
    """Append columns from an id-keyed CSV, in the row order of csv_path."""
    with open(csv_path, encoding="utf-8") as f:
        ids = [r["id"] for r in csv.DictReader(f)]
    with open(extra_path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    cols = [c for c in rows[0] if c != "id"]
    by_id = dict((str(r["id"]), r) for r in rows)
    missing = [i for i in ids if str(i) not in by_id]
    if missing:
        sys.exit("%d ids missing from %s (e.g. %s)" % (len(missing), extra_path, missing[:3]))
    E = np.array([[float(by_id[str(i)][c]) for c in cols] for i in ids])
    print("Extra features from %s: %s" % (extra_path, ", ".join(cols)))
    return np.hstack([X, E]), names + cols


def evaluate_casc(call_exp, idx, D):
    """call_exp: bool per question in idx. Cheap is always paid."""
    r = np.where(call_exp, D["ranks"][idx, 2], D["ranks"][idx, 1])
    ms = D["lat"][idx, 1] + np.where(call_exp, D["lat"][idx, 2], 0.0)
    return {"hit1": np.mean(r == 1), "hit5": np.mean((r >= 1) & (r <= 5)),
            "mrr": rr(r).mean(), "ms": ms.mean(), "pct_exp": np.mean(call_exp),
            "hit1_vec": (r == 1).astype(float)}


def evaluate_fixed(s, idx, D):
    r = D["ranks"][idx, s]
    return {"hit1": np.mean(r == 1), "hit5": np.mean((r >= 1) & (r <= 5)),
            "mrr": rr(r).mean(), "ms": D["lat"][idx, s].mean(),
            "pct_exp": 1.0 if s == 2 else 0.0, "hit1_vec": (r == 1).astype(float)}


def run_seed(D, X, top1pos, margin, seed):
    n = len(D["question"])
    y_or = oracle_choice(D["ranks"])
    strat = np.where(D["ranks"].max(axis=1) == 0, 3, y_or)
    idx = np.arange(n)
    tr, rest = train_test_split(idx, test_size=0.4, random_state=seed, stratify=strat)
    va, te = train_test_split(rest, test_size=0.5, random_state=seed, stratify=strat[rest])
    extra_cost = D["lat"][tr, 2].mean()

    out = {}
    out["keep"] = (evaluate_fixed(0, te, D), "-")
    out["always_cheap"] = (evaluate_fixed(1, te, D), "-")
    out["always_exp"] = (evaluate_fixed(2, te, D), "-")
    target = max(evaluate_fixed(s, va, D)["hit1"] for s in range(3))

    out["agree_rule"] = (evaluate_casc(top1pos[te] != 1, te, D), "no tuning")

    ts = sorted(set([np.percentile(margin[tr], p) for p in PCTS] + [np.inf]))
    pts = [(t, evaluate_casc(margin[va] < t, va, D)["hit1"],
            evaluate_casc(margin[va] < t, va, D)["ms"]) for t in ts]
    best, match = pick(pts, target)
    out["margin_rule/max"] = (evaluate_casc(margin[te] < best[0], te, D), "t=%.4g" % best[0])
    out["margin_rule/match"] = ((evaluate_casc(margin[te] < match[0], te, D), "t=%.4g" % match[0])
                                if match else (None, "n/a"))

    sc = StandardScaler().fit(X[tr])
    Xtr, Xva, Xte = sc.transform(X[tr]), sc.transform(X[va]), sc.transform(X[te])
    P = {}
    for s in (1, 2):
        m = LogisticRegression(C=1.0, max_iter=2000).fit(Xtr, (D["ranks"][tr, s] == 1).astype(int))
        P[s] = (m.predict_proba(Xva)[:, 1], m.predict_proba(Xte)[:, 1])
    gain_va, gain_te = P[2][0] - P[1][0], P[2][1] - P[1][1]
    pts = []
    for lam in LAMBDAS:
        e = evaluate_casc(gain_va > lam * extra_cost, va, D)
        pts.append((lam, e["hit1"], e["ms"]))
    best, match = pick(pts, target)
    out["lr_cascade/max"] = (evaluate_casc(gain_te > best[0] * extra_cost, te, D), "lambda=%.2g" % best[0])
    out["lr_cascade/match"] = ((evaluate_casc(gain_te > match[0] * extra_cost, te, D),
                                "lambda=%.2g" % match[0]) if match else (None, "n/a"))

    rc, re_ = D["ranks"][te, 1], D["ranks"][te, 2]
    out["oracle_casc"] = (evaluate_casc((re_ == 1) & (rc != 1), te, D), "upper bound")
    return out, (len(tr), len(va), len(te))


ORDER = ["keep", "always_cheap", "always_exp", "agree_rule", "margin_rule/max",
         "margin_rule/match", "lr_cascade/max", "lr_cascade/match", "oracle_casc"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--tag", default="run")
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    ap.add_argument("--outdir", default="results")
    ap.add_argument("--extra", default=None, help="CSV with id + extra feature columns (e.g. title_features.py)")
    args = ap.parse_args()

    D = load(args.csv)
    X, feat_names, top1pos, margin = cascade_features(args.csv, D)
    if args.extra:
        X, feat_names = add_extra(args.csv, args.extra, X, feat_names)
    lines = []

    def say(s=""):
        print(s)
        lines.append(s)

    say("E4b cascade | file: %s | questions: %d" % (args.csv, len(D["question"])))
    say("Cheap: %s (always run) | expensive: %s (called on demand)" % (D["names"][1], D["names"][2]))
    say("Features: " + ", ".join(feat_names))
    say("Cheap reranker keeps the retriever's top-1 on %.1f%% of questions" % (100 * np.mean(top1pos == 1)))
    say("")

    per_seed, csv_rows = {}, []
    for seed in args.seeds:
        res, sizes = run_seed(D, X, top1pos, margin, seed)
        per_seed[seed] = res
        if seed == args.seeds[0]:
            say("Main table: seed %d (train %d, val %d, test %d). Test set, scored once." % ((seed,) + sizes))
            say("%-18s %7s %7s %7s %9s %8s  %s" % ("method", "Hit@1", "Hit@5", "MRR", "ms/query", "%exp", "setting"))
            for m in ORDER:
                e, setting = res[m]
                if e is None:
                    say("%-18s %7s" % (m, "n/a"))
                    continue
                say("%-18s %7.4f %7.4f %7.4f %9.1f %7.1f%%  %s" % (
                    m, e["hit1"], e["hit5"], e["mrr"], e["ms"], 100 * e["pct_exp"], setting))
            say("")
            ref = res["always_exp"][0]["hit1_vec"]
            say("Paired bootstrap vs always_exp, Hit@1, seed %d test set:" % seed)
            for m in ORDER:
                e, _ = res[m]
                if e is None or m == "always_exp":
                    continue
                d, lo, hi = paired_ci(e["hit1_vec"], ref)
                say("  %-18s %+.4f  [%+.4f, %+.4f]" % (m, d, lo, hi))
            say("")
        for m in ORDER:
            e, setting = res[m]
            if e is not None:
                csv_rows.append([seed, m, "%.4f" % e["hit1"], "%.4f" % e["hit5"], "%.4f" % e["mrr"],
                                 "%.2f" % e["ms"], "%.4f" % e["pct_exp"], setting])

    say("Over seeds %s: mean (sd) on each seed's test set" % args.seeds)
    say("%-18s %16s %16s %16s %10s %3s" % ("method", "Hit@1", "MRR", "ms/query", "%exp", "n"))
    for m in ORDER:
        es = [per_seed[s][m][0] for s in args.seeds if per_seed[s][m][0] is not None]
        if not es:
            say("%-18s %16s" % (m, "n/a"))
            continue
        h = np.array([e["hit1"] for e in es]); r = np.array([e["mrr"] for e in es])
        t = np.array([e["ms"] for e in es]); p = np.array([e["pct_exp"] for e in es])
        say("%-18s %8.4f (%.4f) %8.4f (%.4f) %8.1f (%5.1f) %9.1f%% %3d" % (
            m, h.mean(), h.std(), r.mean(), r.std(), t.mean(), t.std(), 100 * p.mean(), len(es)))
    say("")
    say("Cascade ms/query = cheap time on every question + expensive time when called.")

    if not os.path.isdir(args.outdir):
        os.makedirs(args.outdir)
    with open(os.path.join(args.outdir, "e4b_cascade_%s.txt" % args.tag), "w") as f:
        f.write("\n".join(lines) + "\n")
    with open(os.path.join(args.outdir, "e4b_cascade_%s.csv" % args.tag), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["seed", "method", "hit1", "hit5", "mrr", "ms", "pct_exp", "setting"])
        w.writerows(csv_rows)


if __name__ == "__main__":
    main()
