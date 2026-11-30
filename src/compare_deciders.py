"""E13: the supervisor's comparison tables (WL1 / WL2) for all decision steps (CPU).

Rows (each a rerank-or-not decision step on the same PopQA questions, k = 20, metrics at 10):
  keep order (KO_T10)      no reranking
  always MiniLM / BGE      fixed; "always BGE" is also the always-rerank setting of
                           Jacob et al. (ReNeuIR 2025), who rerank without a decision step
  agreement rule           my hand-made cascade (E4b)
  Genc et al. router       bert-base on the question only, re-trained on my labels (genc_router.py)
  CRAG evaluator gate      CRAG's released T5-large evaluator scores the top 10 passages; if CRAG
                           would call the retrieval "Correct" (some score >= 0.59, its PopQA
                           threshold) keep the retriever order, else rerank with BGE
  Self-RAG critic gate     Self-RAG 7B judges the retriever's top passage; if P([Relevant]) >= 0.5
                           keep the retriever order, else rerank with BGE
  ReTriage (offline)       RL decider with title signals and fallback (rl_decider.py, offline
                           training per seed, lambda chosen on validation)
Same test splits as rl_decider.py (seeds 0 to 4, mean over seeds).
Rows whose input file is missing are skipped.

Usage:
python src/compare_deciders.py --tag popqa
"""
import argparse
import copy
import json
import os

import numpy as np
from sklearn.model_selection import train_test_split

import rl_decider as R
from online_decider import stream

CRAG_UPPER = 0.59  # CRAG paper, PopQA


def read_jsonl(path):
    if not path or not os.path.exists(path):
        return None
    return [json.loads(l) for l in open(path)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="results/rerank_per_query_title_k20_scores.jsonl")
    ap.add_argument("--csv", default="results/rerank_per_query_title_k20.csv")
    ap.add_argument("--titles", default="results/titles_popqa_k20.jsonl")
    ap.add_argument("--crag", default="results/crag_scores_popqa.jsonl")
    ap.add_argument("--selfrag", default="results/selfrag_isrel_popqa.jsonl")
    ap.add_argument("--genc", default="results/genc_router_popqa.jsonl")
    ap.add_argument("--genc-transfer", default="results/genc_router_popqa_from_trivia.jsonl")
    ap.add_argument("--name", default="PopQA", help="dataset name for the header")
    ap.add_argument("--transfer-from", default="TriviaQA", help="where the transfer Genc router was trained")
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    ap.add_argument("--scale-free", action="store_true", help="scale-free state (E17)")
    ap.add_argument("--expensive", default="", help="expensive reranker name in the score files (E21: bge-reranker-v2-m3); default BGE base")
    ap.add_argument("--per-query", default="", help="also write per-question results here (for bootstrap_ci.py)")
    ap.add_argument("--tag", default="")
    args = ap.parse_args()
    R.SCALE_FREE = args.scale_free
    if args.expensive:
        R.B = args.expensive  # the "BGE" path is now this reranker
    R.USE_TITLES = True
    Q = R.load(args.data, args.csv, 0, args.titles)
    byid = {str(q["id"]): q for q in Q}
    crag = {str(r["id"]): r for r in (read_jsonl(args.crag) or [])}
    selfrag = {str(r["id"]): r for r in (read_jsonl(args.selfrag) or [])}
    genc = {}
    gt_name = "Genc et al. router (trained on %s)" % args.transfer_from
    for name, path in (("Genc et al. router", args.genc), (gt_name, args.genc_transfer)):
        for r in (read_jsonl(path) or []):
            genc.setdefault(name, {})[(r["seed"], str(r["id"]))] = r

    strat = np.array([1 if q["wl"] == "WL2" else 0 for q in Q])
    table = {}   # method -> list over seeds of evaluate() output, plus decision ms
    pq = []      # per-question records, if --per-query
    dec_ms = {}
    for seed in args.seeds:
        idx = np.arange(len(Q))
        tr, rest = train_test_split(idx, test_size=0.4, random_state=seed, stratify=strat)
        va, te = train_test_split(rest, test_size=0.5, random_state=seed, stratify=strat[rest])
        test = [Q[i] for i in te]
        rows = {
            "keep order (KO_T10)": (lambda q: "keep", "fixed"),
            "always MiniLM": (lambda q: "minilm", "fixed"),
            "always BGE (Jacob et al. setting)": (lambda q: "bge", "fixed"),
            "agreement rule": (R.agreement, "cascade"),
        }
        if crag:
            rows["CRAG evaluator gate"] = (
                lambda q: "keep" if max(crag[str(q["id"])]["scores"]) >= CRAG_UPPER else "bge", "fixed")
            dec_ms.setdefault("CRAG evaluator gate", []).append(np.mean([crag[str(q["id"])]["ms"] for q in test]))
        if selfrag:
            rows["Self-RAG critic gate"] = (
                lambda q: "keep" if selfrag[str(q["id"])]["scores"][0] >= 0.5 else "bge", "fixed")
            dec_ms.setdefault("Self-RAG critic gate", []).append(
                np.mean([selfrag[str(q["id"])]["ms"] for q in test]) / 10.0)  # one passage of the 10 timed
        for name, preds in genc.items():
            if all((seed, str(q["id"])) in preds for q in test):
                rows[name] = ((lambda p: (lambda q: p[(seed, str(q["id"]))]["pred"]))(preds), "fixed")
                dec_ms.setdefault(name, []).append(np.mean([preds[(seed, str(q["id"]))]["ms"] for q in test]))
        for name, (fn, mode) in rows.items():
            table.setdefault(name, []).append(R.evaluate(test, fn, mode))
            if args.per_query:
                pq += [dict(r, seed=seed, method=name) for r in R.per_query(test, fn, mode)]
        # ReTriage: offline-trained RL decider with titles and fallback, lambda chosen on validation
        train, val = [Q[i] for i in tr], [Q[i] for i in va]
        best = None
        for lam in R.LAMBDAS:
            d = R.FallbackDecider(train, lam, "MRR@10", seed)
            v = R.evaluate(val, d.decide, "cascade")["ALL"]["MRR@10"]
            if best is None or v > best[0] + 1e-9:
                best = (v, d)
        table.setdefault("ReTriage (offline)", []).append(R.evaluate(test, best[1].decide, "cascade"))
        if args.per_query:
            pq += [dict(r, seed=seed, method="ReTriage (offline)") for r in R.per_query(test, best[1].decide, "cascade")]
        dec_ms.setdefault("ReTriage (offline)", []).append(R.time_decider(best[1], test) / 1000.0)
        # ReTriage (online): starts from the offline decider and keeps learning on the test
        # questions as they arrive (random order per seed), with counted exploration (5%), as in E12.
        # Each question is answered before the decider learns from it.
        online = copy.deepcopy(best[1])
        order = list(np.random.RandomState(seed + 7).permutation(len(test)))
        stream_qs = [test[i] for i in order]
        paths = []
        stream(online, stream_qs, 0.05, True, seed, paths)
        took = {str(q["id"]): pr for q, pr in zip(stream_qs, paths)}
        fn_on = lambda q: took[str(q["id"])]
        table.setdefault("ReTriage (online)", []).append(R.evaluate(test, fn_on, "cascade"))
        if args.per_query:
            pq += [dict(r, seed=seed, method="ReTriage (online)") for r in R.per_query(test, fn_on, "cascade")]
        dec_ms.setdefault("ReTriage (online)", []).append(dec_ms["ReTriage (offline)"][-1])
        dec_ms.setdefault("agreement rule", []).append(0.0)

    params = {"ReTriage (offline)": "653 (2.6 KB)", "ReTriage (online)": "653 (2.6 KB)", "agreement rule": "0",
              "CRAG evaluator gate": "0.77 B", "Self-RAG critic gate": "7 B",
              "Genc et al. router": "110 M", gt_name: "110 M"}
    L = []
    p = L.append
    p("E13 decision steps compared | %s, k = 20 reranked, metrics at 10 | test splits, mean of seeds %s" % (args.name, args.seeds))
    p("rerank ms = reranker time per question (RTX 2070 runs); decision ms = the decision step's own time")
    p("(measured on the hardware each job got: CRAG Tesla V100 32 GB, Self-RAG NVIDIA A30 24 GB, Genc: see its log;")
    p(" ReTriage: a CPU in the analysis environment); params = decision step size; Self-RAG time = 1 of the 10 passages timed")
    for g in ("WL1", "WL2", "ALL"):
        p("")
        p("== %s" % g)
        p("%-42s %9s %7s %7s %8s %10s %11s %12s" % ("method", "Recall@10", "Hit@10", "MRR@10", "nDCG@10",
                                                    "rerank ms", "decision ms", "params"))
        for name, runs in table.items():
            a = lambda m: float(np.mean([r[g][m] for r in runs]))
            dm = dec_ms.get(name)
            p("%-42s %9.3f %7.3f %7.3f %8.3f %10.1f %11s %12s" % (
                name, a("Recall@10"), a("Hit@10"), a("MRR@10"), a("nDCG@10"), a("ms"),
                ("%.2f" % np.mean(dm)) if dm else "-", params.get(name, "-")))
    # Cutoff 20 = the whole reranked pool (k = 20): Recall@20 and Hit@20 are the same for every
    # method (the pool's ceiling); MRR@20 and nDCG@20 also count answers found at ranks 11 to 20.
    p("")
    p("== Cutoff 20 (the whole pool of 20): Recall@20 and Hit@20 are equal for all methods by construction")
    for g in ("WL1", "WL2", "ALL"):
        p("")
        p("== %s @20" % g)
        p("%-42s %9s %7s %7s %8s" % ("method", "Recall@20", "Hit@20", "MRR@20", "nDCG@20"))
        for name, runs in table.items():
            a = lambda m: float(np.mean([r[g][m] for r in runs]))
            p("%-42s %9.3f %7.3f %7.3f %8.3f" % (name, a("Recall@20"), a("Hit@20"), a("MRR@20"), a("nDCG@20")))
    text = "\n".join(L)
    print(text)
    if args.per_query:
        with open(args.per_query, "w") as f:
            for r in pq:
                f.write(json.dumps(r) + "\n")
    if args.tag:
        with open("results/e13_compare_%s.txt" % args.tag, "w") as f:
            f.write(text + "\n")


if __name__ == "__main__":
    main()
