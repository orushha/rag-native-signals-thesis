"""Make a per-query CSV (+ scores file) for a smaller depth k from a deeper scoring run.

Cross-encoder scores are per (question, passage) pair, so reranking the top k is the
first k scores sorted. Writes the same columns as rerank_eval.py, so router_e4.py,
cascade_e4b.py and transfer_e5.py run on the result unchanged.

Latency columns are SCALED: measured time at the deep k times k / K (an estimate;
say so when reporting). Retriever features (s1, gap12, gap15, score_std) are recomputed
on the first k retriever scores.

Usage
  python3 src/slice_k.py results/scifact_rerank_per_query_k100.csv 10 results/scifact_rerank_per_query_k10.csv
Python 3.6 compatible.
"""
import csv
import json
import os
import sys

import numpy as np


def first_rel(order, rel):
    for p, j in enumerate(order):
        if rel[j]:
            return p + 1
    return 0


def main():
    src, k, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    rows = list(csv.DictReader(open(src, encoding="utf-8")))
    models = [c[len("rank_"):] for c in rows[0] if c.startswith("rank_")]
    S = {}
    for l in open(os.path.splitext(src)[0] + "_scores.jsonl", encoding="utf-8"):
        rec = json.loads(l)
        S[str(rec["id"])] = rec
    K = max(len(r["relevant"]) for r in S.values())
    fields = (["id", "question", "n_ctx", "init_rank"] + ["rank_" + m for m in models]
              + ["lat_" + m for m in models] + ["s1", "gap12", "gap15", "score_std"]
              + ["top1pos_" + m for m in models] + ["margin_" + m for m in models])
    with open(out, "w", newline="", encoding="utf-8") as f, \
            open(os.path.splitext(out)[0] + "_scores.jsonl", "w", encoding="utf-8") as g:
        w = csv.writer(f)
        w.writerow(fields)
        for r in rows:
            rec = S[str(r["id"])]
            rel = rec["relevant"][:k]
            n = len(rel)
            rs = np.array([float(x) for x in rec["retriever_scores"][:n]])
            line = [r["id"], r["question"], n, first_rel(list(range(n)), rel)]
            tops, margins, ranks = [], [], []
            for m in models:
                sc = np.array(rec["scores_" + m][:n], dtype=float)
                order = list(np.argsort(-sc, kind="stable"))
                ranks.append(first_rel(order, rel))
                tops.append(int(order[0]) + 1)
                ss = np.sort(sc)[::-1]
                margins.append("%.6f" % (ss[0] - ss[1] if n > 1 else 0.0))
            lats = ["%.2f" % (float(r["lat_" + m]) * n / float(len(rec["relevant"]))) for m in models]
            feats = [rs[0], rs[0] - rs[1], rs[0] - rs[min(4, n - 1)], float(np.std(rs))]
            w.writerow(line + ranks + lats + feats + tops + margins)
            new = dict(rec)
            new["relevant"] = rel
            new["retriever_scores"] = rec["retriever_scores"][:n]
            for m in models:
                new["scores_" + m] = rec["scores_" + m][:n]
            g.write(json.dumps(new) + "\n")
    print("Wrote %s (k = %d from K = %d; latency scaled by k/K)" % (out, k, K))


if __name__ == "__main__":
    main()
