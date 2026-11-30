"""E12: the decider as an active, online learner.

Plain words
-----------
So far the decider learned first and was then frozen. Here it keeps learning while it works:
questions arrive one by one; for each, it decides (run MiniLM? run BGE? fall back?), sees how
good the result was, and updates itself straight away. We compare:

  frozen        trained on another dataset (TriviaQA), never updated on the new one
  online, cold  starts with no knowledge and learns only from the stream
  online, warm  starts from the TriviaQA decider and keeps learning on the stream

against the fixed strategies and the agreement rule on the same stream. The question is how
quickly an active learner adapts to a new dataset, and what its mistakes cost on the way.

Technically
-----------
Same three-gate decider with fallback and title signals as E11 (rl_decider.FallbackDecider).
Online: epsilon-greedy exploration (counted in the results), each question's observed outcomes
go into a replay buffer, and after every question the gates take one Adam step on a minibatch
of up to 32 stored questions (experience replay, a standard way to keep online RL stable).
Only outcomes the live pipeline would actually have are used: the quality of every order that
was computed on that question's path (feedback such as answer labels or user clicks is
assumed to arrive after each question). Feature scaling for the cold learner uses the first
100 questions of the stream (features need no labels).

Usage:
python src/online_decider.py --tag popqa_from_trivia
Python 3.6 compatible; CPU, a few minutes.
"""
import argparse

import numpy as np
from sklearn.model_selection import train_test_split

import rl_decider as R

WINDOW = 200


def learn(dec, Xn, qs, rows, rng, batch=32):
    """One update of all gates from a minibatch of stored observations.

    rows: list of (question index, called_bge) for questions that ran MiniLM.
    """
    if not rows:
        return
    pick = [rows[i] for i in rng.randint(0, len(rows), min(batch, len(rows)))]
    c = np.array([p[0] for p in pick])
    called = np.array([p[1] for p in pick])
    m = dec.metric
    Q = lambda i, s: R.quality(qs[i], s, m)
    dec.g2.update(Xn[1][c], np.zeros(len(c), int), np.array([Q(i, "keep") - Q(i, "minilm") for i in c]))
    b = c[called]
    if len(b):
        X3 = Xn[2][b]
        dec.g3.update(X3, np.zeros(len(b), int), np.array([Q(i, "keep") - Q(i, "bge") for i in b]))
        dec.g3.update(X3, np.ones(len(b), int), np.array([Q(i, "minilm") - Q(i, "bge") for i in b]))
        best3 = np.maximum(0.0, dec.g3.forward(X3)[0].max(1))
        t = np.array([Q(i, "bge") - Q(i, "minilm") - dec.lam * qs[i]["lat_b"] / dec.unit for i in b]) + best3
        dec.g2.update(Xn[1][b], np.ones(len(b), int), t)
    best2 = np.maximum(0.0, dec.g2.forward(Xn[1][c])[0].max(1))
    t1 = np.array([Q(i, "minilm") - Q(i, "keep") - dec.lam * qs[i]["lat_m"] / dec.unit for i in c]) + best2
    dec.g1.update(Xn[0][c], np.zeros(len(c), int), t1)


def act(dec, x, q, eps, rng):
    """Decide for one question with exploration. Returns (final order, rerankers run, called_bge)."""
    cont = dec.g1.forward(x[0])[0][0, 0] > 0
    if rng.rand() < eps:
        cont = rng.rand() < 0.5
    if not cont:
        return "keep", "none", None
    a2 = dec.g2.forward(x[1])[0][0]
    call = a2[1] > max(0.0, a2[0])
    if rng.rand() < eps:
        call = rng.rand() < 0.5
    if call:
        a3 = dec.g3.forward(x[2])[0][0]
        final = "bge" if max(a3) <= 0 else ("keep" if a3[0] >= a3[1] else "minilm")
        return final, "both", True
    return ("keep" if a2[0] > 0 else "minilm"), "minilm", False


def cold_decider(qs, lam, metric, seed, hidden):
    """An untrained decider with feature scaling from the first 100 stream questions."""
    dec = R.FallbackDecider.__new__(R.FallbackDecider)
    dec.lam, dec.metric = lam, metric
    dec.rng = np.random.RandomState(seed)
    head = qs[:100]
    X = [np.array([f(q) for q in head]) for f in (R.feat_gate1, R.feat_gate2, R.feat_gate3)]
    dec.mu = [x.mean(0) for x in X]
    dec.sd = [x.std(0) + 1e-6 for x in X]
    dec.unit = float(np.mean([q["lat_b"] for q in head]))
    dec.g1 = R.MLP(X[0].shape[1], hidden, 1, dec.rng)
    dec.g2 = R.MLP(X[1].shape[1], hidden, 2, dec.rng)
    dec.g3 = R.MLP(X[2].shape[1], hidden, 2, dec.rng)
    return dec


def stream(dec, qs, eps, update, seed, paths=None):
    """Run the decider over the stream in order; returns per-question (quality, ms, wl).
    If a list is given as paths, (final order, rerankers run) per question is appended to it."""
    rng = np.random.RandomState(seed + 100)
    Xn = [np.array([(np.array(f(q)) - dec.mu[j]) / dec.sd[j] for q in qs])
          for j, f in enumerate((R.feat_gate1, R.feat_gate2, R.feat_gate3))]
    rows, out = [], []
    for t, q in enumerate(qs):
        x = [Xn[j][t][None] for j in range(3)]
        final, ran, called = act(dec, x, q, eps, rng)
        ms = (q["lat_m"] if ran in ("minilm", "both") else 0.0) + (q["lat_b"] if ran == "both" else 0.0)
        out.append((q["met"][final][dec.metric], ms, q["wl"]))
        if paths is not None:
            paths.append((final, ran))
        if update and called is not None:
            rows.append((t, bool(called)))
            learn(dec, Xn, qs, rows, rng)
    return out


def fixed_stream(qs, fn, metric):
    out = []
    for q in qs:
        path = fn(q)
        ms = {"keep": 0.0, "minilm": q["lat_m"], "bge": q["lat_b"]}[path]
        if fn is R.agreement and path == "bge":
            ms = q["lat_m"] + q["lat_b"]
        out.append((q["met"][path][metric], ms, q["wl"]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="results/rerank_per_query_title_k20_scores.jsonl")
    ap.add_argument("--csv", default="results/rerank_per_query_title_k20.csv")
    ap.add_argument("--titles", default="results/titles_popqa_k20.jsonl")
    ap.add_argument("--src-data", default="results/trivia_rerank_per_query_title_k20_scores.jsonl")
    ap.add_argument("--src-csv", default="results/trivia_rerank_per_query_title_k20.csv")
    ap.add_argument("--src-titles", default="results/titles_trivia_k20.jsonl")
    ap.add_argument("--lam", type=float, default=0.02)
    ap.add_argument("--metric", default="MRR@10")
    ap.add_argument("--eps", type=float, default=0.05)
    ap.add_argument("--hidden", type=int, default=8)
    ap.add_argument("--src-epochs", type=int, default=10)
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    ap.add_argument("--tag", default="")
    args = ap.parse_args()
    R.USE_TITLES = True
    Q = R.load(args.data, args.csv, 0, args.titles)
    S = R.load(args.src_data, args.src_csv, 0, args.src_titles)
    sstrat = np.array([1 if q["wl"] == "WL2" else 0 for q in S])
    src_name = "TriviaQA" if "trivia" in args.src_data else ("PopQA" if "popqa" in args.src_data or "rerank_per_query" in args.src_data else "source")
    runs = {}
    for seed in args.seeds:
        order = np.random.RandomState(seed).permutation(len(Q))
        qs = [Q[i] for i in order]
        str_, _ = train_test_split(np.arange(len(S)), test_size=0.4, random_state=seed, stratify=sstrat)
        src_train = [S[i] for i in str_]
        warm = R.FallbackDecider(src_train, args.lam, args.metric, seed, hidden=args.hidden, epochs=args.src_epochs)
        frozen = R.FallbackDecider(src_train, args.lam, args.metric, seed, hidden=args.hidden, epochs=args.src_epochs)
        res = {
            "always MiniLM": fixed_stream(qs, lambda q: "minilm", args.metric),
            "always BGE": fixed_stream(qs, lambda q: "bge", args.metric),
            "agreement rule": fixed_stream(qs, R.agreement, args.metric),
            "frozen (%s)" % src_name: stream(frozen, qs, 0.0, False, seed),
            "online, cold": stream(cold_decider(qs, args.lam, args.metric, seed, args.hidden), qs, args.eps, True, seed),
            "online, warm (%s)" % src_name: stream(warm, qs, args.eps, True, seed),
        }
        for k, v in res.items():
            runs.setdefault(k, []).append(v)
    report(args, runs, len(Q))


def report(args, runs, n):
    L = []
    p = L.append
    p("E12 online decider | stream %s (%d questions, random order per seed) | source %s" % (args.data, n, args.src_data))
    p("lambda %g, exploration %.2f (counted), reward %s, seeds %s; quality and ms averaged over seeds" % (
        args.lam, args.eps, args.metric, args.seeds))
    edges = list(range(0, n, WINDOW)) + [n]
    p("")
    p("== %s per window of %d stream questions (reranker ms in brackets)" % (args.metric, WINDOW))
    hdr = "%-24s" % "method" + "".join("%13s" % ("%d-%d" % (a + 1, b)) for a, b in zip(edges[:-1], edges[1:]))
    p(hdr)
    for k, rs in runs.items():
        cells = []
        for a, b in zip(edges[:-1], edges[1:]):
            qv = np.mean([np.mean([x[0] for x in r[a:b]]) for r in rs])
            ms = np.mean([np.mean([x[1] for x in r[a:b]]) for r in rs])
            cells.append("%6.3f (%3.0f)" % (qv, ms))
        p("%-24s" % k + "".join(cells))
    p("")
    p("== whole stream and second half, by workload (%s; ms)" % args.metric)
    p("%-24s %8s %8s %8s %7s | %8s %8s %8s %7s" % ("method", "ALL", "WL1", "WL2", "ms", "ALL 2nd", "WL1 2nd", "WL2 2nd", "ms 2nd"))
    for k, rs in runs.items():
        def agg(part):
            vals = []
            for r in rs:
                sub = r[part]
                g = lambda w: np.mean([x[0] for x in sub if w is None or x[2] == w])
                vals.append((g(None), g("WL1"), g("WL2"), np.mean([x[1] for x in sub])))
            return np.mean(vals, 0)
        a = agg(slice(0, n))
        h = agg(slice(n // 2, n))
        p("%-24s %8.3f %8.3f %8.3f %7.0f | %8.3f %8.3f %8.3f %7.0f" % ((k,) + tuple(a) + tuple(h)))
    text = "\n".join(L)
    print(text)
    if args.tag:
        with open("results/e12_online_%s.txt" % args.tag, "w") as f:
            f.write(text + "\n")


if __name__ == "__main__":
    main()
