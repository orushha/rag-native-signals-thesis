"""Adaptive Re-Ranking replication (Genc et al., ICTIR 2026), step 4: their router (GPU).

Their recipe (paper, Sec. 3.5): bert-base-uncased with a 3-label classification head, reads only the
query; labels = the option with the highest utility (Eq. 2, lambda 0.05, see ar_replication.py);
classes down-sampled to the smallest class; AdamW, learning rate 3e-5, 20 epochs; the epoch with the
best validation accuracy is kept. Not stated in the paper, chosen here: batch 32, queries truncated
and padded to 64 tokens.
Splits are the same as ReTriage's in ar_replication.py: per seed, 80% of the official train split to
learn and 20% to validate (stratified by WL1/WL2, same random_state), and the official test split
(dev for MS MARCO) to predict. So the router and ReTriage see exactly the same data.

Usage (GPU; see slurm/router_beir.sh and slurm/router_pooled.sh):
  python src/ar_router.py --ds scifact --out results/ar_router_scifact.jsonl
  python src/ar_router.py --train-ds scifact nfcorpus fiqa msmarco --test-ds scifact arguana \
      --out results/ar_router_pooled.jsonl     (one router on the pooled train splits)
Output: one JSON line per (seed, test query): seed, id, pred (keep / minilm / bge = m3), ms.
"""
import argparse
import json
import os
import sys
import time

import numpy as np
from sklearn.model_selection import train_test_split

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ar_replication as A  # noqa: E402

CLASSES = ["keep", "minilm", "bge"]


def splits(train, seed):
    """The same train/validation split as ar_replication.retriage."""
    strat = np.array([1 if q["wl"] == "WL2" else 0 for q in train])
    return train_test_split(np.arange(len(train)), test_size=0.2, random_state=seed, stratify=strat)


def downsample(idx, y, rng):
    groups = [idx[y[idx] == c] for c in range(3)]
    groups = [g for g in groups if len(g)]
    m = min(len(g) for g in groups)
    return np.sort(np.concatenate([rng.choice(g, m, replace=False) for g in groups]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ds", default="", help="one dataset: train on its train split, predict its test split")
    ap.add_argument("--train-ds", nargs="+", default=[], help="pooled: train on these datasets' train splits together")
    ap.add_argument("--test-ds", nargs="+", default=[], help="pooled: predict these datasets' test splits")
    ap.add_argument("--model", default="models/bert-base-uncased")
    ap.add_argument("--out", required=True)
    ap.add_argument("--epochs", type=int, default=20)
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    ap.add_argument("--dry-run", action="store_true", help="check data, labels and splits only (no model)")
    a = ap.parse_args()
    train_ds = a.train_ds or [a.ds]
    test_ds = a.test_ds or [a.ds]
    train = [q for d in train_ds for q in A.load(d, "train")]
    tests = [(d, A.load(d, "dev" if d == "msmarco" else "test")) for d in test_ds]
    y = np.array([CLASSES.index(A.best_util(q)) for q in train])
    print("train on %s: %d queries, labels keep/minilm/m3 = %s; test on %s"
          % ("+".join(train_ds), len(train), np.bincount(y, minlength=3), ", ".join(test_ds)), flush=True)
    if a.dry_run:
        for seed in a.seeds:
            tr, va = splits(train, seed)
            bal = downsample(np.array(tr), y, np.random.RandomState(seed))
            print("seed %d: learn %d, validate %d, balanced %d %s" % (seed, len(tr), len(va), len(bal),
                                                                     np.bincount(y[bal], minlength=3)))
        return

    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    tok = AutoTokenizer.from_pretrained(a.model)
    enc = lambda qs: tok([q["question"] for q in qs], padding="max_length", truncation=True,  # noqa: E731
                         max_length=64, return_tensors="pt")
    out = open(a.out, "w")   # one line per (seed, test dataset, query)
    for seed in a.seeds:
        torch.manual_seed(seed)
        rng = np.random.RandomState(seed)
        tr, va = splits(train, seed)
        bal = downsample(np.array(tr), y, rng)
        model = AutoModelForSequenceClassification.from_pretrained(a.model, num_labels=3).to(dev)
        opt = torch.optim.AdamW(model.parameters(), lr=3e-5)
        best, best_state = -1.0, None
        for ep in range(a.epochs):
            model.train()
            order = rng.permutation(bal)
            for b in range(0, len(order), 32):
                bi = order[b:b + 32]
                loss = model(**enc([train[i] for i in bi]).to(dev), labels=torch.tensor(y[bi]).to(dev)).loss
                opt.zero_grad()
                loss.backward()
                opt.step()
            model.eval()
            with torch.no_grad():
                pv = np.concatenate([model(**enc([train[i] for i in va[b:b + 256]]).to(dev)).logits.argmax(-1).cpu().numpy()
                                     for b in range(0, len(va), 256)])
            acc = float(np.mean(pv == y[va]))
            if acc > best:
                best, best_state = acc, {k: v.detach().clone() for k, v in model.state_dict().items()}
        model.load_state_dict(best_state)
        model.eval()
        for d, test in tests:
            for q in test:
                if dev.type == "cuda":
                    torch.cuda.synchronize()
                t0 = time.perf_counter()
                with torch.no_grad():
                    p = int(model(**enc([q]).to(dev)).logits.argmax(-1).item())
                if dev.type == "cuda":
                    torch.cuda.synchronize()
                out.write(json.dumps({"seed": seed, "ds": d, "id": q["id"], "pred": CLASSES[p],
                                      "ms": round((time.perf_counter() - t0) * 1000, 3)}) + "\n")
        print("seed %d: balanced train %d, best validation accuracy %.3f" % (seed, len(bal), best), flush=True)
    out.close()


if __name__ == "__main__":
    main()
