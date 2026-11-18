"""Step 2: baseline and reranking evaluation, one row per query.

Run on a GPU node, after inspect_popqa.py has confirmed the field names:
    srun --gpus=1 --mem=16G --time=01:00:00 python3 src/rerank_eval.py \
        --data data/popqa_longtail_w_gs.jsonl \
        --models models/ms-marco-MiniLM-L-6-v2 models/bge-reranker-base \
        --k 10 --out results/rerank_per_query.csv [--match word] [--with-title]

What it produces:
  1. results/rerank_per_query.csv: one row per query with the rank of the first
     answer-bearing passage before and after each reranker, plus latency.
     Every later number (matrices, bootstrap, router features) is computed
     from this one file, so all figures in the thesis trace back to it.
  2. A printed summary: Hit@1/5/10 and MRR per system, transition counts at
     rank 1, and a bootstrap 95% CI for the change in Hit@1.

Differences from the old run_matrix_eval.py:
  - Uses the real 'question' field and stops if it is missing (no 'subj' fallback).
  - Parses ctxs as JSON first, so true/false/null do not silently drop rows.
  - Counts and reports skipped rows.
  - Keeps queries with no hit in the top-k (rank 0) instead of dropping them.
Relevance label: an answer string appears in the passage text (case-insensitive).
--match chooses how strictly:
  substring (default): the answer appears anywhere in the passage. This is the
      PopQA convention, but it is lenient for very short answers ("US" matches
      "focus"); the script reports how many queries have an answer of 2
      characters or fewer.
  word: the answer must appear as a whole word, i.e. not preceded or followed
      by a letter, digit or underscore (regex (?<!\\w)answer(?!\\w), lowercase).
The chosen mode is printed at the start of the run.
Reranker input: by default the reranker sees only the passage text. With
--with-title it sees "<title>. <text>" (just the text if the title is empty).
Answer matching always uses the text only, so relevance labels are the same in
both settings and only the reranker scores change.
Python 3.6 compatible.
"""
import argparse
import ast
import csv
import json
import os
import re
import time

import numpy as np

os.environ["TRANSFORMERS_OFFLINE"] = "1"
os.environ["HF_HUB_OFFLINE"] = "1"


def as_list(val):
    if isinstance(val, list):
        return val
    if isinstance(val, str):
        for parser in (json.loads, ast.literal_eval):
            try:
                out = parser(val)
                if isinstance(out, list):
                    return out
            except Exception:
                pass
        return [val]
    return []


def load_rows(path):
    with open(path, encoding="utf-8") as f:
        first = f.readline()
    try:
        json.loads(first)
        with open(path, encoding="utf-8") as f:
            return [json.loads(l) for l in f if l.strip()]
    except ValueError:
        import pandas as pd
        return pd.read_csv(path, sep="\t").to_dict("records")


def get_answers(row):
    for key in ("answers", "possible_answers"):
        if key in row:
            return [str(a) for a in as_list(row[key]) if str(a).strip()]
    raise KeyError("No 'answers' or 'possible_answers' field; check inspect_popqa.py output.")


def passage_text(c):
    if isinstance(c, dict):
        return str(c.get("text", ""))
    return str(c)


def reranker_input(c, with_title=False):
    """Passage string given to the reranker: text, or "<title>. <text>" with --with-title."""
    text = passage_text(c)
    if not with_title or not isinstance(c, dict):
        return text
    title = c.get("title")
    title = "" if title is None else str(title).strip()
    return "%s. %s" % (title, text) if title else text


FEATS = ["s1", "gap12", "gap15", "score_std"]


def score_features(ctxs):
    """Retriever-score features for the router and the figures; empty strings if scores are missing."""
    try:
        sc = [float(c["score"]) for c in ctxs]
    except (KeyError, TypeError, ValueError):
        return dict((k, "") for k in FEATS)
    if len(sc) < 2:
        return dict((k, "") for k in FEATS)
    return {"s1": sc[0], "gap12": sc[0] - sc[1],
            "gap15": sc[0] - sc[min(4, len(sc) - 1)], "score_std": float(np.std(sc))}


MATCH_MODES = ("substring", "word", "qrels")
QREL_MARK = "@@relevant@@"  # qrels mode: passages listed in the row's gold_ids carry this marker


def answer_matcher(answers, mode="substring"):
    """Return a function text -> bool that is True if the text contains any answer.

    substring: plain lowercase substring test.
    word: lowercase whole-word test, (?<!\\w)answer(?!\\w).
    """
    answers_lower = [a.lower() for a in answers]
    if mode in ("substring", "qrels"):
        return lambda tl: any(a in tl for a in answers_lower)
    if mode == "word":
        patterns = [re.compile(r"(?<!\w)" + re.escape(a) + r"(?!\w)") for a in answers_lower]
        return lambda tl: any(p.search(tl) for p in patterns)
    raise ValueError("Unknown match mode: %r (expected one of %s)" % (mode, ", ".join(MATCH_MODES)))


def first_hit_rank(texts, answers, mode="substring"):
    """1-based rank of the first passage containing any answer; 0 if none."""
    contains = answer_matcher(answers, mode)
    for i, t in enumerate(texts):
        if contains(t.lower()):
            return i + 1
    return 0


def mrr(ranks):
    return float(np.mean([1.0 / r if r > 0 else 0.0 for r in ranks]))


def hit_at(ranks, k):
    return float(np.mean([1.0 if 0 < r <= k else 0.0 for r in ranks]))


def bootstrap_delta_hit1(base, new, n_boot=10000, seed=42):
    """Paired bootstrap CI for Hit@1(new) minus Hit@1(base)."""
    rng = np.random.RandomState(seed)
    b = np.array([1.0 if r == 1 else 0.0 for r in base])
    n = np.array([1.0 if r == 1 else 0.0 for r in new])
    diffs = []
    for _ in range(n_boot):
        idx = rng.randint(0, len(b), len(b))
        diffs.append(n[idx].mean() - b[idx].mean())
    return float(n.mean() - b.mean()), float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))


def load_model(path, device):
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(path, local_files_only=True)
    model = AutoModelForSequenceClassification.from_pretrained(path, local_files_only=True).to(device)
    model.eval()
    return tok, model


BATCH = 32  # pairs per forward pass; keeps k = 100 within an 8 GB GPU


def score_pairs(tok, model, device, query, texts):
    import torch
    out = []
    for i in range(0, len(texts), BATCH):
        chunk = texts[i:i + BATCH]
        inputs = tok([query] * len(chunk), chunk, padding=True, truncation=True,
                     max_length=512, return_tensors="pt").to(device)
        with torch.no_grad():
            logits = model(**inputs).logits
        if logits.shape[-1] > 1:  # some rerankers output two classes; use the 'relevant' one
            logits = logits[:, -1]
        out.append(logits.view(-1).float().cpu().numpy())
    return np.concatenate(out)


def main():
    import torch
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--models", nargs="+", required=True)
    ap.add_argument("--k", type=int, default=10)
    ap.add_argument("--out", default="results/rerank_per_query.csv")
    ap.add_argument("--batch", type=int, default=32, help="pairs per forward pass (lower for large rerankers)")
    ap.add_argument("--match", choices=MATCH_MODES, default="substring",
                    help="substring or word: answer string in the passage; qrels: passage id in the row's gold_ids (BEIR).")
    ap.add_argument("--with-title", action="store_true",
                    help="Give the reranker '<title>. <text>' instead of the text only. Labels still use the text only.")
    args = ap.parse_args()
    global BATCH
    BATCH = args.batch

    print("Answer matching:", args.match)
    print("Reranker input:", "title+text" if args.with_title else "text")
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print("Device:", device)
    rows = load_rows(args.data)
    if not str(rows[0].get("question", "")).strip():
        raise SystemExit("No 'question' field in the data. Stopping rather than scoring the entity name.")

    # Prepare queries once.
    queries, skipped, short_answer = [], 0, 0
    for r in rows:
        ctxs = as_list(r.get("ctxs"))[: args.k]
        if not ctxs or not str(r.get("question", "")).strip():
            skipped += 1
            continue
        if args.match == "qrels":
            # Relevance from human judgments: a passage is relevant if its id is in gold_ids.
            gold = set(str(x) for x in as_list(r.get("gold_ids")))
            answers = [QREL_MARK]
            texts = [QREL_MARK if isinstance(c, dict) and str(c.get("id")) in gold else ""
                     for c in ctxs]
        else:
            answers = get_answers(r)
            if any(len(a) <= 2 for a in answers):
                short_answer += 1
            texts = [passage_text(c) for c in ctxs]  # used for answer matching only
        q = {"id": r.get("id", len(queries)), "question": str(r["question"]),
             "answers": answers, "texts": texts,
             "rscores": [c.get("score") if isinstance(c, dict) else None for c in ctxs],
             "inputs": [reranker_input(c, args.with_title) for c in ctxs],
             "init_rank": first_hit_rank(texts, answers, args.match)}
        q.update(score_features(ctxs))
        queries.append(q)
    print("Rows in file: %d | scored: %d | skipped: %d" % (len(rows), len(queries), skipped))
    print("Queries with an answer of 2 characters or fewer (lenient matching risk):", short_answer)

    names = [os.path.basename(m.rstrip("/")) for m in args.models]
    for path, name in zip(args.models, names):
        tok, model = load_model(path, device)
        for q in queries:
            t0 = time.time()
            scores = score_pairs(tok, model, device, q["question"], q["inputs"])
            if device.type == "cuda":
                torch.cuda.synchronize()
            q["lat_" + name] = (time.time() - t0) * 1000.0
            order = np.argsort(-scores, kind="stable")
            q["rank_" + name] = first_hit_rank([q["texts"][i] for i in order], q["answers"], args.match)
            q["scores_" + name] = [float(x) for x in scores]
            q["top1pos_" + name] = int(order[0]) + 1  # retriever position of the reranker's top passage
            ss = np.sort(scores)[::-1]
            q["margin_" + name] = float(ss[0] - ss[1]) if len(ss) > 1 else 0.0
        del model
        if device.type == "cuda":
            torch.cuda.empty_cache()

    out_dir = os.path.dirname(args.out)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    fields = (["id", "question", "n_ctx", "init_rank"] + ["rank_" + n for n in names]
              + ["lat_" + n for n in names] + FEATS
              + ["top1pos_" + n for n in names] + ["margin_" + n for n in names])
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(fields)
        for q in queries:
            w.writerow([q["id"], q["question"], len(q["texts"]), q["init_rank"]]
                       + [q["rank_" + n] for n in names]
                       + ["%.2f" % q["lat_" + n] for n in names]
                       + [q[k] for k in FEATS]
                       + [q["top1pos_" + n] for n in names]
                       + ["%.6f" % q["margin_" + n] for n in names])
    print("Per-query results written to", args.out)

    # Per-passage scores and relevance flags, for cascades and manual inspection (RQ1).
    scores_path = os.path.splitext(args.out)[0] + "_scores.jsonl"
    with open(scores_path, "w", encoding="utf-8") as f:
        for q in queries:
            contains = answer_matcher(q["answers"], args.match)
            rec = {"id": q["id"], "question": q["question"], "answers": q["answers"],
                   "retriever_scores": q["rscores"],
                   "relevant": [1 if contains(t.lower()) else 0 for t in q["texts"]]}
            for n in names:
                rec["scores_" + n] = [round(x, 5) for x in q["scores_" + n]]
            f.write(json.dumps(rec) + "\n")
    print("Per-passage scores written to", scores_path)

    base = [q["init_rank"] for q in queries]
    print()
    print("%-28s %7s %7s %7s %7s" % ("System", "Hit@1", "Hit@5", "Hit@10", "MRR"))
    print("%-28s %7.4f %7.4f %7.4f %7.4f" % ("retriever order", hit_at(base, 1), hit_at(base, 5),
                                             hit_at(base, 10), mrr(base)))
    for n in names:
        rr = [q["rank_" + n] for q in queries]
        print("%-28s %7.4f %7.4f %7.4f %7.4f" % (n, hit_at(rr, 1), hit_at(rr, 5), hit_at(rr, 10), mrr(rr)))

    print()
    for n in names:
        rr = [q["rank_" + n] for q in queries]
        stable = sum(1 for b, a in zip(base, rr) if b == 1 and a == 1)
        demoted = sum(1 for b, a in zip(base, rr) if b == 1 and a != 1)
        promoted = sum(1 for b, a in zip(base, rr) if b > 1 and a == 1)
        neither = sum(1 for b, a in zip(base, rr) if b != 1 and a != 1)
        no_hit = sum(1 for b in base if b == 0)
        d, lo, hi = bootstrap_delta_hit1(base, rr)
        print("%s: stable@1=%d demoted=%d promoted=%d neither=%d (of which no hit in top-%d: %d)"
              % (n, stable, demoted, promoted, neither, args.k, no_hit))
        print("   change in Hit@1 = %+.4f, 95%% bootstrap CI [%+.4f, %+.4f]" % (d, lo, hi))
        if promoted == 0 and sum(1 for b in base if b > 1) > 50:
            print("   WARNING: zero promotions despite many queries with the answer below rank 1. Check the inputs.")


if __name__ == "__main__":
    main()
