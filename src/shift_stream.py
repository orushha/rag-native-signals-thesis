"""E16: distribution shift. The question type changes during the stream.

Plain words: in a real system the questions change over time (a new user group, a new topic).
A fixed rule cannot react to that; an active learner can. Here one stream of questions passes
through several datasets in a row, for example TriviaQA, then PopQA, then SciFact, then
TriviaQA again. We compare, per segment of the stream:

  fixed strategies      keep order, always MiniLM, always BGE
  agreement rule        the hand-made cascade, never changes
  frozen ReTriage       trained before the stream on TriviaQA (not the stream's questions), never updated
  online ReTriage, cold starts from nothing and learns from the stream only
  online ReTriage, warm starts from the frozen one and keeps learning on the stream
  best fixed in hindsight: per segment, the best of keep / MiniLM / BGE / agreement rule on that
                        segment, chosen after seeing it (a target no fixed choice reaches on all
                        segments at once)

Reward and learning are the same as E12 (online_decider.py): reward = MRR@10 minus lambda times
reranker time (in units of the mean BGE time of the first 100 stream questions), epsilon-greedy
exploration (counted), experience replay, one update after every question. Utility per segment =
mean MRR@10 minus lambda times mean reranker ms / unit, the quantity the learner optimises.

Two streams:
  --stream titles    TriviaQA -> PopQA -> TriviaQA, with title signals (both have titles)
  --stream mixed     TriviaQA -> PopQA -> SciFact -> TriviaQA, no title signals (SciFact has none)
All candidates k = 20 (SciFact cut from 100; its reranker time scaled to 20).
TriviaQA questions are split per seed: one part trains the frozen / warm decider, two other
disjoint parts form the TriviaQA segments, so no stream question is seen before.

Usage:
python src/shift_stream.py --stream titles --tag titles
python src/shift_stream.py --stream mixed --tag mixed
CPU, a few minutes.
"""
import argparse
import json

import numpy as np

import rl_decider as R
from online_decider import cold_decider, fixed_stream, stream

DATA = {
    "trivia": ("results/trivia_rerank_per_query_title_k20_scores.jsonl", "results/trivia_rerank_per_query_title_k20.csv",
               "results/titles_trivia_k20.jsonl"),
    "popqa": ("results/rerank_per_query_title_k20_scores.jsonl", "results/rerank_per_query_title_k20.csv",
              "results/titles_popqa_k20.jsonl"),
    "scifact": ("results/scifact_msmarco_rerank_per_query_k100_scores.jsonl",
                "results/scifact_msmarco_rerank_per_query_k100.csv", ""),
}
NAMES = {"trivia": "TriviaQA", "popqa": "PopQA", "scifact": "SciFact"}


def load_all(use_titles, names):
    out = {}
    for n in names:
        d, c, t = DATA[n]
        out[n] = R.load(d, c, 20, t if use_titles else "")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stream", choices=["titles", "mixed"], default="mixed")
    ap.add_argument("--seg", type=int, default=1500, help="questions per TriviaQA segment")
    ap.add_argument("--src", type=int, default=4000, help="TriviaQA questions to train the frozen/warm decider")
    ap.add_argument("--lam", type=float, default=0.02)
    ap.add_argument("--eps", type=float, default=0.05)
    ap.add_argument("--hidden", type=int, default=8)
    ap.add_argument("--src-epochs", type=int, default=10)
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    ap.add_argument("--scale-free", action="store_true", help="scale-free state (E17)")
    ap.add_argument("--per-query", default="", help="also write per-question results here (for bootstrap_ci.py)")
    ap.add_argument("--tag", default="")
    args = ap.parse_args()
    R.SCALE_FREE = args.scale_free
    R.USE_TITLES = args.stream == "titles"
    plan = ["trivia", "popqa", "trivia"] if args.stream == "titles" else ["trivia", "popqa", "scifact", "trivia"]
    D = load_all(R.USE_TITLES, set(plan))
    metric = "MRR@10"
    runs, segs = {}, None
    for seed in args.seeds:
        rng = np.random.RandomState(seed)
        tri = [D["trivia"][i] for i in rng.permutation(len(D["trivia"]))]
        src, rest = tri[:args.src], tri[args.src:]
        qs, segs, used = [], [], 0
        for name in plan:
            if name == "trivia":
                part = rest[used:used + args.seg]
                used += args.seg
            else:
                part = [D[name][i] for i in rng.permutation(len(D[name]))]
            segs.append((NAMES[name], len(qs), len(qs) + len(part)))
            qs += part
        frozen = R.FallbackDecider(src, args.lam, metric, seed, hidden=args.hidden, epochs=args.src_epochs)
        warm = R.FallbackDecider(src, args.lam, metric, seed, hidden=args.hidden, epochs=args.src_epochs)
        res = {
            "keep order": fixed_stream(qs, lambda q: "keep", metric),
            "always MiniLM": fixed_stream(qs, lambda q: "minilm", metric),
            "always BGE": fixed_stream(qs, lambda q: "bge", metric),
            "agreement rule": fixed_stream(qs, R.agreement, metric),
            "frozen ReTriage": stream(frozen, qs, 0.0, False, seed),
            "online ReTriage, cold": stream(cold_decider(qs, args.lam, metric, seed, args.hidden), qs, args.eps, True, seed),
            "online ReTriage, warm": stream(warm, qs, args.eps, True, seed),
        }
        unit = float(np.mean([q["lat_b"] for q in qs[:100]]))
        for k, v in res.items():
            runs.setdefault(k, []).append((v, unit))
        if args.per_query:
            seg_of = lambda t: next(n for n, a, b in segs if a <= t < b)
            with open(args.per_query, "a" if seed != args.seeds[0] else "w") as f:
                for k, v in res.items():
                    for t, (qv, ms, wl) in enumerate(v):
                        f.write(json.dumps({"seed": seed, "method": k, "id": "%s:%s" % (seg_of(t), qs[t]["id"]),
                                            "pos": t, "segment": seg_of(t), "wl": wl, "MRR@10": qv, "ms": ms}) + "\n")
    report(args, runs, segs)


def seg_stats(r, a, b, lam, unit):
    q = np.mean([x[0] for x in r[a:b]])
    ms = np.mean([x[1] for x in r[a:b]])
    return q, ms, q - lam * ms / unit


def report(args, runs, segs):
    L = []
    p = L.append
    p("E16 distribution shift | stream %s: %s | lambda %g, exploration %.2f (counted), seeds %s, titles %s"
      % (args.stream, " -> ".join("%s (%d)" % (n, b - a) for n, a, b in segs), args.lam, args.eps, args.seeds, R.USE_TITLES))
    p("per segment: MRR@10 / reranker ms / utility (MRR@10 minus lambda * ms / mean BGE ms of the first 100 questions)")
    fixed = ["keep order", "always MiniLM", "always BGE", "agreement rule"]
    for col in ("MRR@10", "ms", "utility"):
        j = {"MRR@10": 0, "ms": 1, "utility": 2}[col]
        p("")
        p("== %s per segment (mean over seeds)" % col)
        p("%-24s" % "method" + "".join("%14s" % ("%s %d-%d" % (n[:7], a + 1, b)) for n, a, b in segs) + "%10s" % "whole")
        n_all = segs[-1][2]
        best = []
        for k, rs in runs.items():
            cells = [np.mean([seg_stats(r, a, b, args.lam, u)[j] for r, u in rs]) for _, a, b in segs]
            whole = np.mean([seg_stats(r, 0, n_all, args.lam, u)[j] for r, u in rs])
            p("%-24s" % k + "".join("%14.3f" % c if col != "ms" else "%14.0f" % c for c in cells)
              + ("%10.3f" % whole if col != "ms" else "%10.0f" % whole))
        if col != "ms":
            # best fixed strategy per segment, chosen in hindsight on that segment
            cells, names = [], []
            for _, a, b in segs:
                vals = {k: np.mean([seg_stats(r, a, b, args.lam, u)[j] for r, u in runs[k]]) for k in fixed}
                kbest = max(vals, key=vals.get)
                cells.append(vals[kbest])
                names.append(kbest)
            p("%-24s" % "best fixed, hindsight" + "".join("%14.3f" % c for c in cells))
            p("   (which one: %s)" % " | ".join(names))
    text = "\n".join(L)
    print(text)
    if args.tag:
        with open("results/e16_shift_%s.txt" % args.tag, "w") as f:
            f.write(text + "\n")


if __name__ == "__main__":
    main()
