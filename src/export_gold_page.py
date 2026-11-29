"""Export the gold Wikipedia page and popularity of every long-tail PopQA question (CPU, HPC).

Plain words: our "relevant" label says a passage contains an answer string. A stricter label is
"the passage comes from the question's own Wikipedia page" (the subject's page, s_wiki_title in
raw PopQA). This script joins the raw PopQA file with the Self-RAG long-tail file and writes, per
question: the gold page title, popularity (s_pop), relation (prop), and for each of the first k
retrieved passages whether its title is the gold page. The raw file lives only on the HPC, so
this runs there; the analysis is done afterwards on a laptop.

Python 3.6 compatible (runs in env/ or env310/).
Usage: python src/export_gold_page.py --raw data/popQA_raw_questions.tsv \
          --data data/selfrag/popqa_longtail.jsonl --k 20 --out results/popqa_gold_page_k20.jsonl
"""
import argparse
import csv
import json
import sys

csv.field_size_limit(sys.maxsize)


def norm(t):
    return " ".join(str(t).replace("_", " ").split()).lower()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="data/popQA_raw_questions.tsv")
    ap.add_argument("--data", default="data/selfrag/popqa_longtail.jsonl")
    ap.add_argument("--k", type=int, default=20)
    ap.add_argument("--out", default="results/popqa_gold_page_k20.jsonl")
    args = ap.parse_args()
    by_id, by_q = {}, {}
    with open(args.raw, encoding="utf-8") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    print("raw rows", len(rows), "columns", list(rows[0].keys()))
    for r in rows:
        if r.get("id"):
            by_id[str(r["id"])] = r
        by_q[" ".join(r["question"].split())] = r
    n, hit_id, hit_q, miss = 0, 0, 0, 0
    with open(args.data, encoding="utf-8") as f, open(args.out, "w", encoding="utf-8") as out:
        for line in f:
            d = json.loads(line)
            qid = str(d.get("id", ""))
            r = by_id.get(qid)
            if r is not None:
                hit_id += 1
            else:
                r = by_q.get(" ".join(d["question"].split()))
                if r is not None:
                    hit_q += 1
            n += 1
            if r is None:
                miss += 1
                continue
            gold = norm(r.get("s_wiki_title", ""))
            titles = [c.get("title", "") for c in d["ctxs"][:args.k]]
            out.write(json.dumps({
                "id": d.get("id"), "question": d["question"], "gold_title": r.get("s_wiki_title", ""),
                "s_pop": float(r["s_pop"]) if r.get("s_pop") not in (None, "") else None,
                "prop": r.get("prop", ""), "gold_rel": [1 if norm(t) == gold else 0 for t in titles],
            }) + "\n")
    print("questions", n, "matched by id", hit_id, "by question text", hit_q, "not matched", miss)
    print("wrote", args.out)


if __name__ == "__main__":
    main()
