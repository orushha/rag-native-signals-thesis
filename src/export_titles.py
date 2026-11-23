"""Export the titles of the top-k retrieved passages per question (for the RL decider, E11).

The decider's title signals (same-name entities, RQ1) need each passage's Wikipedia title.
The titles are only in the raw Self-RAG files on the HPC, so this script writes a small file
with them, in the same order and with the same skipping rule as rerank_eval.py, so passage i
here is passage i in the *_scores.jsonl files.

Usage (HPC login node, a few seconds, no GPU):
  python3 src/export_titles.py data/selfrag/popqa_longtail.jsonl results/titles_popqa_k20.jsonl
  python3 src/export_titles.py data/selfrag/triviaqa_test.jsonl results/titles_trivia_k20.jsonl
Python 3.6 compatible.
"""
import json
import sys

from rerank_eval import as_list, load_rows

K = 20


def main(src, out):
    n = 0
    with open(out, "w") as f:
        for r in load_rows(src):
            ctxs = as_list(r.get("ctxs"))[:K]
            if not ctxs or not str(r.get("question", "")).strip():
                continue  # same rule as rerank_eval.py
            titles = [str(c.get("title", "")) if isinstance(c, dict) else "" for c in ctxs]
            f.write(json.dumps({"id": r.get("id"), "question": r.get("question"), "titles": titles}) + "\n")
            n += 1
    print("wrote %d questions to %s" % (n, out))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
