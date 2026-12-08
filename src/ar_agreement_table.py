"""Why the Agreement rule works: a 2 x 2 view per dataset (CPU, reads cached results only).

Groups: MiniLM's top passage equals BM25's top passage ("agree") or not ("disagree").
The rule calls m3 only in the disagree group. Per group: share of queries, how often m3 keeps
MiniLM's top passage, mean nDCG@10 of MiniLM and m3, and how often m3 is better / worse than
MiniLM for that query. If m3 rarely helps when BM25 and MiniLM agree, skipping it there is cheap.

Usage: python src/ar_agreement_table.py --ds scifact nfcorpus fiqa msmarco quora dbpedia-entity fever
Python 3.6 compatible.
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ar_replication as A  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ds", nargs="+", required=True)
    a = ap.parse_args()
    print("%-15s %-9s %6s %7s %8s %8s %8s %7s %7s" % ("dataset", "group", "share", "m3 same", "MiniLM",
                                                      "m3", "m3-Mini", "m3 >", "m3 <"))
    for ds in a.ds:
        test = A.load(ds, "dev" if ds == "msmarco" else "test")
        for name, agree in (("agree", True), ("disagree", False)):
            g = [q for q in test if (q["orders"]["minilm"][0] == 0) == agree]
            if not g:
                continue
            m = np.array([q["met"]["minilm"]["nDCG@10"] for q in g])
            b = np.array([q["met"]["bge"]["nDCG@10"] for q in g])
            same = np.mean([q["orders"]["bge"][0] == q["orders"]["minilm"][0] for q in g])
            print("%-15s %-9s %5.0f%% %6.0f%% %8.3f %8.3f %+8.3f %6.0f%% %6.0f%%"
                  % (ds, name, 100.0 * len(g) / len(test), 100 * same, m.mean(), b.mean(), (b - m).mean(),
                     100 * np.mean(b > m + 1e-9), 100 * np.mean(b < m - 1e-9)))


if __name__ == "__main__":
    main()
