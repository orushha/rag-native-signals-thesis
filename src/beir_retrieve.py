"""Dense retrieval for a BEIR dataset with Contriever, written in the PopQA/Self-RAG format.

Encodes the whole corpus (title + " " + text, mean pooling, as in the Contriever paper's
BEIR evaluation), encodes the test queries, takes the top-k by dot product and writes one
JSON line per query:

  {"id", "question", "answers": [], "gold_ids": [doc ids with qrel score > 0],
   "ctxs": [{"id", "title", "text", "score"}, ...]}   (k passages, best first)

so rerank_eval.py (--match qrels), depth_analysis.py and the router/cascade scripts run
on it unchanged.

Expects the BEIR folder layout: <dir>/corpus.jsonl, <dir>/queries.jsonl, <dir>/qrels/test.tsv.

Usage (GPU job; see slurm/retrieve_scifact.sh)
  python3 src/beir_retrieve.py --beir-dir data/beir/scifact --model models/contriever \
      --k 100 --out data/beir/scifact_contriever_top100.jsonl
Python 3.6 compatible.
"""
import argparse
import csv
import json
import os
import time

import numpy as np


def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def load_qrels(path):
    q = {}
    with open(path, encoding="utf-8") as f:
        reader = csv.reader(f, delimiter="\t")
        header = next(reader)
        if header[0].lower() not in ("query-id", "qid", "query_id"):
            q.setdefault(header[0], {})[header[1]] = int(header[2])
        for row in reader:
            if len(row) >= 3:
                q.setdefault(row[0], {})[row[1]] = int(row[2])
    return q


def encode(texts, tok, model, device, max_length, batch):
    import torch
    out = []
    for i in range(0, len(texts), batch):
        inp = tok(texts[i:i + batch], padding=True, truncation=True, max_length=max_length,
                  return_tensors="pt").to(device)
        with torch.no_grad():
            h = model(**inp).last_hidden_state
        m = inp["attention_mask"].unsqueeze(-1).float()
        emb = (h * m).sum(1) / m.sum(1)  # mean pooling (Contriever)
        out.append(emb.float().cpu().numpy())
        if (i // batch) % 50 == 0:
            print("  encoded %d / %d" % (min(i + batch, len(texts)), len(texts)), flush=True)
    return np.concatenate(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--beir-dir", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--k", type=int, default=100)
    ap.add_argument("--split", default="test")
    ap.add_argument("--out", required=True)
    ap.add_argument("--batch", type=int, default=64)
    args = ap.parse_args()

    import torch
    from transformers import AutoModel, AutoTokenizer
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print("Device:", device)

    corpus = load_jsonl(os.path.join(args.beir_dir, "corpus.jsonl"))
    queries = {str(q["_id"]): q["text"] for q in load_jsonl(os.path.join(args.beir_dir, "queries.jsonl"))}
    qrels = load_qrels(os.path.join(args.beir_dir, "qrels", args.split + ".tsv"))
    qids = [qid for qid in qrels if qid in queries]
    print("Corpus: %d docs | %s queries with qrels: %d" % (len(corpus), args.split, len(qids)))

    tok = AutoTokenizer.from_pretrained(args.model)
    model = AutoModel.from_pretrained(args.model).to(device).eval()
    print("Retriever:", args.model, "|", getattr(model.config, "_name_or_path", ""))

    t0 = time.time()
    doc_texts = [(str(d.get("title", "")) + " " + str(d.get("text", ""))).strip() for d in corpus]
    D = encode(doc_texts, tok, model, device, 512, args.batch)
    print("Corpus encoded in %.1f s" % (time.time() - t0))
    Q = encode([queries[q] for q in qids], tok, model, device, 512, args.batch)

    S = Q @ D.T
    k = min(args.k, S.shape[1])
    top = np.argsort(-S, axis=1)[:, :k]
    out_dir = os.path.dirname(args.out)
    if out_dir and not os.path.isdir(out_dir):
        os.makedirs(out_dir)
    recall = []
    with open(args.out, "w", encoding="utf-8") as f:
        for qi, qid in enumerate(qids):
            gold = [d for d, s in qrels[qid].items() if s > 0]
            ctxs = []
            for j in top[qi]:
                d = corpus[j]
                ctxs.append({"id": str(d["_id"]), "title": str(d.get("title", "")),
                             "text": str(d.get("text", "")), "score": float(S[qi, j])})
            ids = set(c["id"] for c in ctxs)
            recall.append(np.mean([g in ids for g in gold]) if gold else 0.0)
            f.write(json.dumps({"id": qid, "question": queries[qid], "answers": [],
                                "gold_ids": gold, "ctxs": ctxs}) + "\n")
    print("Wrote %d queries x %d passages to %s" % (len(qids), k, args.out))
    print("Mean recall of gold docs in top-%d: %.4f" % (k, float(np.mean(recall))))


if __name__ == "__main__":
    main()
