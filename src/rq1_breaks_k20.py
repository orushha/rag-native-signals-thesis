"""Export every BGE break on PopQA (20 candidates) for checking by hand (RQ1, thesis Figure 6.3).

A break: the retriever's first passage contains an answer string and BGE's first passage does not.
For each break the file shows the question, the accepted answers, the gold page, both first passages
(title and text) and the automatic class used in the thesis figure (make_demotion_figure.py), with a
line to fill in the class found by reading. CPU only, reads saved files; runs in seconds.

Usage (on the HPC, where the PopQA passages are):
  python src/rq1_breaks_k20.py --data data/selfrag/popqa_longtail.jsonl --out results/rq1_bge_breaks_k20.md
Python 3.6 compatible.
"""
import argparse
import difflib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rl_decider as R  # noqa: E402

# The classification rule of the thesis figure (make_demotion_figure.py), copied so that this script
# does not need matplotlib on the cluster. Keep the two in sync.
STOP = {"the", "of", "and", "for", "film", "song", "album", "river", "football", "women's", "national", "team"}


def base(t):
    return re.sub(r"\s*\(.*\)\s*$", "", t or "").strip().lower()


def similar(a, b):
    """Similar name: base titles share a word of 4+ letters (not a common word) or are 70%+ alike."""
    a, b = base(a), base(b)
    wa = {w for w in re.findall(r"[^\W\d_]{4,}", a)} - STOP
    wb = {w for w in re.findall(r"[^\W\d_]{4,}", b)} - STOP
    return bool(wa & wb) or difflib.SequenceMatcher(None, a, b).ratio() >= 0.7


def norm(t):
    return " ".join((t or "").replace("_", " ").split()).lower()

CLASSES = ["label artefact", "same page, other paragraph", "similar-name page", "unrelated page"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--scores", default="results/rerank_per_query_title_k20_scores.jsonl")
    ap.add_argument("--csv", default="results/rerank_per_query_title_k20.csv")
    ap.add_argument("--titles", default="results/titles_popqa_k20.jsonl")
    ap.add_argument("--gold", default="results/popqa_gold_page_k20.jsonl")
    ap.add_argument("--out", default="results/rq1_bge_breaks_k20.md")
    a = ap.parse_args()
    Q = R.load(a.scores, a.csv, 0)
    T = {str(json.loads(l)["id"]): json.loads(l)["titles"] for l in open(a.titles)}
    G = {str(json.loads(l)["id"]): json.loads(l) for l in open(a.gold)}
    D = {}
    for line in open(a.data, encoding="utf-8"):
        r = json.loads(line)
        ctxs = r["ctxs"] if not isinstance(r["ctxs"], str) else json.loads(r["ctxs"])
        ans = r.get("answers") or r.get("possible_answers") or []
        if isinstance(ans, str):
            ans = json.loads(ans)
        D[str(r.get("id"))] = (ctxs, ans)
    out, counts = [], [0, 0, 0, 0]
    for q in Q:
        o = q["orders"]["bge"]
        if not (q["rel"][0] == 1 and q["rel"][o[0]] == 0):
            continue
        qid = str(q["id"])
        titles, g = T[qid], G[qid]
        gold = norm(g["gold_title"])
        if norm(titles[0]) != gold:
            c = 0
        elif norm(titles[o[0]]) == gold:
            c = 1
        elif similar(titles[o[0]], g["gold_title"]):
            c = 2
        else:
            c = 3
        counts[c] += 1
        ctxs, ans = D[qid]
        top, new = ctxs[0], ctxs[o[0]]
        out += ["### %d. id %s | %s" % (sum(counts), qid, g["prop"]), "",
                "**Question:** %s  " % q["question"],
                "**Accepted answers:** %s  " % ", ".join(str(x) for x in ans[:8]),
                "**Gold page:** %s" % g["gold_title"], "",
                "- **Retriever's first passage** (has an answer string): *%s* | %s"
                % (top.get("title", ""), top.get("text", "")[:500]),
                "- **BGE's first passage** (retriever rank %d, no answer string): *%s* | %s"
                % (o[0] + 1, new.get("title", ""), new.get("text", "")[:500]), "",
                "**Automatic class:** %s  " % CLASSES[c],
                "**Class by reading (fill in):** ", "", "---", ""]
    head = ["# BGE breaks on PopQA, 20 candidates: check by hand", "",
            "%d breaks. Automatic classes: %s." % (sum(counts), ", ".join(
                "%s %d" % (n, k) for n, k in zip(CLASSES, counts))), "",
            "For each break, read both passages and write one of: label artefact (the retriever's passage is "
            "about another entity and contains the answer by chance), same page other paragraph, similar-name "
            "page, unrelated page. Note anything surprising.", "", "---", ""]
    open(a.out, "w", encoding="utf-8").write("\n".join(head + out))
    print("wrote %s: %d breaks; %s" % (a.out, sum(counts), counts))


if __name__ == "__main__":
    main()
