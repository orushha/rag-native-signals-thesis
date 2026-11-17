"""RQ3: answer accuracy and time when a generator reads the top passages of each strategy.

For every question and strategy (keep = retriever order, cheap reranker, expensive reranker,
agreement cascade) the top-n passages ("title: text") are put into one prompt; an
instruction-tuned LLM answers in a few words (greedy decoding). Accuracy follows the PopQA /
Self-RAG convention: correct if any gold answer alias appears in the generated answer
(lowercase substring); a strict whole-word version is reported too.

Strategies that give the same top-n passage list for a question share one generation
(cached), and the reported generator time per question is still each strategy's own
(measured per generation call, divided by its batch size).

Inputs: the dataset file (passages, answers) and the per-passage scores file written by
rerank_eval.py (*_scores.jsonl), from which every strategy's order is rebuilt.

Usage (GPU job in env310; see slurm/rq3_generate.sh)
  python src/generate_rq3.py --data data/selfrag/popqa_longtail.jsonl \
      --scores results/rerank_per_query_title_scores.jsonl \
      --model models/Qwen2.5-7B-Instruct --n 5 --k 10 --out results/rq3_popqa_qwen7b.jsonl
"""
import argparse
import json
import re
import time

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

SYSTEM = ("Answer the question using the passages. Reply with only the answer, a few words, "
          "no explanation. If the passages do not contain the answer, give your best guess.")


def prompt_for(tok, question, passages):
    ctx = "\n\n".join("[%d] %s: %s" % (i + 1, p.get("title", ""), p.get("text", ""))
                      for i, p in enumerate(passages))
    msgs = [{"role": "system", "content": SYSTEM},
            {"role": "user", "content": "Passages:\n%s\n\nQuestion: %s\nAnswer:" % (ctx, question)}]
    return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)


def correct(gen, answers, strict=False):
    g = gen.lower()
    for a in answers:
        a = str(a).lower().strip()
        if not a:
            continue
        if strict:
            if re.search(r"(?<!\w)" + re.escape(a) + r"(?!\w)", g):
                return True
        elif a in g:
            return True
    return False


def orders(rec, cheap, exp, n):
    keep = list(range(len(rec["relevant"])))
    oc = list(np.argsort(-np.array(rec["scores_" + cheap]), kind="stable"))
    oe = list(np.argsort(-np.array(rec["scores_" + exp]), kind="stable"))
    casc = oc if oc[0] == 0 else oe  # agreement rule
    return {"keep": keep[:n], "cheap": [int(i) for i in oc[:n]],
            "exp": [int(i) for i in oe[:n]], "cascade": [int(i) for i in casc[:n]]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--scores", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--n", type=int, default=5, help="passages given to the generator")
    ap.add_argument("--k", type=int, default=10, help="candidate depth the rerankers saw")
    ap.add_argument("--cheap", default="ms-marco-MiniLM-L-6-v2")
    ap.add_argument("--exp", default="bge-reranker-base")
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--limit", type=int, default=0, help="first N questions only (testing)")
    ap.add_argument("--dtype", default="bfloat16", choices=["bfloat16", "float16"],
                    help="float16 for GPUs without bfloat16 support (V100, RTX 8000)")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    scores = {}
    with open(args.scores, encoding="utf-8") as f:
        for l in f:
            r = json.loads(l)
            scores[str(r["id"])] = r
    items = []
    with open(args.data, encoding="utf-8") as f:
        for l in f:
            r = json.loads(l)
            sid = str(r.get("id"))
            if sid not in scores:
                continue
            ctxs = r["ctxs"] if not isinstance(r["ctxs"], str) else json.loads(r["ctxs"])
            rec = dict(scores[sid])
            for key in ("relevant", "scores_" + args.cheap, "scores_" + args.exp):
                rec[key] = rec[key][: args.k]
            answers = r.get("answers") or r.get("possible_answers") or []
            if isinstance(answers, str):
                answers = json.loads(answers)
            items.append((sid, r["question"], answers, ctxs[: args.k], orders(rec, args.cheap, args.exp, args.n)))
            if args.limit and len(items) >= args.limit:
                break
    print("Questions:", len(items), flush=True)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    tok = AutoTokenizer.from_pretrained(args.model)
    tok.padding_side = "left"
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(args.model, torch_dtype=getattr(torch, args.dtype)).to(device).eval()
    print("Generator:", args.model, "| device:", device, flush=True)

    # unique (question, passage-list) jobs
    jobs, key_of = [], {}
    for sid, q, ans, ctxs, ords in items:
        for strat, o in ords.items():
            key = (sid, tuple(o))
            if key not in key_of:
                key_of[key] = len(jobs)
                jobs.append((sid, prompt_for(tok, q, [ctxs[i] for i in o])))
    print("Unique generations:", len(jobs), "for", 4 * len(items), "strategy slots", flush=True)

    gens, secs = [None] * len(jobs), [0.0] * len(jobs)
    for b in range(0, len(jobs), args.batch):
        chunk = jobs[b:b + args.batch]
        enc = tok([p for _, p in chunk], return_tensors="pt", padding=True).to(device)
        t0 = time.time()
        with torch.no_grad():
            out = model.generate(**enc, max_new_tokens=32, do_sample=False, pad_token_id=tok.pad_token_id)
        if device.type == "cuda":
            torch.cuda.synchronize()
        dt = (time.time() - t0) / len(chunk)
        texts = tok.batch_decode(out[:, enc["input_ids"].shape[1]:], skip_special_tokens=True)
        for i, t in enumerate(texts):
            gens[b + i] = t.strip().split("\n")[0]
            secs[b + i] = dt
        if (b // args.batch) % 20 == 0:
            print("  generated %d / %d" % (min(b + args.batch, len(jobs)), len(jobs)), flush=True)

    acc = {s: [] for s in ("keep", "cheap", "exp", "cascade")}
    with open(args.out, "w", encoding="utf-8") as f:
        for sid, q, ans, ctxs, ords in items:
            rec = {"id": sid, "question": q, "answers": ans}
            for strat, o in ords.items():
                j = key_of[(sid, tuple(o))]
                rec[strat] = {"passages": o, "answer": gens[j], "gen_s": round(secs[j], 4),
                              "correct": correct(gens[j], ans), "correct_strict": correct(gens[j], ans, True)}
                acc[strat].append(rec[strat]["correct"])
            f.write(json.dumps(rec) + "\n")
    for s, v in acc.items():
        print("%-8s accuracy %.4f" % (s, float(np.mean(v))))
    print("Wrote", args.out)


if __name__ == "__main__":
    main()
