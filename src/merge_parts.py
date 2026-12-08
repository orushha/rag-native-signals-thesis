"""Merge reranking results that were computed in parts (E31): the per-query CSVs (one header) and the
per-passage score files. Queries are matched by id later, so the order does not matter.

Usage: python src/merge_parts.py --parts results/ar_msmarco50k_part0{0..4}_bm25_k50_train.csv \
           --out results/ar_msmarco50k_bm25_k50_train.csv
Python 3.6 compatible.
"""
import argparse
import os


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--parts", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    n = 0
    with open(a.out, "w") as f:
        for i, p in enumerate(a.parts):
            lines = open(p).read().splitlines()
            f.write("\n".join(lines if i == 0 else lines[1:]) + "\n")
            n += len(lines) - 1
    m = 0
    with open(os.path.splitext(a.out)[0] + "_scores.jsonl", "w") as f:
        for p in a.parts:
            for line in open(os.path.splitext(p)[0] + "_scores.jsonl"):
                if line.strip():
                    f.write(line if line.endswith("\n") else line + "\n")
                    m += 1
    if n != m:
        raise SystemExit("rows differ: %d in the CSVs, %d in the score files" % (n, m))
    print("merged %d parts: %d queries -> %s" % (len(a.parts), n, a.out))


if __name__ == "__main__":
    main()
