"""RQ3 analysis: answer accuracy, time and their link to ranking quality, per strategy.

Inputs
  results/rq3_<dataset>_<tag>.jsonl       from generate_rq3.py
  the per-query CSV of the same run       (reranker times; lat_<model>)
Reports, per strategy (keep, cheap, expensive, agreement cascade):
  - accuracy (loose substring and strict whole word), paired bootstrap CI vs always expensive
  - "any strategy correct" (oracle over the four answers) as an upper bound
  - reranker ms (measured) + generator s per question (measured in batches of 16, so a
    throughput figure, not single-request latency), and the reranker share of the total
  - answer accuracy conditional on whether the strategy's top-1 / top-5 holds a relevant passage
  - for questions where cascade and always expensive give different passages: who wins

Usage
  python3 src/rq3_analysis.py results/rq3_popqa_qwen7b.jsonl results/rerank_per_query_title.csv
Writes results/rq3_summary_<name>.txt. Python 3.6 compatible.
"""
import csv
import json
import os
import sys

import numpy as np

STRATS = ["keep", "cheap", "exp", "cascade"]
NAMES = {"keep": "keep order", "cheap": "always MiniLM", "exp": "always BGE", "cascade": "agreement cascade"}


def ci(diff, n=2000, seed=0):
    rng = np.random.RandomState(seed)
    idx = rng.randint(0, len(diff), size=(n, len(diff)))
    m = diff[idx].mean(axis=1)
    return diff.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5)


def main():
    rq3, csv_path = sys.argv[1], sys.argv[2]
    R = [json.loads(l) for l in open(rq3, encoding="utf-8")]
    rows = {r["id"]: r for r in csv.DictReader(open(csv_path, encoding="utf-8"))}
    sp = os.path.splitext(csv_path)[0] + "_scores.jsonl"
    rel = {}
    for l in open(sp, encoding="utf-8"):
        s = json.loads(l)
        rel[str(s["id"])] = s["relevant"]
    models = [c[len("lat_"):] for c in next(iter(rows.values())) if c.startswith("lat_")]
    cheap = [m for m in models if "MiniLM" in m][0]
    exp = [m for m in models if "bge" in m][0]

    n = len(R)
    acc = {s: np.array([r[s]["correct"] for r in R], dtype=float) for s in STRATS}
    accs = {s: np.array([r[s]["correct_strict"] for r in R], dtype=float) for s in STRATS}
    gen = {s: np.array([r[s]["gen_s"] for r in R]) for s in STRATS}
    lc = np.array([float(rows[r["id"]]["lat_" + cheap]) for r in R])
    le = np.array([float(rows[r["id"]]["lat_" + exp]) for r in R])
    # cascade calls the expensive reranker exactly when MiniLM's top-1 is not the retriever's top-1
    called = np.array([r["cheap"]["passages"][0] != 0 for r in R])
    rer = {"keep": np.zeros(n), "cheap": lc, "exp": le, "cascade": lc + np.where(called, le, 0.0)}

    L = []

    def say(x=""):
        print(x)
        L.append(x)

    say("RQ3 | %s | %d questions | generator top-5 passages from the top-10 candidates" % (rq3, n))
    say("Cascade calls BGE on %.1f%% of questions" % (100 * called.mean()))
    say("")
    say("%-18s %8s %8s %22s %9s %9s %8s" % ("strategy", "acc", "strict", "acc - always BGE [CI]",
                                            "rerank ms", "gen ms", "rerank %"))
    for s in STRATS:
        d, lo, hi = ci(acc[s] - acc["exp"])
        tot = rer[s].mean() + 1000 * gen[s].mean()
        say("%-18s %8.4f %8.4f %+8.4f [%+.4f, %+.4f] %9.1f %9.1f %7.1f%%" % (
            NAMES[s], acc[s].mean(), accs[s].mean(), d, lo, hi, rer[s].mean(), 1000 * gen[s].mean(),
            100 * rer[s].mean() / tot if tot else 0))
    anyc = np.max(np.stack([acc[s] for s in STRATS]), axis=0)
    say("%-18s %8.4f   (some strategy's passages lead to a correct answer)" % ("oracle", anyc.mean()))
    d, lo, hi = ci(acc["exp"] - acc["keep"])
    say("always BGE minus keep order: %+.4f [%+.4f, %+.4f]" % (d, lo, hi))
    say("")

    say("Answer accuracy by ranking quality of the passages the generator read:")
    say("%-18s %16s %16s %16s" % ("strategy", "top-1 relevant", "top-5 relevant", "none in top-5"))
    for s in STRATS:
        t1 = np.array([rel[r["id"]][r[s]["passages"][0]] for r in R], dtype=bool)
        t5 = np.array([any(rel[r["id"]][j] for j in r[s]["passages"]) for r in R], dtype=bool)
        f = lambda m: "%.3f (n=%d)" % (acc[s][m].mean() if m.any() else float("nan"), m.sum())
        say("%-18s %16s %16s %16s" % (NAMES[s], f(t1), f(t5 & ~t1), f(~t5)))
    say("")

    diff = np.array([r["cascade"]["passages"] != r["exp"]["passages"] for r in R])
    cw = ((acc["cascade"] == 1) & (acc["exp"] == 0) & diff).sum()
    ew = ((acc["cascade"] == 0) & (acc["exp"] == 1) & diff).sum()
    say("Cascade vs always BGE: different passages on %d questions (%.1f%%); cascade right and BGE wrong %d, "
        "BGE right and cascade wrong %d" % (diff.sum(), 100 * diff.mean(), cw, ew))
    kw = ((acc["exp"] == 1) & (acc["keep"] == 0)).sum()
    kl = ((acc["exp"] == 0) & (acc["keep"] == 1)).sum()
    say("Always BGE vs keep order: BGE fixes the answer on %d, breaks it on %d" % (kw, kl))

    out = os.path.join(os.path.dirname(rq3) or ".",
                       "rq3_summary_%s.txt" % os.path.splitext(os.path.basename(rq3))[0].replace("rq3_", ""))
    with open(out, "w") as f:
        f.write("\n".join(L) + "\n")
    print("Wrote", out)


if __name__ == "__main__":
    main()
