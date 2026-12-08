"""E30: BM25 retrieval time per query, one query at a time (CPU), with the settings of bm25_beir.py.

Plain words: the time table of the thesis has the rerankers and the generator but not the
retriever. This times BM25 (bm25s, Snowball stemming, title + text, k1 = 1.2, b = 0.75, top 50) for
single queries on BEIR corpora of different sizes: tokenising the query and retrieving its top 50,
200 test queries after 5 warm-up queries. Building the index is not timed (it is done once).

Usage (CPU part of slurm/e30_timing.sh):
  python src/retrieval_latency.py --dsets fiqa quora --out results/e30_retrieval_latency.txt
"""
import argparse
import json
import os
import random
import time

import bm25s
import numpy as np
import Stemmer


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dsets", nargs="+", default=["fiqa", "quora"])
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--out", default="results/e30_retrieval_latency.txt")
    a = ap.parse_args()
    stemmer = Stemmer.Stemmer("english")
    lines = ["BM25 retrieval per query (bm25s, top 50, one query at a time, %d queries, CPU)" % a.n,
             "%-10s %12s %12s %12s" % ("dataset", "documents", "median ms", "mean ms")]
    print(lines[0], flush=True)
    for ds in a.dsets:
        d = os.path.join("data/beir", ds)
        docs = [json.loads(l) for l in open(os.path.join(d, "corpus.jsonl"), encoding="utf-8") if l.strip()]
        texts = [(x.get("title", "") + " " + x.get("text", "")).strip() for x in docs]
        retriever = bm25s.BM25(k1=1.2, b=0.75)
        retriever.index(bm25s.tokenize(texts, stopwords=None, stemmer=stemmer, show_progress=False),
                        show_progress=False)
        qs = [json.loads(l)["text"] for l in open(os.path.join(d, "queries.jsonl"), encoding="utf-8") if l.strip()]
        qs = random.Random(0).sample(qs, min(a.n + 5, len(qs)))
        ts = []
        for i, q in enumerate(qs):
            t0 = time.perf_counter()
            tok = bm25s.tokenize([q], stopwords=None, stemmer=stemmer, show_progress=False)
            retriever.retrieve(tok, k=min(50, len(docs)), show_progress=False)
            if i >= 5:
                ts.append((time.perf_counter() - t0) * 1000)
        lines.append("%-10s %12d %12.1f %12.1f" % (ds, len(docs), np.median(ts), np.mean(ts)))
        print(lines[-1], flush=True)
    with open(a.out, "w") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
