"""Paired bootstrap confidence intervals for the main comparisons (E13, E14, E16).

Plain words: a difference such as 0.651 vs 0.660 MRR@10 could be luck of which questions ended
up in the test set. The bootstrap redraws the questions many times (with replacement) and looks
at how much the difference moves. If the 95% interval does not contain 0, the difference is
unlikely to be luck. "Paired" means both methods are always compared on the same questions.

Technically: input = per-question results written by compare_deciders.py, depth_deciders.py or
shift_stream.py with --per-query. The test splits of the 5 seeds overlap (the same question can
be in several seeds' test sets), so the seeds are not independent samples. We therefore
resample UNIQUE questions: each bootstrap draw picks question ids with replacement from all ids,
and each seed's mean difference is the weighted mean over its own test questions, weighted by
how often each was drawn. The statistic is the mean over seeds, as in the tables. 10,000 draws,
percentile interval; p = two-sided share of draws on the other side of 0 (an approximation).

Usage:
python src/bootstrap_ci.py results/pq_e13_popqa.jsonl --pairs "ReTriage (offline)" "agreement rule" ...
python src/bootstrap_ci.py results/pq_e13_popqa.jsonl --preset e13 --tag e13_popqa
"""
import argparse
import json
from collections import defaultdict

import numpy as np

PRESETS = {
    "e13": [("ReTriage (online)", "agreement rule"), ("ReTriage (online)", "ReTriage (offline)"),
            ("ReTriage (online)", "always BGE (Jacob et al. setting)"),
            ("ReTriage (offline)", "agreement rule"), ("ReTriage (offline)", "always BGE (Jacob et al. setting)"),
            ("ReTriage (offline)", "always MiniLM"), ("ReTriage (offline)", "CRAG evaluator gate"),
            ("ReTriage (offline)", "Self-RAG critic gate"), ("ReTriage (offline)", "Genc et al. router (trained on TriviaQA)"),
            ("ReTriage (offline)", "Genc et al. router"),
            ("agreement rule", "always BGE (Jacob et al. setting)"), ("always BGE (Jacob et al. setting)", "keep order (KO_T10)")],
    "e14": [("ReTriage (offline)", "agreement rule"), ("ReTriage (offline)", "always BGE"),
            ("agreement rule", "always BGE"), ("always MiniLM", "keep order")],
    "e16": [("frozen ReTriage", "agreement rule"), ("online ReTriage, warm", "agreement rule"),
            ("online ReTriage, warm", "frozen ReTriage"), ("online ReTriage, cold", "agreement rule"),
            ("agreement rule", "always BGE")],
}


def load(path, filt):
    """method -> seed -> {id: record}"""
    out = defaultdict(lambda: defaultdict(dict))
    for line in open(path):
        r = json.loads(line)
        if all(str(r.get(k)) == str(v) for k, v in filt.items()):
            out[r["method"]][r["seed"]][str(r["id"])] = r
    return out


def paired(data, a, b, metric, group=None, group_key="wl", B=10000, seed=0):
    """Mean over seeds of (a - b) on the same questions, with a bootstrap over unique questions."""
    seeds = sorted(set(data[a]) & set(data[b]))
    per_seed = []
    ids_all = set()
    for s in seeds:
        ids = [i for i in data[a][s] if i in data[b][s]
               and (group is None or data[a][s][i].get(group_key) == group)]
        d = np.array([data[a][s][i][metric] - data[b][s][i][metric] for i in ids])
        per_seed.append((ids, d))
        ids_all.update(ids)
    if not ids_all:
        return None
    uid = sorted(ids_all)
    pos = {u: j for j, u in enumerate(uid)}
    idx = [(np.array([pos[i] for i in ids]), d) for ids, d in per_seed]
    point = float(np.mean([d.mean() for _, d in idx]))
    rng = np.random.RandomState(seed)
    N = len(uid)
    stats = np.empty(B)
    for t in range(B):
        c = np.bincount(rng.randint(0, N, N), minlength=N).astype(float)
        vals = []
        for j, d in idx:
            w = c[j]
            if w.sum() > 0:
                vals.append(float(w.dot(d) / w.sum()))
        stats[t] = np.mean(vals)
    lo, hi = np.percentile(stats, [2.5, 97.5])
    p = 2.0 * min((stats <= 0).mean(), (stats >= 0).mean())
    return point, lo, hi, min(p, 1.0), N


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("per_query")
    ap.add_argument("--preset", choices=sorted(PRESETS), default="")
    ap.add_argument("--pairs", nargs="*", default=[], help="a1 b1 a2 b2 ...: method names, a minus b")
    ap.add_argument("--metrics", nargs="+", default=["MRR@10", "Hit@1", "ms"])
    ap.add_argument("--groups", nargs="+", default=["ALL", "WL1", "WL2"],
                    help="ALL plus values of --group-key (WL1/WL2, or segment names for E16)")
    ap.add_argument("--group-key", default="wl")
    ap.add_argument("--filter", nargs="*", default=[], help="key=value, e.g. k=20")
    ap.add_argument("--B", type=int, default=10000)
    ap.add_argument("--tag", default="")
    args = ap.parse_args()
    filt = dict(x.split("=", 1) for x in args.filter)
    data = load(args.per_query, filt)
    pairs = list(PRESETS.get(args.preset, []))
    pairs += list(zip(args.pairs[0::2], args.pairs[1::2]))
    L = []
    p = L.append
    p("Paired bootstrap, %d draws over unique questions | %s %s" % (args.B, args.per_query, filt or ""))
    p("difference = A minus B (mean over seeds); 95% percentile interval; p two-sided; * = interval excludes 0")
    for metric in args.metrics:
        if not any(metric in r for m in data.values() for s in m.values() for r in s.values()):
            continue
        for g in args.groups:
            p("")
            p("== %s | %s" % (metric, g))
            p("%-40s %-36s %9s %21s %7s %6s" % ("A", "B", "A - B", "95% interval", "p", "n q"))
            for a, b in pairs:
                if a not in data or b not in data:
                    continue
                r = paired(data, a, b, metric, None if g == "ALL" else g, args.group_key, args.B)
                if r is None:
                    continue
                pt, lo, hi, pv, n = r
                star = "*" if lo > 0 or hi < 0 else " "
                fmt = "%+9.1f %9.1f to %9.1f" if metric == "ms" else "%+9.4f %+9.4f to %+9.4f"
                p("%-40s %-36s " % (a[:40], b[:36]) + (fmt % (pt, lo, hi)) + " %7.4f%s %5d" % (pv, star, n))
    text = "\n".join(L)
    print(text)
    if args.tag:
        with open("results/ci_%s.txt" % args.tag, "w") as f:
            f.write(text + "\n")


if __name__ == "__main__":
    main()
