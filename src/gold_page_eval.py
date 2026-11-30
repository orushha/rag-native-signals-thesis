"""E19: the stricter gold-page label on PopQA (CPU).

Plain words: so far "relevant" meant "the passage contains an accepted answer string". That label
is loose (RQ1: about 40% of measured demotions were label artefacts). Here "relevant" means "the
passage comes from the question's own Wikipedia page" (s_wiki_title in raw PopQA, exported by
export_gold_page.py, job 203019). We ask:
  1. How do the two labels agree?
  2. Does the ranking of methods (keep, MiniLM, BGE, agreement rule, ReTriage) change?
  3. Popularity (s_pop) and relation of the 1,399 questions, for the PopQA note.
The deciders are trained exactly as in E13 (answer-string label, titles, fallback; lambda chosen on
validation) and then evaluated with the gold-page label, on the same test splits. WL1 / WL2 are
redefined with the gold-page label for the gold tables.

Usage: python src/gold_page_eval.py --tag popqa
"""
import argparse
import json
from collections import Counter, defaultdict

import numpy as np
from sklearn.model_selection import train_test_split

import rl_decider as R
import bootstrap_ci as B


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="results/rerank_per_query_title_k20_scores.jsonl")
    ap.add_argument("--csv", default="results/rerank_per_query_title_k20.csv")
    ap.add_argument("--titles", default="results/titles_popqa_k20.jsonl")
    ap.add_argument("--gold", default="results/popqa_gold_page_k20.jsonl")
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    ap.add_argument("--per-query", default="", help="also write per-question gold-label results")
    ap.add_argument("--tag", default="")
    args = ap.parse_args()
    R.USE_TITLES = True
    Q = R.load(args.data, args.csv, 0, args.titles)
    G = {str(json.loads(l)["id"]): json.loads(l) for l in open(args.gold)}
    L = []
    p = L.append
    p("E19 gold-page label on PopQA | %s | %d questions" % (args.gold, len(Q)))

    # 1. data description: popularity, relations, gold page in the pool
    pops = np.array([G[str(q["id"])]["s_pop"] for q in Q], dtype=float)
    p("")
    p("== popularity s_pop (monthly page views of the subject): min %d, median %d, mean %.1f, max %d"
      % (pops.min(), np.median(pops), pops.mean(), pops.max()))
    p("   quartiles %s" % [int(x) for x in np.percentile(pops, [25, 50, 75])])
    rel_count = Counter(G[str(q["id"])]["prop"] for q in Q)
    p("== relations (prop): %s" % ", ".join("%s %d" % kv for kv in rel_count.most_common()))

    # 2. label agreement
    ans_any = np.array([1 if sum(q["rel"]) else 0 for q in Q])
    gold_any = np.array([1 if sum(G[str(q["id"])]["gold_rel"]) else 0 for q in Q])
    a1 = np.array([q["rel"][0] for q in Q])
    g1 = np.array([G[str(q["id"])]["gold_rel"][0] for q in Q])
    n_ans = sum(sum(q["rel"]) for q in Q)
    both = sum(sum(1 for a, g in zip(q["rel"], G[str(q["id"])]["gold_rel"]) if a and g) for q in Q)
    n_gold = sum(sum(G[str(q["id"])]["gold_rel"]) for q in Q)
    p("")
    p("== label agreement (20 passages per question)")
    p("   questions with a gold-page passage among the 20: %d (%.1f%%); with an answer-string passage: %d (%.1f%%)"
      % (gold_any.sum(), 100 * gold_any.mean(), ans_any.sum(), 100 * ans_any.mean()))
    p("   both / gold only / answer only / neither (questions): %d / %d / %d / %d" % (
        ((gold_any == 1) & (ans_any == 1)).sum(), ((gold_any == 1) & (ans_any == 0)).sum(),
        ((gold_any == 0) & (ans_any == 1)).sum(), ((gold_any == 0) & (ans_any == 0)).sum()))
    p("   passages: answer-string %d, gold-page %d, both %d (%.1f%% of gold-page passages contain an answer string)"
      % (n_ans, n_gold, both, 100.0 * both / max(n_gold, 1)))
    p("   retriever's first passage: answer-string %.3f, gold-page %.3f, both %.3f"
      % (a1.mean(), g1.mean(), (a1 & g1).mean()))
    # popularity and gold page found
    for lo, hi in ((0, 10), (10, 30), (30, 100)):
        m = (pops >= lo) & (pops < hi)
        p("   s_pop %d to %d: %d questions, gold page in the 20: %.3f, answer string in the 20: %.3f"
          % (lo, hi, m.sum(), gold_any[m].mean(), ans_any[m].mean()))

    # 3. methods under both labels, same splits as E13
    gold_met = {}
    for q in Q:
        gr = G[str(q["id"])]["gold_rel"][:len(q["rel"])]
        gold_met[str(q["id"])] = {s: R.metrics(o, gr) for s, o in q["orders"].items()}
    strat = np.array([1 if q["wl"] == "WL2" else 0 for q in Q])
    res = {"answer": defaultdict(list), "gold": defaultdict(list)}
    pq = defaultdict(lambda: defaultdict(dict))  # for the bootstrap, gold label
    for seed in args.seeds:
        idx = np.arange(len(Q))
        tr, rest = train_test_split(idx, test_size=0.4, random_state=seed, stratify=strat)
        va, te = train_test_split(rest, test_size=0.5, random_state=seed, stratify=strat[rest])
        train, val, test = [Q[i] for i in tr], [Q[i] for i in va], [Q[i] for i in te]
        best = None
        for lam in R.LAMBDAS:
            d = R.FallbackDecider(train, lam, "MRR@10", seed)
            v = R.evaluate(val, d.decide, "cascade")["ALL"]["MRR@10"]
            if best is None or v > best[0] + 1e-9:
                best = (v, d)
        rows = [("keep order", lambda q: "keep"), ("always MiniLM", lambda q: "minilm"),
                ("always BGE", lambda q: "bge"), ("agreement rule", R.agreement),
                ("ReTriage (offline)", best[1].decide)]
        for name, fn in rows:
            res["answer"][name].append(R.evaluate(test, fn, "cascade")["ALL"])
            vals = []
            for q in test:
                c = fn(q)
                path = c[0] if isinstance(c, tuple) else c
                m = gold_met[str(q["id"])][path]
                gwl = "WL2" if gold_met[str(q["id"])]["keep"]["MRR@10"] == 1.0 else "WL1"
                vals.append(m)
                pq[name][seed][str(q["id"])] = {"MRR@10": m["MRR@10"], "Hit@1": m["Hit@1"], "wl": gwl}
            res["gold"][name].append({k: float(np.mean([v[k] for v in vals])) for k in ("MRR@10", "Hit@1", "Hit@10")})
    p("")
    p("== methods, test splits, mean of seeds (ALL): answer-string label vs gold-page label")
    p("%-22s %10s %10s %10s | %10s %10s %10s" % ("method", "ans MRR", "ans Hit@1", "ans Hit@10",
                                                  "gold MRR", "gold Hit@1", "gold Hit@10"))
    for name in res["gold"]:
        a = {k: np.mean([r[k] for r in res["answer"][name]]) for k in ("MRR@10", "Hit@1", "Hit@10")}
        g = {k: np.mean([r[k] for r in res["gold"][name]]) for k in ("MRR@10", "Hit@1", "Hit@10")}
        p("%-22s %10.3f %10.3f %10.3f | %10.3f %10.3f %10.3f" % (name, a["MRR@10"], a["Hit@1"], a["Hit@10"],
                                                                g["MRR@10"], g["Hit@1"], g["Hit@10"]))
    p("")
    p("== paired bootstrap, gold-page label, MRR@10 (A minus B, 95% interval, * excludes 0)")
    for g in ("ALL", "WL1", "WL2"):
        p("-- %s (WL by the gold-page label)" % g)
        for a, b in (("ReTriage (offline)", "agreement rule"), ("ReTriage (offline)", "always BGE"),
                     ("agreement rule", "always BGE"), ("always BGE", "keep order"),
                     ("always MiniLM", "keep order"), ("always BGE", "always MiniLM")):
            r = B.paired(pq, a, b, "MRR@10", None if g == "ALL" else g, "wl", 5000)
            if r:
                pt, lo, hi, pv, n = r
                p("%-20s %-16s %+8.4f [%+8.4f, %+8.4f]%s" % (a, b, pt, lo, hi, "*" if lo > 0 or hi < 0 else ""))
    text = "\n".join(L)
    print(text)
    if args.per_query:
        with open(args.per_query, "w") as f:
            for name, seeds in pq.items():
                for seed, recs in seeds.items():
                    for i, r in recs.items():
                        f.write(json.dumps(dict(r, id=i, seed=seed, method=name)) + "\n")
    if args.tag:
        with open("results/e19_gold_page_%s.txt" % args.tag, "w") as f:
            f.write(text + "\n")


if __name__ == "__main__":
    main()
