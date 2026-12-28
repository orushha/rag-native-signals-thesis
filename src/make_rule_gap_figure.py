"""Thesis figure f14: every decision step compared with the agreement rule, with 95% intervals.

One row per comparison: difference in MRR@10 to the agreement rule on the same questions
(A minus rule, mean over the 5 test splits), with a paired bootstrap 95% interval over unique
questions (bootstrap_ci.paired, 2,000 draws). Filled marker = interval excludes 0, open = it does
not. Rows are grouped: ReTriage in the main setting; other ways of learning; robustness checks;
the other decision steps. Reads the per-question files written with --per-query (see the
experiment log, E13 to E21). Writes figures/f14_rule_gap.pdf/.png and figures/data/f14_rule_gap.csv.

Run from the repo root: python3 src/make_rule_gap_figure.py
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bootstrap_ci as B  # noqa: E402
import make_thesis_figures as F  # noqa: E402

plt = F.plt
OURS = "#b4459b"   # ReTriage, as in f11 to f13
OTHER = "#52514e"  # other decision steps
RULE = "agreement rule"

# (group, label, per-question file, method A, method B, group key for a subset)
ROWS = [
    ("ReTriage, main setting", "PopQA", "results/pq_e13_popqa.jsonl", "ReTriage (offline)", RULE),
    ("ReTriage, main setting", "TriviaQA", "results/pq_e13_trivia.jsonl", "ReTriage (offline)", RULE),
    ("Other ways to learn", "Online learning, PopQA", "results/pq_e13_popqa.jsonl", "ReTriage (online)", RULE),
    ("Other ways to learn", "Online learning, TriviaQA", "results/pq_e13_trivia.jsonl", "ReTriage (online)", RULE),
    ("Other ways to learn", "Start from the rule, PopQA", "results/pq_e15_anchored_popqa.jsonl", "ReTriage anchored", RULE),
    ("Other ways to learn", "Scale-free signals, PopQA", "results/pq_e17_sf_popqa.jsonl", "ReTriage (offline)", RULE),
    ("Other ways to learn", "Shift stream, frozen", "results/pq_e16_mixed.jsonl", "frozen ReTriage", RULE),
    ("Other ways to learn", "Shift stream, online", "results/pq_e16_mixed.jsonl", "online ReTriage, warm", RULE),
    ("Robustness", "Gold-page label, PopQA", "results/pq_e19_gold_popqa.jsonl", "ReTriage (offline)", RULE),
    ("Robustness", "m3 as expensive reranker, PopQA", "results/pq_e21_m3_popqa.jsonl", "ReTriage (offline)", RULE),
    ("Robustness", "m3 as expensive reranker, TriviaQA", "results/pq_e21_m3_trivia.jsonl", "ReTriage (offline)", RULE),
    ("Other decision steps, PopQA", "Always-BGE", "results/pq_e13_popqa.jsonl", "always BGE (Jacob et al. setting)", RULE),
    ("Other decision steps, PopQA", "Always-MiniLM", "results/pq_e13_popqa.jsonl", "always MiniLM", RULE),
    ("Other decision steps, PopQA", "CRAG gate", "results/pq_e13_popqa.jsonl", "CRAG evaluator gate", RULE),
    ("Other decision steps, PopQA", "Adaptive Re-Ranking router", "results/pq_e13_popqa.jsonl", "Genc et al. router (trained on TriviaQA)", RULE),
    ("Other decision steps, PopQA", "Self-RAG gate", "results/pq_e13_popqa.jsonl", "Self-RAG critic gate", RULE),
]


def compute(draws):
    cache, out = {}, []
    for group, label, path, a, b in ROWS:
        if path not in cache:
            cache[path] = B.load(path, {})
        r = B.paired(cache[path], a, b, "MRR@10", None, "wl", draws)
        if r is None:
            raise SystemExit("no data for %s in %s" % (a, path))
        pt, lo, hi, p, n = r
        out.append((group, label, pt, lo, hi, n))
        print("%-30s %-34s %+.4f [%+.4f, %+.4f] n=%d" % (group, label, pt, lo, hi, n), flush=True)
    return out


def main():
    F.style()
    draws = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
    if all(os.path.exists(r[2]) for r in ROWS):
        data = compute(draws)
    else:  # per-question files stay on the cluster: redraw from the saved differences
        lab = {"Adaptive Re-Ranking": "Adaptive Re-Ranking router"}
        data = [(r["group"], lab.get(r["comparison"], r["comparison"]), float(r["diff_MRR@10_vs_rule"]),
                 float(r["ci_low"]), float(r["ci_high"]), int(r["unique_questions"]))
                for r in csv.DictReader(open(os.path.join(F.OUT, "data", "f14_rule_gap.csv")))]
    os.makedirs(os.path.join(F.OUT, "data"), exist_ok=True)
    with open(os.path.join(F.OUT, "data", "f14_rule_gap.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["group", "comparison", "diff_MRR@10_vs_rule", "ci_low", "ci_high", "unique_questions"])
        w.writerows(data)

    # layout: one row per comparison, a gap and a bold header line per group
    ys, y, heads = [], 0.0, []
    prev = None
    for g, *_ in data:
        if g != prev:
            y += 0.6 if prev is not None else 0.0
            heads.append((g, y))
            y += 1.0
            prev = g
        ys.append(y)
        y += 1.0
    fig, ax = plt.subplots(figsize=(F.TEXTW * 0.62, 0.24 * y + 0.6))
    ax.axvline(0, color=F.INK2, lw=0.9, zorder=1)
    for (g, label, pt, lo, hi, n), yy in zip(data, ys):
        c = OTHER if g.startswith("Other decision") else OURS
        sig = lo > 0 or hi < 0
        ax.plot([lo, hi], [yy, yy], color=c, lw=1.6, solid_capstyle="round", zorder=2)
        ax.plot([pt], [yy], "o", ms=6, color=c, mfc=c if sig else "white", mew=1.5, zorder=3)
        fmt = lambda v: "%+.3f" % v
        ax.text(1.03, yy, "%+.3f  [%s, %s]" % (pt, fmt(lo), fmt(hi)), va="center", ha="left", fontsize=7.5,
                color=F.INK2, transform=ax.get_yaxis_transform(), family="DejaVu Sans Mono")
    ax.set_yticks(ys)
    ax.set_yticklabels([d[1] for d in data])
    for g, yy in heads:
        ax.text(-0.01, yy, g, transform=ax.get_yaxis_transform(), ha="right", va="center",
                fontsize=8.5, fontweight="bold", color=F.INK)
    ax.set_ylim(y - 0.4, -0.8)
    lo_all = min(d[3] for d in data)
    hi_all = max(d[4] for d in data)
    ax.set_xlim(lo_all - 0.006, hi_all + 0.006)
    ax.set_xlabel("difference in MRR@10 to the Agreement rule (95% interval)")
    ax.grid(axis="y", visible=False)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.text(0.0, -1.35, "\u2190 worse than the rule  ", ha="right", va="center", fontsize=7.5, color=F.INK2)
    ax.text(0.0, -1.35, "  better \u2192", ha="left", va="center", fontsize=7.5, color=F.INK2)
    ax.text(1.03, -1.35, "difference  [95% interval]", ha="left", va="center", fontsize=7.5, color=F.INK2,
            transform=ax.get_yaxis_transform())
    F.save(fig, "f14_rule_gap")


if __name__ == "__main__":
    main()
