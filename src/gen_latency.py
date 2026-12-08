"""E26: how long the generator takes per question, next to the reranker times of E20.

Plain words: the decision steps only save reranking time. Whether that matters for a whole RAG
query depends on how long the LLM takes to write the answer. This measures that on the same GPU
type (A30) and the same 200 PopQA questions as E20, with the RQ3 prompt (top-5 passages,
"title: text", greedy, at most 32 new tokens).

Per generator: median and mean ms per question (batch 1, 5 warm-up questions, cuda synchronised),
mean prompt tokens, mean new tokens, peak GPU memory. Loading is not timed.

Usage (GPU job in env310, see slurm/gen_latency.sh):
  python src/gen_latency.py --models models/Qwen2.5-7B-Instruct models/Qwen2.5-3B-Instruct --n 200
"""
import argparse
import json
import time

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

import generate_rq3
from generate_rq3 import prompt_for

LONG = ("Answer the question using the passages. Write a detailed answer of about 150 words that "
        "explains the answer and the evidence for it.")


def load_questions(path, n, top):
    items = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            ctxs = r["ctxs"] if not isinstance(r["ctxs"], str) else json.loads(r["ctxs"])
            items.append((r["question"], ctxs[:top]))
            if len(items) >= n:
                break
    return items


def time_generator(path, items, dtype, max_new, warm=5):
    dev = torch.device("cuda")
    tok = AutoTokenizer.from_pretrained(path)
    model = AutoModelForCausalLM.from_pretrained(path, torch_dtype=getattr(torch, dtype)).to(dev).eval()
    prompts = [prompt_for(tok, q, ps) for q, ps in items]

    def run(p):
        enc = tok(p, return_tensors="pt").to(dev)
        with torch.no_grad():
            out = model.generate(**enc, max_new_tokens=max_new, do_sample=False, pad_token_id=tok.eos_token_id)
        return enc["input_ids"].shape[1], out.shape[1] - enc["input_ids"].shape[1]

    for p in prompts[:warm]:
        run(p)
    torch.cuda.reset_peak_memory_stats()
    ts, n_in, n_out = [], [], []
    for p in prompts:
        torch.cuda.synchronize()
        t0 = time.perf_counter()
        a, b = run(p)
        torch.cuda.synchronize()
        ts.append((time.perf_counter() - t0) * 1000)
        n_in.append(a)
        n_out.append(b)
    peak = torch.cuda.max_memory_allocated() / 2 ** 20
    del model
    torch.cuda.empty_cache()
    return np.median(ts), np.mean(ts), np.mean(n_in), np.mean(n_out), peak


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/selfrag/popqa_longtail.jsonl")
    ap.add_argument("--models", nargs="+", required=True)
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--top", type=int, default=5, help="passages in the prompt (RQ3 used 5)")
    ap.add_argument("--dtype", default="bfloat16")
    ap.add_argument("--long", action="store_true", help="ask for a detailed answer of about 150 words (E30)")
    ap.add_argument("--max-new-tokens", type=int, default=32)
    ap.add_argument("--out", default="results/e26_gen_latency_a30.txt")
    a = ap.parse_args()
    if a.long:
        generate_rq3.SYSTEM = LONG   # prompt_for reads this module-level instruction
    items = load_questions(a.data, a.n, a.top)
    lines = ["GPU: %s; %d PopQA questions, top %d passages, greedy, max %d new tokens, batch 1, %s%s"
             % (torch.cuda.get_device_name(0), len(items), a.top, a.max_new_tokens, a.dtype,
                ", long answers" if a.long else ""),
             "%-28s %10s %10s %12s %10s %12s" % ("generator", "median ms", "mean ms", "prompt tok",
                                                  "new tok", "peak GPU MB")]
    print(lines[0], flush=True)
    for path in a.models:
        med, mean, n_in, n_out, peak = time_generator(path, items, a.dtype, a.max_new_tokens)
        lines.append("%-28s %10.1f %10.1f %12.0f %10.1f %12.0f" % (path.rstrip("/").split("/")[-1],
                                                                    med, mean, n_in, n_out, peak))
        print(lines[-1], flush=True)
    with open(a.out, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("wrote", a.out)


if __name__ == "__main__":
    main()
