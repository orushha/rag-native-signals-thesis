"""Why does the query-only router fail on some datasets? Error analysis (CPU, cached results).

For each test query, the best option by the paper's utility label (No reranking, MiniLM or m3;
ties to the cheaper) is compared with the router's prediction (pooled router, 5 seeds). Reports
per dataset: the share of each best option, the share the router predicts, router accuracy, a
confusion matrix (rows: best option, columns: predicted, % of queries, mean over seeds), and the
nDCG@10 lost against the best option, split by the kind of error.

Usage: python src/ar_router_errors.py --pooled results/ar_router_pooled.jsonl \
           --ds scifact nfcorpus fiqa msmarco arguana quora dbpedia-entity fever
Python 3.6 compatible.
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ar_replication as A  # noqa: E402

OPTS = ["keep", "minilm", "bge"]
NAME = {"keep": "BM25", "minilm": "MiniLM", "bge": "m3"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pooled", required=True)
    ap.add_argument("--ds", nargs="+", required=True)
    a = ap.parse_args()
    preds = {}
    for line in open(a.pooled):
        r = json.loads(line)
        preds.setdefault(r["ds"], {}).setdefault(r.get("seed", 0), {})[str(r["id"])] = r["pred"]
    print("%-15s %-22s %-22s %5s  %s" % ("dataset", "best (BM25/Mini/m3 %)", "predicted (%)", "acc",
                                        "nDCG@10 lost vs best: too cheap / too dear"))
    for ds in a.ds:
        test = A.load(ds, "dev" if ds == "msmarco" else "test")
        best = [A.best_util(q) for q in test]
        conf = np.zeros((3, 3))
        acc, cheap, dear = [], [], []
        for p in preds[ds].values():
            c = np.zeros((3, 3))
            lc = ld = 0.0
            for q, b in zip(test, best):
                y = p[str(q["id"])]
                c[OPTS.index(b), OPTS.index(y)] += 1
                loss = q["met"][b]["nDCG@10"] - q["met"][y]["nDCG@10"]
                if OPTS.index(y) < OPTS.index(b):
                    lc += loss
                elif OPTS.index(y) > OPTS.index(b):
                    ld += loss
            conf += c / len(test)
            acc.append(np.trace(c) / len(test))
            cheap.append(lc / len(test))
            dear.append(ld / len(test))
        conf = 100 * conf / len(preds[ds])
        bs = [100.0 * best.count(o) / len(best) for o in OPTS]
        ps = list(conf.sum(0))
        print("%-15s %-22s %-22s %4.0f%%  %+.3f / %+.3f" % (
            ds, "/".join("%.0f" % x for x in bs), "/".join("%.0f" % x for x in ps), 100 * np.mean(acc),
            np.mean(cheap), np.mean(dear)))
        # does the prediction depend on the query? share sent to m3 when m3 is best vs when it is not;
        # equal shares mean the router picks m3 at a rate that ignores which option the query needs
        m3_if_best = conf[2, 2] / max(conf[2].sum(), 1e-9)
        m3_if_not = (conf[0, 2] + conf[1, 2]) / max(conf[0].sum() + conf[1].sum(), 1e-9)
        rr_if_best = (conf[1, 1] + conf[1, 2] + conf[2, 1] + conf[2, 2]) / max(conf[1].sum() + conf[2].sum(), 1e-9)
        rr_if_not = (conf[0, 1] + conf[0, 2]) / max(conf[0].sum(), 1e-9)
        print("    sent to m3: %.0f%% of queries where m3 is best, %.0f%% of the others; "
              "reranked at all: %.0f%% where reranking is best, %.0f%% where BM25 is best"
              % (100 * m3_if_best, 100 * m3_if_not, 100 * rr_if_best, 100 * rr_if_not))
        for i, o in enumerate(OPTS):
            print("    best %-6s -> predicted BM25 %5.1f%%  MiniLM %5.1f%%  m3 %5.1f%%" % (
                NAME[o], conf[i, 0], conf[i, 1], conf[i, 2]))


if __name__ == "__main__":
    main()
