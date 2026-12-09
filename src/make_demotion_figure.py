"""Thesis figure f19 (RQ1): why rerankers break rankings that the retriever had right (PopQA).

A break = the retriever's first passage contains an answer string, the reranker's first passage does
not (20 candidates, title + text, all 1,399 questions). Each break is classified with the gold page
(the question's own Wikipedia page, s_wiki_title of raw PopQA, export_gold_page.py):
  label artefact         the retriever's first passage is NOT from the gold page; its answer string
                         appears by chance, so the "break" is not a real loss
  same page, other part  both first passages are from the gold page; the reranker chose another
                         paragraph of the right page (often still useful to a generator)
  similar-name page      the reranker's first passage is from another page with a similar name
                         (e.g. "Henry Wemyss Feilden" for "Henry Feilden", "Taipa River" for
                         "Taia River"): entity confusion
  other page             the reranker's first passage is from an unrelated page
Similar name = after removing a bracketed suffix and ignoring case, the titles share a word of at
least 4 letters (common words such as "film" or "river" excluded) or are at least 70% alike
(difflib ratio). The rule is automatic and approximate; check the list printed with --show.
Writes figures/f19_demotion_types.pdf/.png and figures/data/f19_demotion_types.csv.

Run from the repo root: python3 src/make_demotion_figure.py
"""
import csv
import json
import os
import difflib
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_thesis_figures as F  # noqa: E402
import rl_decider as R  # noqa: E402

plt = F.plt
CATS = [("label artefact (not a real loss)", "#c9c8c2"),
        ("same page, other paragraph", "#9cc3e8"),
        ("similar-name page (entity confusion)", "#c4553a"),
        ("unrelated page", "#7c7b76")]


def base(t):
    return re.sub(r"\s*\(.*\)\s*$", "", t or "").strip().lower()


STOP = {"the", "of", "and", "for", "film", "song", "album", "river", "football", "women's", "national", "team"}


def similar(a, b):
    """Similar name: base titles share a word of 4+ letters (not a common word) or are 70%+ alike."""
    a, b = base(a), base(b)
    wa = {w for w in re.findall(r"[^\W\d_]{4,}", a)} - STOP
    wb = {w for w in re.findall(r"[^\W\d_]{4,}", b)} - STOP
    return bool(wa & wb) or difflib.SequenceMatcher(None, a, b).ratio() >= 0.7


def norm(t):
    return " ".join((t or "").replace("_", " ").split()).lower()


def main():
    show = "--show" in sys.argv
    F.style()
    Q = R.load("results/rerank_per_query_title_k20_scores.jsonl", "results/rerank_per_query_title_k20.csv", 0)
    T = {str(json.loads(l)["id"]): json.loads(l)["titles"] for l in open("results/titles_popqa_k20.jsonl")}
    G = {str(json.loads(l)["id"]): json.loads(l) for l in open("results/popqa_gold_page_k20.jsonl")}
    rows_csv = [["reranker", "category", "breaks", "share"]]
    res = []
    for name, key in (("BGE", "bge"), ("MiniLM", "minilm")):
        cnt = [0, 0, 0, 0]
        for q in Q:
            o = q["orders"][key]
            if not (q["rel"][0] == 1 and q["rel"][o[0]] == 0):
                continue
            titles, gold = T[str(q["id"])], norm(G[str(q["id"])]["gold_title"])
            keep_gold = norm(titles[0]) == gold
            new_t = titles[o[0]]
            if not keep_gold:
                cnt[0] += 1
            elif norm(new_t) == gold:
                cnt[1] += 1
            elif similar(new_t, G[str(q["id"])]["gold_title"]):
                cnt[2] += 1
            else:
                cnt[3] += 1
                if show and key == "bge":
                    print("unrelated: %-50s gold=%-30s new=%s" % (q["question"][:50], G[str(q["id"])]["gold_title"][:30], new_t))
        res.append((name, cnt))
        for (c, _), n in zip(CATS, cnt):
            rows_csv.append([name, c, n, round(n / float(sum(cnt)), 4)])
    fig, ax = plt.subplots(figsize=(F.TEXTW, 1.9))
    for yi, (name, cnt) in enumerate(res):
        tot, left = float(sum(cnt)), 0.0
        for k, ((cat, col), c) in enumerate(zip(CATS, cnt)):
            s = c / tot
            ax.barh(yi, s, left=left, color=col, height=0.6, lw=0, zorder=2)
            if s >= 0.045:
                ax.text(left + s / 2, yi, "%d%%" % round(100 * s), ha="center", va="center", fontsize=8 if s >= 0.08 else 6.5,
                        color="white" if k in (2, 3) else F.INK, fontweight="bold" if k == 2 else "normal")
            left += s
        ax.text(1.01, yi, "%d breaks" % tot, transform=ax.get_yaxis_transform(), va="center", fontsize=7.5,
                color=F.INK2)
    ax.set_yticks([0, 1])
    ax.set_yticklabels(["BGE", "MiniLM"])
    ax.set_ylim(1.5, -0.5)
    ax.set_xlim(0, 1)
    ax.xaxis.set_major_formatter(F.matplotlib.ticker.PercentFormatter(1.0))
    ax.set_xlabel("share of the questions the reranker broke (retriever's first passage had the answer, the reranker's does not)")
    ax.grid(axis="y", visible=False)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    from matplotlib.patches import Patch
    fig.legend(handles=[Patch(color=c, label=l) for l, c in CATS], loc="lower center", ncol=2,
               bbox_to_anchor=(0.5, 0.9), fontsize=8, frameon=False, handlelength=1.2, columnspacing=1.6)
    F.save(fig, "f19_demotion_types")
    os.makedirs(os.path.join(F.OUT, "data"), exist_ok=True)
    with open(os.path.join(F.OUT, "data", "f19_demotion_types.csv"), "w", newline="") as f:
        csv.writer(f).writerows(rows_csv)


if __name__ == "__main__":
    main()
