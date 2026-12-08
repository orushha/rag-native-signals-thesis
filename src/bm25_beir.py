"""BM25 top-k for a BEIR dataset, as in Adaptive Re-Ranking (Genc et al., ICTIR 2026, Sec. 3).

Paper setup: BM25 with k1 = 1.2, b = 0.75 (defaults), English stemming, documents indexed as
title + text, top 50 candidates per query. The index is bm25s (in-memory, Lucene BM25 variant)
with the Snowball English stemmer (PyStemmer) and no stopword removal (none is stated); the paper's own index was a Python in-memory
inverted index with NLTK tokenisation, so first-stage scores can differ slightly.

Writes one JSON line per query that has qrels in the chosen split, in the same format as
beir_retrieve.py, so rerank_eval.py (--match qrels) and the decision scripts read it unchanged:
  {"id", "question", "answers": [], "gold_ids": [...], "qrels": {doc id: grade}, "split",
   "ctxs": [{"id","title","text","score"}]}       (qrels keep the grades, for graded nDCG@10)

Usage (CPU job, see slurm/bm25_beir.sh):
  python src/bm25_beir.py --beir-dir data/beir/nfcorpus --split test --k 50 \
      --out data/beir/nfcorpus_bm25_top50_test.jsonl
"""
import argparse
import csv
import json
import os
import random
import time

import bm25s
import Stemmer


def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def load_qrels(path):
    q = {}
    with open(path, encoding="utf-8") as f:
        reader = csv.reader(f, delimiter="\t")
        next(reader)  # header: query-id, corpus-id, score
        for row in reader:
            q.setdefault(row[0], {})[row[1]] = int(row[2])
    return q


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--beir-dir", required=True)
    ap.add_argument("--split", default="test")
    ap.add_argument("--k", type=int, default=50)
    ap.add_argument("--max-queries", type=int, default=0,
                    help="0 = all queries of the split; else a random sample of this size (seed 0)")
    ap.add_argument("--drop-self", action="store_true",
                    help="drop a candidate whose id equals the query id (BEIR's ignore_identical_ids; ArguAna, Quora)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--grades-out", default="",
                    help="optional small file: per query, the grade of each candidate and all judged grades (for graded nDCG)")
    a = ap.parse_args()

    t0 = time.time()
    docs = load_jsonl(os.path.join(a.beir_dir, "corpus.jsonl"))
    queries = {q["_id"]: q["text"] for q in load_jsonl(os.path.join(a.beir_dir, "queries.jsonl"))}
    qrels = load_qrels(os.path.join(a.beir_dir, "qrels", a.split + ".tsv"))
    print("docs %d, queries with qrels in %s: %d (%.0f s)" % (len(docs), a.split, len(qrels), time.time() - t0),
          flush=True)

    stemmer = Stemmer.Stemmer("english")
    texts = [(d.get("title", "") + " " + d.get("text", "")).strip() for d in docs]
    retriever = bm25s.BM25(k1=1.2, b=0.75)
    retriever.index(bm25s.tokenize(texts, stopwords=None, stemmer=stemmer))
    print("index built (%.0f s)" % (time.time() - t0), flush=True)

    qids = [q for q in qrels if q in queries]
    if a.max_queries and a.max_queries < len(qids):
        qids = sorted(random.Random(0).sample(sorted(qids), a.max_queries))
    q_tok = bm25s.tokenize([queries[q] for q in qids], stopwords=None, stemmer=stemmer)
    idx, scores = retriever.retrieve(q_tok, k=a.k + 1 if a.drop_self else a.k)

    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    n_hit = n_self = 0
    with open(a.out, "w", encoding="utf-8") as f:
        for i, qid in enumerate(qids):
            ctxs = []
            for j, s in zip(idx[i], scores[i]):
                d = docs[int(j)]
                if a.drop_self and d["_id"] == qid:
                    n_self += 1
                    continue
                ctxs.append({"id": d["_id"], "title": d.get("title", ""), "text": d.get("text", ""),
                             "score": float(s)})
            ctxs = ctxs[:a.k]
            gold = [d for d, r in qrels[qid].items() if r > 0]
            n_hit += any(c["id"] in gold for c in ctxs)
            f.write(json.dumps({"id": qid, "question": queries[qid], "answers": [], "gold_ids": gold,
                                "qrels": qrels[qid], "split": a.split, "ctxs": ctxs}) + "\n")
    if a.grades_out:
        cand = {}
        for l in open(a.out, encoding="utf-8"):
            r = json.loads(l)
            cand[r["id"]] = [r["qrels"].get(c["id"], 0) for c in r["ctxs"]]
        with open(a.grades_out, "w", encoding="utf-8") as f:
            for qid in qids:
                f.write(json.dumps({"id": qid, "grades": cand[qid],
                                    "judged": sorted((g for g in qrels[qid].values() if g > 0), reverse=True)}) + "\n")
    print("wrote %d queries to %s; relevant doc in top %d for %.1f%%; dropped %d self-matches (%.0f s)"
          % (len(qids), a.out, a.k, 100.0 * n_hit / max(len(qids), 1), n_self, time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
