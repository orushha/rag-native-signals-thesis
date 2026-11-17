"""E7 part 2, step 1: Contriever vectors of each question and its top-n retrieved passages.

Writes an .npz with
  ids : (N,) question ids as strings (same ids as the per-query CSVs)
  q   : (N, 768) question vectors
  p   : (N, n, 768) vectors of the first n passages in retriever order ("title text")
Mean pooling, as in Contriever. Only the retriever's own output is used, so these
inputs are available before any reranker runs.

Usage (GPU job in env310; see slurm/embed_router_inputs.sh)
  python src/embed_router_inputs.py --data data/selfrag/popqa_longtail.jsonl \
      --model models/contriever-msmarco --n 3 --out results/emb_popqa.npz
"""
import argparse
import json

import numpy as np
import torch
from transformers import AutoModel, AutoTokenizer


def encode(texts, tok, model, device, batch=64):
    out = []
    for i in range(0, len(texts), batch):
        inp = tok(texts[i:i + batch], padding=True, truncation=True, max_length=256,
                  return_tensors="pt").to(device)
        with torch.no_grad():
            h = model(**inp).last_hidden_state
        m = inp["attention_mask"].unsqueeze(-1).float()
        out.append(((h * m).sum(1) / m.sum(1)).float().cpu().numpy())
    return np.concatenate(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--n", type=int, default=3)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    tok = AutoTokenizer.from_pretrained(args.model)
    model = AutoModel.from_pretrained(args.model).to(device).eval()

    ids, qs, ps = [], [], []
    with open(args.data, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            ctxs = r.get("ctxs") or []
            if isinstance(ctxs, str):
                ctxs = json.loads(ctxs)
            ctxs = ctxs[: args.n]
            if len(ctxs) < args.n or not str(r.get("question", "")).strip():
                continue
            ids.append(str(r.get("id")))
            qs.append(str(r["question"]))
            ps.extend((str(c.get("title", "")) + " " + str(c.get("text", ""))).strip() for c in ctxs)
    print("Questions:", len(ids), "| device:", device, "| model:", args.model, flush=True)
    Q = encode(qs, tok, model, device)
    P = encode(ps, tok, model, device).reshape(len(ids), args.n, -1)
    np.savez_compressed(args.out, ids=np.array(ids), q=Q, p=P)
    print("Wrote", args.out, Q.shape, P.shape)


if __name__ == "__main__":
    main()
