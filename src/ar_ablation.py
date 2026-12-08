"""Which signals does ReTriage need? Ablation on the Adaptive Re-Ranking setup (CPU, cached results).

Variants of ReTriage's state (raw-score version, as in ar_replication.py):
  all        every signal (the normal ReTriage)
  score      only score values and gaps (no comparison between rankings)
  agreement  only comparisons between rankings: same top passage, where the retriever's top lands,
             top-3 overlap, rank correlation; gate 1 has none of these, so it gets a constant
             and learns one fixed choice
Training, lambda choice and seeds are as in ar_replication.retriage. In-domain: train on each
dataset's train split. With --train-ds: one pooled train set, test on all --ds (transfer).

Usage: python src/ar_ablation.py --ds scifact nfcorpus fiqa msmarco
       python src/ar_ablation.py --train-ds scifact nfcorpus fiqa msmarco --ds quora dbpedia-entity fever
Python 3.6 compatible.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ar_replication as A  # noqa: E402
import rl_decider as R  # noqa: E402

FULL = (R.feat_gate1, R.feat_gate2, R.feat_gate3)
# column indices of the raw-score state (rl_decider.feat_gate1/2/3, titles off)
# gate 1: 6 retriever score signals; gate 2 adds 9; gate 3 adds 7
SCORE = ([0, 1, 2, 3, 4, 5],
         [0, 1, 2, 3, 4, 5, 6, 7, 8, 14],
         [0, 1, 2, 3, 4, 5, 6, 7, 8, 14, 15, 16, 21])
AGREE = ([],
         [9, 10, 11, 12, 13],
         [9, 10, 11, 12, 13, 17, 18, 19, 20])


def use(cols):
    def pick(j):
        def f(q):
            patched = (R.feat_gate1, R.feat_gate2, R.feat_gate3)
            restore()   # the full gate-2/3 functions call the gate-1/2 functions by name
            x = FULL[j](q)
            R.feat_gate1, R.feat_gate2, R.feat_gate3 = patched
            return [x[i] for i in cols[j]] if cols[j] else [1.0]
        return f
    R.feat_gate1, R.feat_gate2, R.feat_gate3 = pick(0), pick(1), pick(2)


def restore():
    R.feat_gate1, R.feat_gate2, R.feat_gate3 = FULL


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ds", nargs="+", required=True)
    ap.add_argument("--train-ds", nargs="+", default=[])
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    a = ap.parse_args()
    pooled = [q for d in a.train_ds for q in A.load(d, "train")]
    print("%-15s %-10s %8s %8s %9s %7s %7s  lambdas" % ("dataset", "signals", "nDCG@10", "MRR@10",
                                                         "ms mean", "MiniLM", "m3"))
    tests = dict((ds, A.load(ds, "dev" if ds == "msmarco" else "test")) for ds in a.ds)
    for name, cols in (("all", None), ("score", SCORE), ("agreement", AGREE)):
        restore()
        if cols:
            use(cols)
        A._TRAINED.clear()   # a pooled train set is learned once per variant
        for ds in a.ds:
            if not pooled:
                A._TRAINED.clear()
            train = pooled or A.load(ds, "train")
            r, lams = A.retriage(train, tests[ds], a.seeds)
            print("%-15s %-10s %8.3f %8.3f %9.1f %6.0f%% %6.0f%%  %s"
                  % (ds, name, r[0], r[1], r[2], 100 * r[4], 100 * r[5], "/".join("%g" % l for l in lams)),
                  flush=True)
    restore()


if __name__ == "__main__":
    main()
