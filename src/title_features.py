"""Per-question title features from the retrieved top-k (RQ1 finding: same-name entities).

RQ1 showed that most real demotions are same-name entity confusion, e.g. top-10 holds
"Fire (Rodgers novel)" and "Fire (Cashore novel)". These features measure that ambiguity
from the candidate titles only, so they are available before any reranker runs.

base(title) = title with a trailing " (...)" removed, lowercased; also cut at ", " so that
"Tina, West Virginia" -> "tina".

Features
  n_pages          distinct titles in top-k
  n_bases          distinct base names in top-k
  top1_paren       retriever top-1 title has a "(...)" qualifier
  same_base_top1   other distinct titles in top-k sharing the top-1 title's base name
  max_same_base    largest group of distinct titles sharing one base name
  top1_page_share  share of top-k passages from the same page as the top-1 passage

Usage (HPC login node, seconds)
  python3 src/title_features.py data/selfrag/popqa_longtail.jsonl results/title_feats_popqa.csv
  python3 src/title_features.py data/selfrag/triviaqa_test.jsonl results/title_feats_trivia.csv
Python 3.6 compatible.
"""
import collections
import csv
import json
import re
import sys

K = 10
FEATS = ["n_pages", "n_bases", "top1_paren", "same_base_top1", "max_same_base", "top1_page_share"]


def base(title):
    t = re.sub(r"\s*\([^)]*\)\s*$", "", str(title)).strip().lower()
    return t.split(", ")[0]


def feats(ctxs):
    titles = [str(c.get("title", "")).strip() for c in ctxs[:K]]
    if not titles:
        return dict((f, 0) for f in FEATS)
    pages = list(collections.OrderedDict.fromkeys(titles))
    groups = collections.Counter(base(t) for t in pages)
    b1 = base(titles[0])
    return {
        "n_pages": len(pages),
        "n_bases": len(groups),
        "top1_paren": int(bool(re.search(r"\([^)]*\)\s*$", titles[0]))),
        "same_base_top1": groups[b1] - 1,
        "max_same_base": max(groups.values()),
        "top1_page_share": "%.2f" % (titles.count(titles[0]) / float(len(titles))),
    }


def main():
    src, out = sys.argv[1], sys.argv[2]
    n = 0
    with open(src, encoding="utf-8") as f, open(out, "w", newline="", encoding="utf-8") as g:
        w = csv.writer(g)
        w.writerow(["id"] + FEATS)
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            ctxs = r.get("ctxs") or []
            if isinstance(ctxs, str):
                ctxs = json.loads(ctxs)
            d = feats(ctxs)
            w.writerow([r.get("id", n)] + [d[k] for k in FEATS])
            n += 1
    print("Wrote %d rows to %s" % (n, out))


if __name__ == "__main__":
    main()
