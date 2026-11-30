"""E15: rule-anchored ReTriage. Start from the agreement rule and learn only when to deviate.

Plain words: the agreement rule is a good default (E4b, E13). Instead of learning every decision
from nothing, the decider follows the rule and learns, at each point where the rule acts, how
much better an alternative would be. It deviates only when that predicted gain is larger than a
margin tau; with tau = infinity it IS the agreement rule, so the rule is one of the candidates and
validation can only pick a deviation if it helped on validation.

The rule: always run MiniLM; if MiniLM's top passage is the retriever's top passage, use MiniLM's
order; otherwise also run BGE and use BGE's order.

Deviation points (each a small numpy MLP, hidden 8, from rl_decider.MLP; advantage over the
rule's action; reward = quality minus lambda times reranker time in units of the mean BGE time):
  gate 0, before MiniLM:   skip reranking, keep the retriever order (saves MiniLM and maybe BGE)
  gate A, rule agrees:     fall back to the retriever order (free), or escalate to BGE (costs BGE;
                           its gain is observed only when the decider tried it: bandit feedback,
                           epsilon-greedy exploration while training)
  gate B, rule disagrees:  skip BGE and use MiniLM's order or the retriever's order (saves BGE)
  gate C, after BGE ran:   fall back to MiniLM's or the retriever's order (free)
lambda and tau are chosen on validation (MRR@10, ties to the cheaper setting).
Same splits as rl_decider.py / compare_deciders.py (60/20/20 stratified by WL, seeds 0 to 4).

Usage:
python src/anchored_decider.py --tag popqa
python src/anchored_decider.py --data results/trivia_rerank_per_query_title_k20_scores.jsonl \
    --csv results/trivia_rerank_per_query_title_k20.csv --titles results/titles_trivia_k20.jsonl --tag trivia
"""
import argparse
import json

import numpy as np
from sklearn.model_selection import train_test_split

import rl_decider as R

TAUS = [0.0, 0.01, 0.02, 0.05, 0.1, 0.2, float("inf")]
LAMS = [0.0, 0.02, 0.05, 0.1]


def agrees(q):
    return q["orders"]["minilm"][0] == 0


def rule_cost(q):
    return q["lat_m"] + (0.0 if agrees(q) else q["lat_b"])


class AnchoredDecider(object):
    def __init__(self, train, lam, seed, metric="MRR@10", hidden=8, epochs=60, batch=32, eps=0.2):
        self.lam, self.metric = lam, metric
        rng = np.random.RandomState(seed)
        self.unit = float(np.mean([q["lat_b"] for q in train]))
        feats = (R.feat_gate1, R.feat_gate2, R.feat_gate3)
        X = [np.array([f(q) for q in train]) for f in feats]
        self.mu = [x.mean(0) for x in X]
        self.sd = [x.std(0) + 1e-6 for x in X]
        Xn = [(x - m) / s for x, m, s in zip(X, self.mu, self.sd)]
        self.g0 = R.MLP(X[0].shape[1], hidden, 1, rng)  # [skip all] vs rule
        self.gA = R.MLP(X[1].shape[1], hidden, 2, rng)  # [keep, escalate to BGE] vs MiniLM order
        self.gB = R.MLP(X[1].shape[1], hidden, 2, rng)  # [MiniLM order, keep] vs running BGE
        self.gC = R.MLP(X[2].shape[1], hidden, 2, rng)  # [keep, MiniLM order] vs BGE order
        Qm = lambda q, p: q["met"][p][metric]
        lu = lambda ms: lam * ms / self.unit
        ag = np.array([agrees(q) for q in train])
        iA, iB = np.where(ag)[0], np.where(~ag)[0]
        # targets that are always observed when the rule's path is followed
        t0 = np.array([Qm(q, "keep") - self._rule_q(q) + lu(rule_cost(q)) for q in train])
        tA0 = np.array([Qm(train[i], "keep") - Qm(train[i], "minilm") for i in iA])
        tA1 = np.array([Qm(train[i], "bge") - Qm(train[i], "minilm") - lu(train[i]["lat_b"]) for i in iA])
        tB0 = np.array([Qm(train[i], "minilm") - Qm(train[i], "bge") + lu(train[i]["lat_b"]) for i in iB])
        tB1 = np.array([Qm(train[i], "keep") - Qm(train[i], "bge") + lu(train[i]["lat_b"]) for i in iB])
        tC0 = np.array([Qm(train[i], "keep") - Qm(train[i], "bge") for i in iB])
        tC1 = np.array([Qm(train[i], "minilm") - Qm(train[i], "bge") for i in iB])
        n = len(train)
        for step in range(epochs * max(1, n // batch)):
            b = rng.randint(0, n, batch)
            self.g0.update(Xn[0][b], np.zeros(batch, int), t0[b])
            if len(iA):
                j = rng.randint(0, len(iA), batch)
                XA = Xn[1][iA[j]]
                self.gA.update(XA, np.zeros(batch, int), tA0[j])
                # escalation: gain seen only if the decider escalated (greedy or exploring)
                tried = (self.gA.forward(XA)[0][:, 1] > 0) | (rng.rand(batch) < eps)
                if tried.any():
                    self.gA.update(XA[tried], np.ones(tried.sum(), int), tA1[j][tried])
            if len(iB):
                j = rng.randint(0, len(iB), batch)
                XB, XC = Xn[1][iB[j]], Xn[2][iB[j]]
                self.gB.update(XB, np.zeros(batch, int), tB0[j])
                self.gB.update(XB, np.ones(batch, int), tB1[j])
                self.gC.update(XC, np.zeros(batch, int), tC0[j])
                self.gC.update(XC, np.ones(batch, int), tC1[j])
        self.tau = float("inf")

    def _rule_q(self, q):
        return q["met"]["minilm" if agrees(q) else "bge"][self.metric]

    def _a(self, net, f, j, q):
        return net.forward(((np.array(f(q)) - self.mu[j]) / self.sd[j])[None])[0][0]

    def decide(self, q):
        """Returns (final order, rerankers that ran), as rl_decider.evaluate expects."""
        t = self.tau
        if self._a(self.g0, R.feat_gate1, 0, q)[0] > t:
            return ("keep", "none")
        if agrees(q):
            a = self._a(self.gA, R.feat_gate2, 1, q)
            if max(a) > t:
                if a[1] >= a[0]:
                    c = self._a(self.gC, R.feat_gate3, 2, q)  # after escalating, fallback still possible
                    if max(c) > t:
                        return ("keep" if c[0] >= c[1] else "minilm", "both")
                    return ("bge", "both")
                return ("keep", "minilm")
            return ("minilm", "minilm")
        a = self._a(self.gB, R.feat_gate2, 1, q)
        if max(a) > t:
            return ("minilm" if a[0] >= a[1] else "keep", "minilm")
        c = self._a(self.gC, R.feat_gate3, 2, q)
        if max(c) > t:
            return ("keep" if c[0] >= c[1] else "minilm", "both")
        return ("bge", "both")

    def n_params(self):
        return sum(g.n_params() for g in (self.g0, self.gA, self.gB, self.gC))


def deviation_rate(dec, qs):
    d = 0
    for q in qs:
        path, _ = dec.decide(q)
        d += path != ("minilm" if agrees(q) else "bge")
    return d / float(len(qs))


def fit(train, val, seed):
    """Train one decider per lambda, pick (lambda, tau) on validation MRR@10, ties to cheaper."""
    best = None
    for lam in LAMS:
        d = AnchoredDecider(train, lam, seed)
        for tau in TAUS:
            d.tau = tau
            v = R.evaluate(val, d.decide, "cascade")["ALL"]
            key = (round(v["MRR@10"], 9), -v["ms"])
            if best is None or key > best[0]:
                best = (key, lam, tau, d)
    _, lam, tau, d = best
    d.tau = tau
    return d, lam, tau


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="results/rerank_per_query_title_k20_scores.jsonl")
    ap.add_argument("--csv", default="results/rerank_per_query_title_k20.csv")
    ap.add_argument("--titles", default="results/titles_popqa_k20.jsonl")
    ap.add_argument("--k", type=int, default=0)
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    ap.add_argument("--train-data", default="", help="transfer: train the gates on this whole dataset")
    ap.add_argument("--train-csv", default="")
    ap.add_argument("--train-titles", default="")
    ap.add_argument("--scale-free", action="store_true", help="scale-free state (E17)")
    ap.add_argument("--per-query", default="", help="also write per-question results (for bootstrap_ci.py)")
    ap.add_argument("--tag", default="")
    args = ap.parse_args()
    R.SCALE_FREE = args.scale_free
    R.USE_TITLES = bool(args.titles)
    Q = R.load(args.data, args.csv, args.k, args.titles)
    T = R.load(args.train_data, args.train_csv, args.k, args.train_titles) if args.train_data else None
    strat = np.array([1 if q["wl"] == "WL2" else 0 for q in Q])
    table, chosen, dev, params = {}, [], [], 0
    pq = []
    for seed in args.seeds:
        idx = np.arange(len(Q))
        tr, rest = train_test_split(idx, test_size=0.4, random_state=seed, stratify=strat)
        va, te = train_test_split(rest, test_size=0.5, random_state=seed, stratify=strat[rest])
        train, val, test = [Q[i] for i in tr], [Q[i] for i in va], [Q[i] for i in te]
        if T is not None:
            train = T  # gates learn on the other dataset; lambda and tau still chosen on this one's validation
        for name, fn, mode in (("keep order", lambda q: "keep", "fixed"),
                               ("always MiniLM", lambda q: "minilm", "fixed"),
                               ("always BGE", lambda q: "bge", "fixed"),
                               ("agreement rule", R.agreement, "cascade"),
                               ("oracle", R.oracle_fn("MRR@10"), "fixed")):
            table.setdefault(name, []).append(R.evaluate(test, fn, mode))
        d, lam, tau = fit(train, val, seed)
        chosen.append((lam, tau))
        dev.append(deviation_rate(d, test))
        params = d.n_params()
        table.setdefault("ReTriage anchored", []).append(R.evaluate(test, d.decide, "cascade"))
        if args.per_query:
            pq += [dict(r, seed=seed, method="ReTriage anchored") for r in R.per_query(test, d.decide, "cascade")]
            pq += [dict(r, seed=seed, method="agreement rule") for r in R.per_query(test, R.agreement, "cascade")]
        # forced deviation at tau = 0 (no margin), to see what the learned gates alone do
        d.tau = 0.0
        table.setdefault("ReTriage anchored, tau = 0", []).append(R.evaluate(test, d.decide, "cascade"))
    L = []
    p = L.append
    p("E15 rule-anchored ReTriage | %s | test splits, mean of seeds %s | titles %s | gates trained on %s"
      % (args.data, args.seeds, bool(args.titles), args.train_data or "the same dataset's training split"))
    p("chosen (lambda, tau) per seed: %s | deviation from the rule on test: %s | params %d"
      % (chosen, ["%.3f" % x for x in dev], params))
    for g in ("ALL", "WL1", "WL2"):
        p("")
        p("== %s" % g)
        p("%-28s %8s %8s %8s %8s %8s %8s %7s %7s" % ("method", "Recall@10", "Hit@10", "MRR@10", "nDCG@10",
                                                    "Hit@1", "ms", "MiniLM", "BGE"))
        for name, runs in table.items():
            a = lambda m: float(np.mean([r[g][m] for r in runs]))
            p("%-28s %8.3f %8.3f %8.3f %8.3f %8.3f %8.1f %7.2f %7.2f" % (
                name, a("Recall@10"), a("Hit@10"), a("MRR@10"), a("nDCG@10"), a("Hit@1"), a("ms"),
                a("minilm_calls"), a("bge_calls")))
        # per-seed MRR@10 difference to the rule, to see if a gain is consistent
        if g == "ALL":
            diffs = [r["ALL"]["MRR@10"] - s["ALL"]["MRR@10"]
                     for r, s in zip(table["ReTriage anchored"], table["agreement rule"])]
            p("anchored minus rule, MRR@10 per seed: %s" % ["%+.4f" % x for x in diffs])
    text = "\n".join(L)
    print(text)
    if args.per_query:
        with open(args.per_query, "w") as f:
            for r in pq:
                f.write(json.dumps(r) + "\n")
    if args.tag:
        with open("results/e15_anchored_%s.txt" % args.tag, "w") as f:
            f.write(text + "\n")


if __name__ == "__main__":
    main()
