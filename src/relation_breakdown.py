"""E23: PopQA results per relation type (country, author, sport, ...), CPU, no new runs.

Plain words: are the rerankers and decision steps better for some kinds of question than for
others? Joins the per-question results of E13 (results/pq_e13_popqa.jsonl, test splits of 5
seeds) with the relation of each question (results/popqa_gold_page_k20.jsonl, raw PopQA `prop`).
A question that is in several seeds' test sets counts once per seed, as in the tables.
Relations with fewer than 40 questions are grouped as "other".

Usage: python src/relation_breakdown.py --tag popqa
"""
import argparse
import json
from collections import Counter, defaultdict

import numpy as np

METHODS = [("keep order (KO_T10)", "keep"), ("always MiniLM", "MiniLM"),
           ("always BGE (Jacob et al. setting)", "BGE"), ("agreement rule", "rule"),
           ("ReTriage (offline)", "ReTriage"), ("CRAG evaluator gate", "CRAG")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pq", default="results/pq_e13_popqa.jsonl")
    ap.add_argument("--gold", default="results/popqa_gold_page_k20.jsonl")
    ap.add_argument("--min", type=int, default=40)
    ap.add_argument("--tag", default="")
    args = ap.parse_args()
    prop = {str(json.loads(l)["id"]): json.loads(l)["prop"] for l in open(args.gold)}
    size = Counter(prop.values())
    rel = lambda i: prop[i] if size[prop[i]] >= args.min else "other"
    vals = defaultdict(lambda: defaultdict(list))  # relation -> method -> values
    ms = defaultdict(lambda: defaultdict(list))
    for line in open(args.pq):
        r = json.loads(line)
        for g in (rel(str(r["id"])), "ALL"):
            vals[g][r["method"]].append(r["MRR@10"])
            ms[g][r["method"]].append(r["ms"])
    groups = sorted([g for g in vals if g != "ALL"], key=lambda g: -len(vals[g]["agreement rule"])) + ["ALL"]
    L = []
    p = L.append
    p("E23 PopQA MRR@10 per relation | %s | test rows of 5 seeds (n = question-seed pairs)" % args.pq)
    p("%-14s %7s" % ("relation", "n") + "".join("%10s" % short for _, short in METHODS)
      + "%12s %12s" % ("RT - rule", "BGE - keep"))
    for g in groups:
        m = {short: np.mean(vals[g][name]) for name, short in METHODS if vals[g][name]}
        n = len(vals[g]["agreement rule"])
        p("%-14s %7d" % (g, n) + "".join("%10.3f" % m.get(short, float("nan")) for _, short in METHODS)
          + "%+12.3f %+12.3f" % (m["ReTriage"] - m["rule"], m["BGE"] - m["keep"]))
    p("")
    p("share of questions ReTriage sends to keep / MiniLM / BGE, per relation")
    paths = defaultdict(Counter)
    for line in open(args.pq):
        r = json.loads(line)
        if r["method"] == "ReTriage (offline)":
            paths[rel(str(r["id"]))][r["path"]] += 1
    for g in groups[:-1]:
        t = sum(paths[g].values())
        p("%-14s keep %.2f  MiniLM %.2f  BGE %.2f" % (g, paths[g]["keep"] / t, paths[g]["minilm"] / t, paths[g]["bge"] / t))
    text = "\n".join(L)
    print(text)
    if args.tag:
        with open("results/e23_relations_%s.txt" % args.tag, "w") as f:
            f.write(text + "\n")


if __name__ == "__main__":
    main()
