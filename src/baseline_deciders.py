"""E13: decision steps of other methods, run on my data (GPU, HPC).

Each compared paper has a "decision step" that decides whether the retrieved passages are good
enough. I run that step, as released by the authors, on the same questions and passages, and
store its per-question outputs and its own time. The CPU script compare_deciders.py then turns
the outputs into rerank-or-not decisions and the WL1 / WL2 tables.

Modes
-----
crag     CRAG retrieval evaluator (T5-large, 0.77B, fine-tuned by the CRAG authors on PopQA
         questions outside the 1,399 long-tail test set). Input "question [SEP] passage", one
         score per passage, as in CRAG's CRAG_Inference.py. Top 10 passages (CRAG uses 10).
selfrag  Self-RAG 7B critic tokens. For each of the top passages: P([Relevant]) /
         (P([Relevant]) + P([Irrelevant])) for the first token after
         "### Instruction:\\n{question}\\n\\n### Response:\\n[Retrieval]<paragraph>{title}\\n{text}</paragraph>",
         the same prompt and score as Self-RAG's run_short_form.py.

Usage (GPU node; see slurm/baseline_deciders.sh)
  python src/baseline_deciders.py crag    --data data/selfrag/popqa_longtail.jsonl --model models/crag_evaluator --out results/crag_scores_popqa.jsonl
  python src/baseline_deciders.py selfrag --data data/selfrag/popqa_longtail.jsonl --model models/selfrag_llama2_7b --out results/selfrag_isrel_popqa.jsonl
Output: one JSON line per question: id, question, scores (one per passage), ms (decision time).
Python 3.6 style; runs in env310 (torch, transformers, sentencepiece).
"""
import argparse
import json
import time

import torch

from rerank_eval import as_list, load_rows


def passages(r, k):
    ctxs = as_list(r.get("ctxs"))[:k]
    out = []
    for c in ctxs:
        if isinstance(c, dict):
            out.append((str(c.get("title", "")), str(c.get("text", ""))))
        else:
            out.append(("", str(c)))
    return out


def run_crag(args, rows, dev):
    from transformers import T5ForSequenceClassification, T5Tokenizer
    tok = T5Tokenizer.from_pretrained(args.model)
    model = T5ForSequenceClassification.from_pretrained(args.model, num_labels=1).to(dev).eval()
    if args.fp16:
        model = model.half()
    for r in rows:
        ps = passages(r, args.k)
        texts = ["%s [SEP] %s" % (r["question"], text) for _, text in ps]
        if dev.type == "cuda":
            torch.cuda.synchronize()
        t0 = time.perf_counter()
        enc = tok(texts, return_tensors="pt", padding="max_length", truncation=True, max_length=512).to(dev)
        with torch.no_grad():
            logits = model(**enc).logits.float().view(-1).tolist()
        if dev.type == "cuda":
            torch.cuda.synchronize()
        yield r, logits, (time.perf_counter() - t0) * 1000


def run_selfrag(args, rows, dev):
    from transformers import AutoModelForCausalLM, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(args.model, padding_side="left")
    if tok.pad_token is None:
        tok.pad_token = tok.unk_token
    model = AutoModelForCausalLM.from_pretrained(args.model, torch_dtype=torch.bfloat16).to(dev).eval()
    rel = tok.convert_tokens_to_ids("[Relevant]")
    irr = tok.convert_tokens_to_ids("[Irrelevant]")
    for r in rows:
        prompt = "### Instruction:\n%s\n\n### Response:\n" % r["question"]
        texts = [prompt + "[Retrieval]<paragraph>%s\n%s</paragraph>" % (t, x) for t, x in passages(r, args.k)]
        if dev.type == "cuda":
            torch.cuda.synchronize()
        t0 = time.perf_counter()
        enc = tok(texts, return_tensors="pt", padding=True).to(dev)
        with torch.no_grad():
            last = model(**enc).logits[:, -1, :].float()
        logp = torch.log_softmax(last, dim=-1)
        p_rel, p_irr = logp[:, rel].exp(), logp[:, irr].exp()
        scores = (p_rel / (p_rel + p_irr)).tolist()
        if dev.type == "cuda":
            torch.cuda.synchronize()
        yield r, scores, (time.perf_counter() - t0) * 1000


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["crag", "selfrag"])
    ap.add_argument("--data", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--k", type=int, default=10, help="passages scored per question (CRAG uses 10)")
    ap.add_argument("--fp16", action="store_true", help="CRAG only: half precision")
    ap.add_argument("--limit", type=int, default=0, help="first N questions only (quick test)")
    args = ap.parse_args()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print("device", dev, torch.cuda.get_device_name(0) if dev.type == "cuda" else "")
    rows = [r for r in load_rows(args.data)
            if as_list(r.get("ctxs")) and str(r.get("question", "")).strip()]  # same rule as rerank_eval.py
    if args.limit:
        rows = rows[:args.limit]
    fn = run_crag if args.mode == "crag" else run_selfrag
    n = 0
    with open(args.out, "w") as f:
        for r, scores, ms in fn(args, rows, dev):
            f.write(json.dumps({"id": r.get("id"), "question": r["question"], "scores": scores, "ms": ms}) + "\n")
            n += 1
            if n % 200 == 0:
                print(n, "done, last", round(ms, 1), "ms", flush=True)
    print("wrote", n, "questions to", args.out)


if __name__ == "__main__":
    main()
