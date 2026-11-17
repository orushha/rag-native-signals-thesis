"""RQ1: dump reranker demotions and promotions for manual inspection.

For every question where a reranker moves a relevant passage away from rank 1
(break) or into rank 1 (fix), write the question, answers, the retriever's top
passage and the reranker's top passage (title, text, relevant or not, whether the
title is the question's gold Wikipedia page), with scores.

Also writes a per-question metadata file (relation, popularity, gold page title,
whether each strategy's top-1 passage is from the gold page) so that the answer-string
label can be compared with a gold-page label.

Usage (HPC login node, no GPU needed)
  python3 src/inspect_demotions.py \
      --data data/selfrag/popqa_longtail.jsonl \
      --csv results/rerank_per_query_title.csv \
      --model bge-reranker-base
Writes results/rq1_<model>_cases.md and results/rq1_meta_<csvname>.csv.
Python 3.6 compatible.
"""
import argparse
import csv
import json
import os
import random

import numpy as np


def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def short(t, n=300):
    t = " ".join(str(t).split())
    return t if len(t) <= n else t[:n] + " ..."


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--csv", required=True)
    ap.add_argument("--model", default="bge-reranker-base")
    ap.add_argument("--k", type=int, default=10)
    ap.add_argument("--n-fixes", type=int, default=30, help="random sample of fixes for contrast")
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    data = {str(r.get("id")): r for r in load_jsonl(args.data)}
    rows = list(csv.DictReader(open(args.csv, encoding="utf-8")))
    scores_path = os.path.splitext(args.csv)[0] + "_scores.jsonl"
    scores = {str(r["id"]): r for r in load_jsonl(scores_path)}
    models = [c[len("rank_"):] for c in rows[0] if c.startswith("rank_")]

    out_dir = os.path.dirname(args.csv) or "."
    base = os.path.splitext(os.path.basename(args.csv))[0]

    # metadata + gold-page label
    meta_path = os.path.join(out_dir, "rq1_meta_%s.csv" % base)
    with open(meta_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "prop", "pop", "s_wiki_title", "gold_in_top10", "keep_top1_gold"]
                   + ["%s_top1_gold" % m for m in models])
        for r in rows:
            d = data[str(r["id"])]
            ctxs = d["ctxs"][: args.k]
            gold = str(d.get("s_wiki_title", "")).strip().lower()
            titles = [str(c.get("title", "")).strip().lower() for c in ctxs]
            rec = scores[str(r["id"])]
            line = [r["id"], d.get("prop", ""), d.get("pop", d.get("s_pop", "")), d.get("s_wiki_title", ""),
                    int(gold in titles), int(bool(titles) and titles[0] == gold)]
            for m in models:
                top = int(np.argmax(rec["scores_" + m]))
                line.append(int(titles[top] == gold))
            w.writerow(line)
    print("Wrote", meta_path)

    # cases
    m = args.model
    breaks, fixes = [], []
    for r in rows:
        i, b = int(r["init_rank"]), int(r["rank_" + m])
        if i == 1 and b != 1:
            breaks.append(r)
        elif i != 1 and b == 1:
            fixes.append(r)
    random.Random(args.seed).shuffle(fixes)

    def case(r, kind):
        d = data[str(r["id"])]
        rec = scores[str(r["id"])]
        ctxs = d["ctxs"][: args.k]
        s = np.array(rec["scores_" + m], dtype=float)
        order = list(np.argsort(-s, kind="stable"))
        gold = str(d.get("s_wiki_title", "")).strip().lower()
        first_rel = next((p for p, j in enumerate(order) if rec["relevant"][j]), None)
        L = ["### %s | id %s | %s" % (kind, r["id"], d.get("prop", "")),
             "",
             "**Q:** %s  " % d["question"],
             "**Answers:** %s  " % ", ".join(rec["answers"][:6]),
             "**Gold page:** %s | pop %s  " % (d.get("s_wiki_title", ""), d.get("pop", d.get("s_pop", ""))),
             "**Ranks of first relevant passage:** retriever %s, %s %s"
             % (r["init_rank"], m, r["rank_" + m]), ""]
        for label, j in [("Retriever top-1", 0), ("%s top-1 (retriever pos %d)" % (m, order[0] + 1), order[0])]:
            c = ctxs[j]
            L.append("- **%s** [%s%s] score %.3f: *%s* | %s" % (
                label, "relevant" if rec["relevant"][j] else "not relevant",
                ", gold page" if str(c.get("title", "")).strip().lower() == gold else "",
                s[j], c.get("title", ""), short(c.get("text", ""))))
        if first_rel is not None and order[first_rel] not in (0, order[0]):
            j = order[first_rel]
            c = ctxs[j]
            L.append("- **First relevant under %s (rank %d, retriever pos %d)** score %.3f: *%s* | %s" % (
                m, first_rel + 1, j + 1, s[j], c.get("title", ""), short(c.get("text", ""))))
        L += ["", "Why (fill in): ", "", "---", ""]
        return "\n".join(L)

    md_path = os.path.join(out_dir, "rq1_%s_cases.md" % m)
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("# RQ1 cases: %s on %s\n\n" % (m, args.csv))
        f.write("Breaks (retriever had a relevant passage at rank 1, %s does not): %d. "
                "Fixes: %d (random sample of %d shown).\n\n" % (m, len(breaks), len(fixes),
                                                                 min(args.n_fixes, len(fixes))))
        f.write("## Breaks\n\n")
        for r in breaks:
            f.write(case(r, "BREAK") + "\n")
        f.write("## Fixes (sample)\n\n")
        for r in fixes[: args.n_fixes]:
            f.write(case(r, "FIX") + "\n")
    print("Wrote", md_path, "| breaks:", len(breaks), "| fixes:", len(fixes))


if __name__ == "__main__":
    main()
