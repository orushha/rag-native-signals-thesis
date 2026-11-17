"""E2e: effect of candidate depth k (how many retrieved passages are reranked).

A cross-encoder scores each (question, passage) pair independently, so one run that
scores the top 20 gives the result of reranking the top k for every k <= 20: sort the
first k passages by their reranker scores.

For each k reports Hit@1, Hit@5, MRR for keep / cheap / expensive, the oracle, and the
agreement cascade (always cheap; call expensive if cheap top-1 != retriever top-1).

Latency per k is ESTIMATED as measured time at k=20 times k/20 (cross-encoder cost
grows about linearly with the number of pairs); flag it as an estimate when reporting.

Usage
  python3 src/depth_analysis.py results/rerank_per_query_title_k20.csv
Reads the matching *_scores.jsonl. Writes results/e2e_depth_<name>.txt. Python 3.6 compatible.
"""
import csv
import json
import os
import sys

import numpy as np


def first_rel_rank(order, relevant):
    for p, j in enumerate(order):
        if relevant[j]:
            return p + 1
    return 0


def main():
    path = sys.argv[1]
    ks = [int(x) for x in sys.argv[2:]] or [1, 3, 5, 10, 15, 20]
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    models = [c[len("rank_"):] for c in rows[0] if c.startswith("rank_")]
    lat = {m: np.array([float(r["lat_" + m]) for r in rows]) for m in models}
    cheap, exp = sorted(models, key=lambda m: lat[m].mean())
    sp = os.path.splitext(path)[0] + "_scores.jsonl"
    S = [json.loads(l) for l in open(sp, encoding="utf-8")]
    kmax = max(len(s["relevant"]) for s in S)

    lines = []

    def say(x=""):
        print(x)
        lines.append(x)

    say("E2e depth | %s | questions %d | max passages %d" % (path, len(S), kmax))
    say("cheap = %s, expensive = %s. ms/query at k is estimated as time at k=%d x k/%d." % (cheap, exp, kmax, kmax))
    say("")
    say("%3s %-10s %7s %7s %7s %9s" % ("k", "strategy", "Hit@1", "Hit@5", "MRR", "ms (est)"))
    for k in ks:
        R = {"keep": [], "cheap": [], "exp": [], "cascade": [], "oracle": []}
        ms_casc = []
        for s in S:
            rel = s["relevant"][:k]
            n = len(rel)
            keep_order = list(range(n))
            orders = {"keep": keep_order}
            for name, m in [("cheap", cheap), ("exp", exp)]:
                sc = np.array(s["scores_" + m][:n], dtype=float)
                orders[name] = list(np.argsort(-sc, kind="stable"))
            rk = {name: first_rel_rank(o, rel) for name, o in orders.items()}
            agree = orders["cheap"][0] == 0
            for name in ("keep", "cheap", "exp"):
                R[name].append(rk[name])
            R["cascade"].append(rk["cheap"] if agree else rk["exp"])
            best = [v for v in (rk["keep"], rk["cheap"], rk["exp"]) if v > 0]
            R["oracle"].append(min(best) if best else 0)
            ms_casc.append(0.0 if agree else 1.0)
        frac = k / float(kmax)
        t_cheap, t_exp = lat[cheap].mean() * frac, lat[exp].mean() * frac
        ms = {"keep": 0.0, "cheap": t_cheap, "exp": t_exp,
              "cascade": t_cheap + t_exp * np.mean(ms_casc), "oracle": float("nan")}
        for name in ("keep", "cheap", "exp", "cascade", "oracle"):
            r = np.array(R[name])
            say("%3d %-10s %7.4f %7.4f %7.4f %9.1f" % (
                k, name, np.mean(r == 1), np.mean((r >= 1) & (r <= 5)),
                np.mean(np.where(r > 0, 1.0 / np.maximum(r, 1), 0)), ms[name]))
        say("%3d %-10s answer anywhere in top-k: %.4f | cascade calls expensive on %.1f%%" % (
            k, "", np.mean([any(s["relevant"][:k]) for s in S]), 100 * np.mean(ms_casc)))
        say("")

    out = os.path.join(os.path.dirname(path) or ".",
                       "e2e_depth_%s.txt" % os.path.splitext(os.path.basename(path))[0])
    with open(out, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("Wrote", out)


if __name__ == "__main__":
    main()
