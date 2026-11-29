"""E20: time and memory of every model on ONE GPU, the same questions, the same way.

Plain words: so far the times in the tables came from different machines (rerankers on an
RTX 2070, CRAG on a V100, Self-RAG on an A30, ReTriage on a laptop CPU). A reader cannot compare
those fairly. This job measures everything on one GPU in one run: how long each model takes per
question and how much GPU memory it needs (the supervisor asked for the memory of the decision
step). Nothing here changes any quality number.

Per model, on the first N PopQA questions (title + text, as in the main runs):
  MiniLM, BGE base, bge-reranker-v2-m3   score 20 passages (one question = one batch of 20)
  CRAG evaluator (T5-large)              scores 10 passages, max length 512 (as baseline_deciders.py)
  Self-RAG critic (Llama-2 7B, bf16)     scores 10 passages, and 1 passage (the gate reads the first)
  Genc et al. router (bert-base)         reads the question only, max length 64 (untrained head: time only)
  ReTriage                               the decision step (numpy, on this node's CPU), if sklearn is present
Measured: median and mean ms per question (after 5 warm-up questions, cuda synchronised), peak GPU
memory while scoring (torch.cuda.max_memory_allocated, includes the weights), parameter count.
Models are loaded one at a time and freed before the next.

Usage (on a GPU node, as a job): python src/latency_bench.py --n 200 --out results/e20_latency_<gpu>.txt
"""
import argparse
import gc
import os
import time

import numpy as np
import torch

from rerank_eval import as_list, load_rows, reranker_input


def sync(dev):
    if dev.type == "cuda":
        torch.cuda.synchronize()


def timed(dev, fn, items, warm=5):
    for it in items[:warm]:
        fn(it)
    if dev.type == "cuda":
        torch.cuda.reset_peak_memory_stats()
    ts = []
    for it in items:
        sync(dev)
        t0 = time.perf_counter()
        fn(it)
        sync(dev)
        ts.append((time.perf_counter() - t0) * 1000)
    peak = torch.cuda.max_memory_allocated() / 2 ** 20 if dev.type == "cuda" else float("nan")
    return float(np.median(ts)), float(np.mean(ts)), peak


def n_params(model):
    return sum(p.numel() for p in model.parameters())


def free(*objs):
    for o in objs:
        del o
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()


def bench_reranker(path, rows, dev, k=20):
    from transformers import AutoModelForSequenceClassification, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(path, local_files_only=True)
    model = AutoModelForSequenceClassification.from_pretrained(path, local_files_only=True).to(dev).eval()

    def fn(r):
        texts = [reranker_input(c, True) for c in as_list(r["ctxs"])[:k]]
        enc = tok([r["question"]] * len(texts), texts, padding=True, truncation=True, max_length=512,
                  return_tensors="pt").to(dev)
        with torch.no_grad():
            model(**enc)
    out = timed(dev, fn, rows) + (n_params(model),)
    free(model, tok)
    return out


def bench_crag(path, rows, dev, k=10):
    from transformers import T5ForSequenceClassification, T5Tokenizer
    tok = T5Tokenizer.from_pretrained(path)
    model = T5ForSequenceClassification.from_pretrained(path, num_labels=1).to(dev).eval()

    def fn(r):
        texts = ["%s [SEP] %s" % (r["question"], c.get("text", "")) for c in as_list(r["ctxs"])[:k]]
        enc = tok(texts, return_tensors="pt", padding="max_length", truncation=True, max_length=512).to(dev)
        with torch.no_grad():
            model(**enc)
    out = timed(dev, fn, rows) + (n_params(model),)
    free(model, tok)
    return out


def bench_selfrag(path, rows, dev, ks=(10, 1)):
    from transformers import AutoModelForCausalLM, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(path, padding_side="left")
    if tok.pad_token is None:
        tok.pad_token = tok.unk_token
    model = AutoModelForCausalLM.from_pretrained(path, torch_dtype=torch.bfloat16).to(dev).eval()
    res = []
    for k in ks:
        def fn(r):
            prompt = "### Instruction:\n%s\n\n### Response:\n" % r["question"]
            texts = [prompt + "[Retrieval]<paragraph>%s\n%s</paragraph>" % (c.get("title", ""), c.get("text", ""))
                     for c in as_list(r["ctxs"])[:k]]
            enc = tok(texts, return_tensors="pt", padding=True).to(dev)
            with torch.no_grad():
                model(**enc).logits[:, -1, :]
        res.append(timed(dev, fn, rows) + (n_params(model),))
    free(model, tok)
    return res


def bench_genc(path, rows, dev):
    from transformers import AutoModelForSequenceClassification, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(path)
    model = AutoModelForSequenceClassification.from_pretrained(path, num_labels=3).to(dev).eval()

    def fn(r):
        enc = tok([r["question"]], padding="max_length", truncation=True, max_length=64, return_tensors="pt").to(dev)
        with torch.no_grad():
            model(**enc)
    out = timed(dev, fn, rows) + (n_params(model),)
    free(model, tok)
    return out


def bench_retriage(n):
    try:
        import rl_decider as R
    except ImportError as e:
        return None, "rl_decider not importable here (%s)" % e
    R.USE_TITLES = True
    Q = R.load("results/rerank_per_query_title_k20_scores.jsonl", "results/rerank_per_query_title_k20.csv", 0,
               "results/titles_popqa_k20.jsonl")
    d = R.FallbackDecider(Q[200:], 0.02, "MRR@10", 0)
    us = R.time_decider(d, Q[:n])  # microseconds per question (rl_decider.time_decider)
    return us / 1000.0, "653 parameters (numpy, CPU)"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/selfrag/popqa_longtail.jsonl")
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--models", default="models")
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    gpu = torch.cuda.get_device_name(0) if dev.type == "cuda" else "CPU"
    rows = load_rows(args.data)[:args.n]
    M = lambda n: os.path.join(args.models, n)
    L = []
    p = L.append
    p("E20 time and memory on one GPU | %s | %d PopQA questions (+5 warm-up), title + text, one question per batch"
      % (gpu, len(rows)))
    p("%-46s %10s %10s %12s %12s" % ("model (what it reads)", "median ms", "mean ms", "peak MB", "params"))

    def row(name, r):
        med, mean, peak, par = r
        p("%-46s %10.1f %10.1f %12.0f %12s" % (name, med, mean, peak, "{:,}".format(par)))
        print(L[-1], flush=True)

    for name, path in (("MiniLM reranker (20 passages)", "ms-marco-MiniLM-L-6-v2"),
                       ("BGE base reranker (20 passages)", "bge-reranker-base"),
                       ("bge-reranker-v2-m3 (20 passages)", "bge-reranker-v2-m3")):
        if os.path.isdir(M(path)):
            row(name, bench_reranker(M(path), rows, dev))
        else:
            p("%-46s not found: %s" % (name, M(path)))
    if os.path.isdir(M("crag_evaluator")):
        row("CRAG evaluator, T5-large (10 passages)", bench_crag(M("crag_evaluator"), rows, dev))
    if os.path.isdir(M("bert-base-uncased")):
        row("Genc et al. router, bert-base (question)", bench_genc(M("bert-base-uncased"), rows, dev))
    if os.path.isdir(M("selfrag_llama2_7b")):
        r10, r1 = bench_selfrag(M("selfrag_llama2_7b"), rows, dev)
        row("Self-RAG critic, 7B bf16 (10 passages)", r10)
        row("Self-RAG critic, 7B bf16 (1 passage, the gate)", r1)
    ms, note = bench_retriage(len(rows))
    p("%-46s %10s %10s %12s %12s" % ("ReTriage decision step (CPU)", "%.3f" % ms if ms is not None else "-", "",
                                     "0 (CPU)", note))
    text = "\n".join(L)
    print(text)
    if args.out:
        with open(args.out, "w") as f:
            f.write(text + "\n")


if __name__ == "__main__":
    main()
