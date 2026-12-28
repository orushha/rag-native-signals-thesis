"""WL split of the questions by the retrieval result.

WL1 = queries where keep order (retriever top 10) has MRR@10 < 1 (relevant passage not at rank 1).
WL2 = queries where keep order has MRR@10 = 1.
Reports MRR@10, Hit@1, Recall@10 and nDCG@10 per strategy on ALL, WL1 and WL2,
from a *_scores.jsonl file written by rerank_eval.py. Recall@10 and nDCG@10 use
the candidate pool as the set of known relevant passages (pool recall).
Note: with a pool of 10, reranking cannot change Recall@10; use a pool of 20+.

Usage: python src/wl_split.py results/rerank_per_query_title_k20_scores.jsonl
"""
import json
import math
import sys

M = "scores_ms-marco-MiniLM-L-6-v2"
B = "scores_bge-reranker-base"


def metrics(order, rel, k=10):
    top = [rel[i] for i in order[:k]]
    total = sum(rel)
    mrr = 0.0
    for r, x in enumerate(top):
        if x:
            mrr = 1.0 / (r + 1)
            break
    recall = float(sum(top)) / total if total else 0.0
    dcg = sum(x / math.log2(r + 2) for r, x in enumerate(top))
    idcg = sum(1.0 / math.log2(r + 2) for r in range(min(total, k)))
    ndcg = dcg / idcg if idcg else 0.0
    return {"MRR@10": mrr, "Hit@1": 1.0 if top[0] else 0.0, "Recall@10": recall, "nDCG@10": ndcg}


def main(path):
    agg = {}
    calls = {"WL1": 0, "WL2": 0}
    n_rows = 0
    for line in open(path):
        r = json.loads(line)
        n_rows += 1
        rel = r["relevant"]
        n = len(rel)
        keep = list(range(n))
        mini = sorted(range(n), key=lambda i: -float(r[M][i]))
        bge = sorted(range(n), key=lambda i: -float(r[B][i]))
        casc = mini if mini[0] == 0 else bge
        wl = "WL2" if metrics(keep, rel)["MRR@10"] == 1.0 else "WL1"
        if mini[0] != 0:
            calls[wl] += 1
        for name, order in [("keep", keep), ("minilm", mini), ("bge", bge), ("cascade", casc)]:
            m = metrics(order, rel)
            for group in ("ALL", wl):
                d = agg.setdefault((group, name), {"n": 0})
                d["n"] += 1
                for key, val in m.items():
                    d[key] = d.get(key, 0.0) + val
    print("file:", path, "rows:", n_rows)
    for group in ("ALL", "WL1", "WL2"):
        for name in ("keep", "minilm", "bge", "cascade"):
            d = agg[(group, name)]
            n = d["n"]
            print("%-4s %-8s n=%5d  MRR@10 %.3f  Hit@1 %.3f  Recall@10 %.3f  nDCG@10 %.3f" % (
                group, name, n, d["MRR@10"] / n, d["Hit@1"] / n, d["Recall@10"] / n, d["nDCG@10"] / n))
    print("cascade BGE calls: WL1 %d, WL2 %d" % (calls["WL1"], calls["WL2"]))


if __name__ == "__main__":
    main(sys.argv[1])
