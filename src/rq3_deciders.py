"""E18 (RQ3): answer accuracy of each decision step, with Qwen2.5-7B as the generator (CPU).

Plain words: does a better passage order also give better answers? Qwen2.5-7B-Instruct answered
every question three times, from the top-5 passages of the retriever order, the MiniLM order and
the BGE order, with 20 candidates reranked (job 202094, `generate_rq3.py --k 20`). Every
decision step in E13 ends in one of these three orders, so its answer is looked up, not generated
again: a decision step's accuracy is the accuracy of the answers from the orders it chose.

Labels (from generate_rq3.py): "correct" = an accepted answer string appears in Qwen's answer
(the usual PopQA / Self-RAG measure); "correct_strict" = stricter match (see generate_rq3.py).
Input: per-question decisions from compare_deciders.py --per-query (same test splits, 5 seeds)
and the RQ3 answers. Output: accuracy per method and group (ALL / WL1 / WL2), mean over seeds,
plus paired bootstrap intervals (unique-question resampling, as bootstrap_ci.py) against the rule.

Usage:
python src/rq3_deciders.py --pq results/pq_e13_popqa.jsonl --rq3 results/rq3_popqa_qwen7b_k20.jsonl --tag popqa
"""
import argparse
import ast
import json
from collections import defaultdict

import numpy as np

import bootstrap_ci as B

PATH2RQ3 = {"keep": "keep", "minilm": "cheap", "bge": "exp"}


def parse(v):
    return v if isinstance(v, dict) else ast.literal_eval(v)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pq", required=True)
    ap.add_argument("--rq3", required=True)
    ap.add_argument("--B", type=int, default=10000)
    ap.add_argument("--tag", default="")
    args = ap.parse_args()
    ans = {}
    for line in open(args.rq3):
        r = json.loads(line)
        ans[str(r["id"])] = {k: parse(r[k]) for k in ("keep", "cheap", "exp")}
    # method -> seed -> id -> record with answer correctness added
    data = defaultdict(lambda: defaultdict(dict))
    missing = 0
    for line in open(args.pq):
        r = json.loads(line)
        a = ans.get(str(r["id"]))
        if a is None:
            missing += 1
            continue
        g = a[PATH2RQ3[r["path"]]]
        r["acc"] = 1.0 if g["correct"] else 0.0
        r["acc_strict"] = 1.0 if g["correct_strict"] else 0.0
        data[r["method"]][r["seed"]][str(r["id"])] = r
    methods = list(data)
    L = []
    p = L.append
    p("E18 (RQ3) answer accuracy of each decision step | generator Qwen2.5-7B-Instruct, top-5 passages of the chosen "
      "order, k = 20 | %s | test splits, mean of seeds | %d per-question rows without an answer" % (args.pq, missing))
    p("acc = an accepted answer string in Qwen's answer; strict = stricter match (generate_rq3.py); ms = reranker time")
    for g in ("ALL", "WL1", "WL2"):
        p("")
        p("== %s" % g)
        p("%-44s %8s %8s %8s %8s" % ("method", "acc", "strict", "MRR@10", "ms"))
        for m in methods:
            vals = defaultdict(list)
            for s, recs in data[m].items():
                rs = [r for r in recs.values() if g == "ALL" or r["wl"] == g]
                for k in ("acc", "acc_strict", "MRR@10", "ms"):
                    vals[k].append(np.mean([r[k] for r in rs]))
            p("%-44s %8.3f %8.3f %8.3f %8.1f" % (m[:44], np.mean(vals["acc"]), np.mean(vals["acc_strict"]),
                                                 np.mean(vals["MRR@10"]), np.mean(vals["ms"])))
    p("")
    p("== paired bootstrap, answer accuracy (acc), A minus B, 95% interval, * = excludes 0")
    pairs = [("ReTriage (offline)", m) for m in methods if m != "ReTriage (offline)"]
    pairs += [("agreement rule", "always BGE (Jacob et al. setting)"), ("agreement rule", "always MiniLM"),
              ("always BGE (Jacob et al. setting)", "keep order (KO_T10)"), ("always MiniLM", "keep order (KO_T10)")]
    for g in ("ALL", "WL1", "WL2"):
        p("-- %s" % g)
        for a, b in pairs:
            if a not in data or b not in data:
                continue
            r = B.paired(data, a, b, "acc", None if g == "ALL" else g, "wl", args.B)
            if r is None:
                continue
            pt, lo, hi, pv, n = r
            p("%-40s %-40s %+8.4f [%+8.4f, %+8.4f] p %.4f%s" % (a[:40], b[:40], pt, lo, hi, pv,
                                                              "*" if lo > 0 or hi < 0 else ""))
    text = "\n".join(L)
    print(text)
    if args.tag:
        with open("results/e18_rq3_%s.txt" % args.tag, "w") as f:
            f.write(text + "\n")


if __name__ == "__main__":
    main()
