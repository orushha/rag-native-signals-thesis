"""Does the cost ratio between the rerankers change the conclusions? (CPU, cached results)

On our V100, m3 costs about 13 times MiniLM per query; in the Adaptive Re-Ranking paper the ratio
is about 5. Quality (nDCG@10) does not depend on the ratio, only cost does. Two checks:
 1. Labels: the paper's utility labels on the pooled train set, with measured times and with m3's
    time scaled per dataset so that mean m3 time = r x mean MiniLM time (r = 5 and r = 20).
 2. Cost: each decision step's reranker cost in units of one m3 call, cost = MiniLM share / r +
    m3 share, from the call shares in results/e25_ar_pooled.txt, at the measured ratio and r = 5.
    (The Agreement rule and ReTriage run MiniLM first; the router runs one reranker only.)

Usage: python src/ar_cost_ratio.py
Python 3.6 compatible.
"""
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ar_replication as A  # noqa: E402

TRAIN = ["scifact", "nfcorpus", "fiqa", "msmarco"]
ALL = TRAIN + ["arguana", "quora", "dbpedia-entity", "fever"]


def label_shares(qs, ratio):
    """Share of BM25 / MiniLM / m3 labels when m3's time is scaled to `ratio` x MiniLM (None: measured)."""
    out = []
    scale = 1.0
    if ratio:
        scale = ratio * np.mean([q["lat_m"] for q in qs]) / np.mean([q["lat_b"] for q in qs])
    for q in qs:
        t = {"keep": 0.0, "minilm": q["lat_m"], "bge": q["lat_b"] * scale}
        tmax = max(t.values()) or 1.0
        u = {}
        for p in ("keep", "minilm", "bge"):
            m = q["met"][p]
            u[p] = (1 - A.LAM_PAPER) * (m["nDCG@10"] + m["MRR@10"]) / 2 + A.LAM_PAPER * (1 - t[p] / tmax)
        best = max(u.values())
        out.append(next(p for p in ("keep", "minilm", "bge") if u[p] == best))
    return [100.0 * out.count(p) / len(out) for p in ("keep", "minilm", "bge")]


ROW = re.compile(r"^(\S.*?)\s+(\d\.\d{3})\s+(\d\.\d{3})\s+([\d.]+)\s+([\d.]+)\s+(\d+)%\s+(\d+)%")


def shares(path):
    out, ds = {}, None
    for line in open(path):
        if line.startswith("== "):
            ds = line[3:].split(":")[0].strip()
            out[ds] = {}
        m = ROW.match(line)
        if m and ds:
            name = m.group(1).strip()
            for key in ("Always-MiniLM", "Always-m3", "Agreement rule", "Adaptive Re-Ranking", "ReTriage"):
                if name.startswith(key):
                    out[ds][key] = (float(m.group(2)), int(m.group(6)) / 100.0, int(m.group(7)) / 100.0)
    return out


def main():
    print("1. Utility labels on each train set (BM25 / MiniLM / m3 %), measured times vs m3 scaled to r x MiniLM")
    pooled = {k: [] for k in ("measured", 5, 20)}
    for ds in TRAIN:
        qs = A.load(ds, "train")
        r = np.mean([q["lat_b"] for q in qs]) / np.mean([q["lat_m"] for q in qs])
        row = []
        for key in ("measured", 5, 20):
            s = label_shares(qs, None if key == "measured" else key)
            pooled[key].append((len(qs), s))
            row.append("/".join("%.1f" % x for x in s))
        print("  %-9s measured ratio %4.1f:  measured %-16s  r=5 %-16s  r=20 %s" % (ds, r, row[0], row[1], row[2]))
    for key in ("measured", 5, 20):
        n = sum(x[0] for x in pooled[key])
        s = [sum(x[0] * x[1][i] for x in pooled[key]) / n for i in range(3)]
        print("  pooled    %-8s %s" % (key, "/".join("%.1f" % x for x in s)))

    print("\n2. Reranker cost per query in m3-call units (cost = MiniLM share / r + m3 share), nDCG@10 in brackets")
    sh = shares("results/e25_ar_pooled.txt")
    keys = ("Always-MiniLM", "Agreement rule", "ReTriage", "Adaptive Re-Ranking", "Always-m3")
    print("  %-15s %5s  %s" % ("dataset", "r", "  ".join("%-20s" % k for k in keys)))
    for ds in ALL:
        qs = A.load(ds, "dev" if ds == "msmarco" else "test")
        r_meas = np.mean([q["lat_b"] for q in qs]) / np.mean([q["lat_m"] for q in qs])
        for r in (r_meas, 5.0):
            cells = []
            for k in keys:
                nd, m, b = sh[ds][k]
                if k in ("Adaptive Re-Ranking",):
                    cost = m / r + b          # one reranker per query
                elif k == "Always-MiniLM":
                    cost = 1.0 / r
                elif k == "Always-m3":
                    cost = 1.0
                else:
                    cost = m / r + b          # MiniLM first, then m3 for a share of queries
                cells.append("%.2f (%.3f)" % (cost, nd))
            print("  %-15s %5.1f  %s" % (ds, r, "  ".join("%-20s" % c for c in cells)))


if __name__ == "__main__":
    main()
