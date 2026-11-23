"""E13: Genc et al. (ICTIR 2026) style router, re-trained on my data (GPU, HPC).

Their decision step: bert-base-uncased with a 3-class head reads ONLY the question and picks
no reranker / MiniLM / BGE before anything runs. Labels: per question, the class with the best
utility = mean(nDCG@10, MRR@10) - lambda * latency (lambda = 0.05), classes down-sampled to the
smallest class; AdamW, lr 3e-5, 20 epochs, best epoch by validation accuracy. Their trained
router (BM25 top 50 on BEIR) does not fit my pipeline, so I re-train the same recipe on my labels.
Adaptation (to report): latency is in units of the mean BGE time, as in my own decider.

Splits match rl_decider.py (60/20/20 stratified by WL1/WL2, seeds 0 to 4), so the test questions
are the same. --train-data trains on another dataset's training split instead (transfer).

Usage (GPU node):
  python src/genc_router.py --data results/rerank_per_query_title_k20_scores.jsonl \
      --csv results/rerank_per_query_title_k20.csv --out results/genc_router_popqa.jsonl
Output: one JSON line per (seed, question in that seed's test split): seed, id, pred, ms.
"""
import argparse
import json
import time

import numpy as np
import torch
from sklearn.model_selection import train_test_split

import rl_decider as R

CLASSES = ["keep", "minilm", "bge"]


def labels(qs, lam, unit):
    y = []
    for q in qs:
        util = []
        for c in CLASSES:
            m = q["met"][c]
            ms = {"keep": 0.0, "minilm": q["lat_m"], "bge": q["lat_b"]}[c]
            util.append(0.5 * (m["nDCG@10"] + m["MRR@10"]) - lam * ms / unit)
        y.append(int(np.argmax(util)))  # ties go to the cheaper class (argmax takes the first)
    return np.array(y)


def downsample(idx, y, rng):
    groups = [idx[y[idx] == c] for c in range(3)]
    groups = [g for g in groups if len(g)]
    m = min(len(g) for g in groups)
    return np.concatenate([rng.choice(g, m, replace=False) for g in groups])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--csv", required=True)
    ap.add_argument("--train-data", default="")
    ap.add_argument("--train-csv", default="")
    ap.add_argument("--model", default="models/bert-base-uncased")
    ap.add_argument("--out", required=True)
    ap.add_argument("--lam", type=float, default=0.05)
    ap.add_argument("--epochs", type=int, default=20)
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    args = ap.parse_args()
    from transformers import AutoModelForSequenceClassification, AutoTokenizer
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    Q = R.load(args.data, args.csv, 0)
    T = R.load(args.train_data, args.train_csv, 0) if args.train_data else None
    strat = np.array([1 if q["wl"] == "WL2" else 0 for q in Q])
    tok = AutoTokenizer.from_pretrained(args.model)
    out = open(args.out, "w")
    for seed in args.seeds:
        torch.manual_seed(seed)
        rng = np.random.RandomState(seed)
        idx = np.arange(len(Q))
        tr, rest = train_test_split(idx, test_size=0.4, random_state=seed, stratify=strat)
        va, te = train_test_split(rest, test_size=0.5, random_state=seed, stratify=strat[rest])
        src = Q
        if T is not None:
            tstrat = np.array([1 if q["wl"] == "WL2" else 0 for q in T])
            tr, _ = train_test_split(np.arange(len(T)), test_size=0.4, random_state=seed, stratify=tstrat)
            src = T
        unit = float(np.mean([src[i]["lat_b"] for i in tr]))
        y_src = labels(src, args.lam, unit)
        y_q = labels(Q, args.lam, unit)
        tr_bal = downsample(np.array(tr), y_src, rng)
        print("seed", seed, "train labels", np.bincount(y_src[tr], minlength=3), "balanced", len(tr_bal), flush=True)
        model = AutoModelForSequenceClassification.from_pretrained(args.model, num_labels=3).to(dev)
        opt = torch.optim.AdamW(model.parameters(), lr=3e-5)
        enc = lambda qs: tok([q["question"] if "question" in q else "" for q in qs], padding="max_length",
                             truncation=True, max_length=64, return_tensors="pt")
        best, best_state = -1.0, None
        for ep in range(args.epochs):
            model.train()
            order = rng.permutation(tr_bal)
            for b in range(0, len(order), 32):
                bi = order[b:b + 32]
                x = enc([src[i] for i in bi]).to(dev)
                loss = model(**x, labels=torch.tensor(y_src[bi]).to(dev)).loss
                opt.zero_grad()
                loss.backward()
                opt.step()
            model.eval()
            with torch.no_grad():
                pv = model(**enc([Q[i] for i in va]).to(dev)).logits.argmax(-1).cpu().numpy()
            acc = float(np.mean(pv == y_q[va]))
            if acc > best:
                best = acc
                best_state = {k: v.detach().clone() for k, v in model.state_dict().items()}
        model.load_state_dict(best_state)
        model.eval()
        for i in te:
            if dev.type == "cuda":
                torch.cuda.synchronize()
            t0 = time.perf_counter()
            with torch.no_grad():
                p = int(model(**enc([Q[i]]).to(dev)).logits.argmax(-1).item())
            if dev.type == "cuda":
                torch.cuda.synchronize()
            out.write(json.dumps({"seed": seed, "id": Q[i]["id"], "pred": CLASSES[p],
                                  "ms": (time.perf_counter() - t0) * 1000}) + "\n")
        print("seed", seed, "best val acc", round(best, 3), flush=True)
    out.close()
    print("parameters", sum(p.numel() for p in model.parameters()))


if __name__ == "__main__":
    main()
