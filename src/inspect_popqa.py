"""Step 1: find out what the PopQA data file really contains.

Run on the login node (no GPU needed):
    python3 src/inspect_popqa.py data/popqa_longtail_w_gs.jsonl

It answers the questions that decide which numbers we can trust:
  - Is this the 1,399-query long-tail set or the full 14,267 set?
  - Is it JSON lines or TSV?
  - Is there a real 'question' field, or only 'subj'?
  - How many passages (ctxs) per query, and what fields do they have?
  - Are passages sorted by retriever score?
  - Do the passages look like Wikipedia hits, web results, or gold-subject pages?
Python 3.6 compatible.
"""
import ast
import json
import sys
from collections import Counter


def load_rows(path):
    """Try JSON lines first, then TSV. Returns (rows, format_name)."""
    with open(path, encoding="utf-8") as f:
        first = f.readline()
    try:
        json.loads(first)
        rows = []
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    rows.append(json.loads(line))
        return rows, "jsonl"
    except ValueError:
        import pandas as pd
        df = pd.read_csv(path, sep="\t")
        return df.to_dict("records"), "tsv"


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
    return None


def main(path):
    rows, fmt = load_rows(path)
    print("File format:", fmt)
    print("Number of rows:", len(rows))
    print("Fields in first row:", sorted(rows[0].keys()))
    print()

    has_q = sum(1 for r in rows if str(r.get("question", "")).strip())
    print("Rows with a non-empty 'question' field:", has_q)
    if has_q == 0:
        print("  WARNING: no 'question' field. A script that falls back to 'subj'"
              " would have scored passages against the entity name only.")
    print("Example question:", rows[0].get("question", "(none)"))
    for key in ("answers", "possible_answers", "obj"):
        if key in rows[0]:
            print("Example '%s':" % key, rows[0][key])
    print()

    n_ctx = Counter()
    unparsable = 0
    ctx_keys = Counter()
    sorted_ok = 0
    sorted_checked = 0
    for r in rows:
        ctxs = as_list(r.get("ctxs"))
        if ctxs is None:
            unparsable += 1
            continue
        n_ctx[len(ctxs)] += 1
        for c in ctxs:
            if isinstance(c, dict):
                ctx_keys.update(c.keys())
        scores = [c.get("score") for c in ctxs if isinstance(c, dict)]
        if scores and all(s is not None for s in scores):
            scores = [float(s) for s in scores]
            sorted_checked += 1
            if all(scores[i] >= scores[i + 1] for i in range(len(scores) - 1)):
                sorted_ok += 1

    print("Rows whose ctxs could not be parsed (silently skipped by the old script):", unparsable)
    print("Passages per query (count -> rows):", dict(sorted(n_ctx.items())))
    print("Fields inside passages (field -> times seen):", dict(ctx_keys))
    if sorted_checked:
        print("Rows with descending scores: %d of %d" % (sorted_ok, sorted_checked))
    else:
        print("No numeric 'score' field on passages: retriever order cannot be confirmed.")
    print()

    print("First query, all passages (title | score | first 80 chars):")
    ctxs = as_list(rows[0].get("ctxs")) or []
    for i, c in enumerate(ctxs):
        if isinstance(c, dict):
            print("  %2d. %s | %s | %s" % (i + 1, c.get("title", "-"), c.get("score", "-"),
                                         str(c.get("text", ""))[:80].replace("\n", " ")))
    print()
    print("Look at the list above: Wikipedia-style titles with scores suggest Contriever hits;"
          " missing scores or web-like text suggest added search results.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python3 src/inspect_popqa.py <path to data file>")
    main(sys.argv[1])
