"""E3: routing headroom analysis on the per-query CSV from rerank_eval.py.

Usage:
    python3 src/analyze_routing_room.py results/rerank_per_query.csv

Question this answers: if a router could pick, per question, between keeping the
retriever order and running one of the rerankers, how much could it gain over the
best fixed choice, and how many reranker calls would it need?

Input columns: id, question, n_ctx, init_rank, rank_<model>, lat_<model>, s1,
gap12, gap15, score_std. Ranks are 1-based, 0 means no answer-bearing passage in
the top-k. Models are detected from the rank_ columns.

Strategies are ordered by cost: "keep" (retriever order, 0 ms) first, then the
rerankers by mean latency. The oracle picks, per question, the cheapest strategy
that puts an answer-bearing passage at rank 1 ("none" if no strategy does).

Everything here is in-sample. The threshold sweep in particular picks thresholds
on the same questions it scores, so it is exploratory only, not a router result.
Python 3.6 compatible, numpy and csv only.
"""
import argparse
import csv

import numpy as np

KEEP = "keep"
NONE = "none"


def to_float(val):
    try:
        return float(val)
    except (TypeError, ValueError):
        return float("nan")


def load(path):
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        fields = reader.fieldnames or []
    models = [c[len("rank_"):] for c in fields if c.startswith("rank_")]
    if not rows:
        raise SystemExit("No rows in %s" % path)
    if not models:
        raise SystemExit("No rank_<model> columns in %s" % path)
    for m in models:
        if "lat_" + m not in fields:
            raise SystemExit("Missing lat_%s column" % m)
    ranks = {KEEP: np.array([int(float(r["init_rank"])) for r in rows])}
    lats = {KEEP: np.zeros(len(rows))}
    for m in models:
        ranks[m] = np.array([int(float(r["rank_" + m])) for r in rows])
        lats[m] = np.array([to_float(r["lat_" + m]) for r in rows])
    gap12 = np.array([to_float(r.get("gap12")) for r in rows])
    n_ctx = max(int(float(r["n_ctx"])) for r in rows)
    # Cheapest first: keep, then rerankers by mean latency.
    order = [KEEP] + sorted(models, key=lambda m: float(np.nanmean(lats[m])))
    return order, ranks, lats, gap12, n_ctx


def hit(r, k):
    return ((r > 0) & (r <= k)).astype(float)


def rr(r):
    out = np.zeros(len(r))
    pos = r > 0
    out[pos] = 1.0 / r[pos]
    return out


def pct(x, n):
    return 100.0 * x / n if n else 0.0


def header(title):
    print()
    print("=" * 78)
    print(title)
    print("=" * 78)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", help="Per-query CSV written by rerank_eval.py")
    args = ap.parse_args()

    strategies, ranks, lats, gap12, n_ctx = load(args.csv)
    rerankers = strategies[1:]
    n = len(ranks[KEEP])
    print("File: %s | questions: %d | strategies (cheapest first): %s"
          % (args.csv, n, ", ".join(strategies)))

    # 1. Per strategy.
    header("1. Fixed strategies")
    print("%-28s %7s %7s %7s %10s" % ("Strategy", "Hit@1", "Hit@5", "MRR", "ms/query"))
    hit1 = {}
    for s in strategies:
        hit1[s] = hit(ranks[s], 1)
        print("%-28s %7.4f %7.4f %7.4f %10.2f" % (s, hit1[s].mean(), hit(ranks[s], 5).mean(),
                                                   rr(ranks[s]).mean(), np.nanmean(lats[s])))

    # 2. Oracle and ceiling.
    header("2. Oracle headroom")
    oracle_hit1 = np.max(np.vstack([hit1[s] for s in strategies]), axis=0)
    oracle_rr = np.max(np.vstack([rr(ranks[s]) for s in strategies]), axis=0)
    best = strategies[0]
    for s in strategies:  # strict '>' so ties go to the cheaper strategy
        if hit1[s].mean() > hit1[best].mean():
            best = s
    ceiling = (ranks[KEEP] > 0).mean()
    print("Oracle Hit@1:            %.4f" % oracle_hit1.mean())
    print("Oracle MRR:              %.4f" % oracle_rr.mean())
    print("Best fixed (by Hit@1):   %s, Hit@1 %.4f" % (best, hit1[best].mean()))
    print("Oracle gain over best:   %+.4f Hit@1 (%+.1f points)"
          % (oracle_hit1.mean() - hit1[best].mean(), 100 * (oracle_hit1.mean() - hit1[best].mean())))
    print("Ceiling Hit@%d (answer anywhere in top-%d, init_rank > 0): %.4f" % (n_ctx, n_ctx, ceiling))

    # 3. Oracle labels.
    header("3. Oracle labels (cheapest strategy with rank 1, else none)")
    labels = []
    for i in range(n):
        lab = NONE
        for s in strategies:
            if ranks[s][i] == 1:
                lab = s
                break
        labels.append(lab)
    labels = np.array(labels)
    for lab in strategies + [NONE]:
        c = int((labels == lab).sum())
        print("%-28s %6d  %5.1f%%" % (lab, c, pct(c, n)))
    calls = int(np.isin(labels, rerankers).sum())
    oracle_ms = np.zeros(n)
    for s in rerankers:
        mask = labels == s
        oracle_ms[mask] = lats[s][mask]
    print("Reranker calls the oracle needs: %d of %d questions (%.1f%%)" % (calls, n, pct(calls, n)))
    print("Oracle mean ms/query (label 'none' counted as keep, 0 ms): %.2f" % np.nanmean(oracle_ms))

    # 4. Versus keep.
    header("4. Each reranker versus keep, at rank 1")
    keep1 = hit1[KEEP] == 1
    fixes, breaks = {}, {}
    for s in rerankers:
        r1 = hit1[s] == 1
        fixes[s] = ~keep1 & r1
        breaks[s] = keep1 & ~r1
        f, b = int(fixes[s].sum()), int(breaks[s].sum())
        print("%-28s fixes %5d | breaks %5d | net %+5d" % (s, f, b, f - b))
    if len(rerankers) == 2:
        a, b = rerankers
        print()
        print("Overlap (A = %s, B = %s):" % (a, b))
        print("  fixed:  both %5d | only A %5d | only B %5d"
              % ((fixes[a] & fixes[b]).sum(), (fixes[a] & ~fixes[b]).sum(), (~fixes[a] & fixes[b]).sum()))
        print("  broken: both %5d | only A %5d | only B %5d"
              % ((breaks[a] & breaks[b]).sum(), (breaks[a] & ~breaks[b]).sum(), (~breaks[a] & breaks[b]).sum()))

    # 5. By gap12 quintile.
    header("5. By gap12 quintile (Q1 = smallest gap between top-2 retriever scores)")
    has_gap = ~np.isnan(gap12)
    if not has_gap.any():
        print("No gap12 values; skipping sections 5 and 6.")
    else:
        if not has_gap.all():
            print("Questions without gap12 left out: %d" % int((~has_gap).sum()))
        g = gap12[has_gap]
        edges = np.percentile(g, [20, 40, 60, 80])
        q = np.searchsorted(edges, g, side="right")  # 0..4
        cols = ["Q", "gap12 range", "n"] + strategies + ["oracle", "%rerank"]
        print(" ".join("%-6s" % c if i == 0 else "%-19s" % c if i == 1 else "%8s" % c[:8]
                       for i, c in enumerate(cols)))
        for b in range(5):
            m = q == b
            idx = np.where(has_gap)[0][m]
            if not len(idx):
                continue
            vals = [hit1[s][idx].mean() for s in strategies] + [oracle_hit1[idx].mean()]
            need = np.isin(labels[idx], rerankers).mean() * 100
            print("%-6s %-19s %8d " % ("Q%d" % (b + 1), "[%.3f, %.3f]" % (g[m].min(), g[m].max()), len(idx))
                  + " ".join("%8.4f" % v for v in vals) + " %7.1f%%" % need)
        print("%rerank = share of the quintile's questions whose oracle label is a reranker.")

        # 6. Threshold sweep.
        header("6. EXPLORATORY, in-sample: rerank only when gap12 < t")
        print("Thresholds t are gap12 percentiles of these same questions; not a held-out result.")
        print("Questions with gap12: %d" % len(g))
        idx = np.where(has_gap)[0]
        for s in rerankers:
            print()
            print("Reranker: %s" % s)
            print("%5s %10s %10s %7s %10s" % ("pct", "t", "%reranked", "Hit@1", "ms/query"))
            for p in range(0, 101, 10):
                t = np.percentile(g, p)
                use = g < t
                h = np.where(use, hit1[s][idx], hit1[KEEP][idx]).mean()
                ms = np.nansum(np.where(use, lats[s][idx], 0.0)) / len(idx)
                print("%5d %10.4f %9.1f%% %7.4f %10.2f" % (p, t, 100 * use.mean(), h, ms))

    # 7. Latency.
    header("7. Reranker latency per query (ms)")
    print("%-28s %10s %10s %10s" % ("Reranker", "mean", "median", "p95"))
    for s in rerankers:
        x = lats[s][~np.isnan(lats[s])]
        print("%-28s %10.2f %10.2f %10.2f" % (s, x.mean(), np.median(x), np.percentile(x, 95)))

    # 8. Bootstrap.
    header("8. Paired bootstrap: oracle Hit@1 minus best fixed (%s) Hit@1" % best)
    rng = np.random.RandomState(0)
    diff = oracle_hit1 - hit1[best]
    boots = np.array([diff[rng.randint(0, n, n)].mean() for _ in range(2000)])
    print("Delta %+.4f, 95%% CI [%+.4f, %+.4f] (2000 resamples, seed 0)"
          % (diff.mean(), np.percentile(boots, 2.5), np.percentile(boots, 97.5)))
    print("Note: the oracle is chosen per question with the answers known, so this is an upper bound.")


if __name__ == "__main__":
    main()
