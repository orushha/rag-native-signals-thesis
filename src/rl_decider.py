"""E10: a small reinforcement-learning decision model for rerank-or-proceed.

Plain words
-----------
The decider stands at two gates in the pipeline and learns by trial and error:

  gate 1 (after the retriever): stop with the retriever's order, or run MiniLM?
  gate 2 (after MiniLM):        stop with MiniLM's order, or run BGE?

At each gate it only sees what has been computed so far. After the last step it gets a
reward = ranking quality (MRR@10 by default) minus lambda * reranker time. It only ever
sees the reward of the path it actually took (bandit feedback), as it would in a live
system. Lambda is the knob between "best quality" and "cheapest".

Technically
-----------
Two small Q-networks (numpy MLP, one hidden layer), trained with epsilon-greedy
exploration on minibatches of training questions:
  Q2(s2, a2) is regressed on the observed final reward;
  Q1(s1, stop) on the observed reward of stopping, Q1(s1, continue) on max_a Q2(s2, a)
  (a Q-learning target, so gate 1 learns what gate 2 will make of the question).
The environment is a replay of saved scores: both rerankers already scored every
question once (rerank_eval.py), so any path can be looked up without a GPU. A path
gives exactly the ranking a live run would give, because a cross-encoder scores each
(question, passage) pair independently.

Evaluation follows the supervisor's two workloads on the held-out test split:
  WL1 = questions where the retriever order has MRR@10 < 1 (room to improve),
  WL2 = questions where the retriever order has MRR@10 = 1 (can only get worse).
Also reported: Recall@10 and nDCG@10 (pool-based), Hit@1, Hit@10, reranker ms, how
often MiniLM and BGE are called, and the decision step's own time and memory.

Usage
-----
python src/rl_decider.py --data results/rerank_per_query_title_k20_scores.jsonl \
    --csv results/rerank_per_query_title_k20.csv --tag popqa_k20
python src/rl_decider.py --data results/scifact_msmarco_rerank_per_query_k100_scores.jsonl \
    --csv results/scifact_msmarco_rerank_per_query_k100.csv --k 20 --tag scifact_k20

Python 3.6 compatible; needs numpy and scikit-learn only. Runs on a CPU in minutes.
"""
import argparse
import csv
import json
import math
import re
import time

import numpy as np
from sklearn.model_selection import train_test_split

M = "ms-marco-MiniLM-L-6-v2"
B = "bge-reranker-base"
EVAL_K = 10
LAMBDAS = [0.0, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5, 1.0]


# ------------------------------------------------------------------ metrics
def _at(order, rel, k):
    """Recall, Hit, MRR and nDCG at cutoff k. Recall is pool-based (relevant passages in the pool)."""
    top = [rel[i] for i in order[:k]]
    total = sum(rel)
    mrr = 0.0
    for r, x in enumerate(top):
        if x:
            mrr = 1.0 / (r + 1)
            break
    dcg = sum(x / math.log2(r + 2) for r, x in enumerate(top))
    idcg = sum(1.0 / math.log2(r + 2) for r in range(min(total, k)))
    return {
        "MRR@%d" % k: mrr,
        "Hit@%d" % k: 1.0 if any(top) else 0.0,
        "Recall@%d" % k: float(sum(top)) / total if total else 0.0,
        "nDCG@%d" % k: dcg / idcg if idcg else 0.0,
    }


def metrics(order, rel, k=EVAL_K):
    out = _at(order, rel, k)
    out.update(_at(order, rel, 20))
    out["Hit@1"] = float(rel[order[0]]) if order else 0.0
    return out


METRIC_NAMES = ["Recall@10", "Hit@10", "MRR@10", "nDCG@10", "Hit@1"]
# Cutoff 20 = the whole pool when k = 20. Then Recall@20 and Hit@20 are the same for every
# method (reordering a pool cannot add or remove passages): they show the pool's ceiling.
# MRR@20 and nDCG@20 still differ between methods.
METRIC_NAMES_20 = ["Recall@20", "Hit@20", "MRR@20", "nDCG@20"]
ALL_METRICS = METRIC_NAMES + METRIC_NAMES_20


# ------------------------------------------------------------------ data
def load_titles(path):
    out = {}
    for line in open(path):
        r = json.loads(line)
        out[str(r["id"])] = (r["titles"], r.get("question", ""))
    return out


def load(data_path, csv_path, k, titles_path=""):
    titles = load_titles(titles_path) if titles_path else None
    lat = {}
    with open(csv_path) as f:
        for row in csv.DictReader(f):
            n_ctx = int(row["n_ctx"])
            scale = float(k) / n_ctx if k and k < n_ctx else 1.0
            lat[str(row["id"])] = (float(row["lat_" + M]) * scale, float(row["lat_" + B]) * scale)
    Q = []
    for line in open(data_path):
        r = json.loads(line)
        n = len(r["relevant"]) if not k else min(k, len(r["relevant"]))
        rel = [int(x) for x in r["relevant"][:n]]
        rs = np.array([float(x) for x in r["retriever_scores"][:n]])
        ms = np.array([float(x) for x in r["scores_" + M][:n]])
        bs = np.array([float(x) for x in r["scores_" + B][:n]])
        keep = list(range(n))
        mini = list(np.argsort(-ms, kind="stable"))
        bge = list(np.argsort(-bs, kind="stable"))
        lm, lb = lat[str(r["id"])]
        q = {"id": r["id"], "question": r.get("question", ""), "rel": rel, "rs": rs, "ms": ms, "bs": bs, "lat_m": lm, "lat_b": lb,
             "orders": {"keep": keep, "minilm": mini, "bge": bge}}
        if titles is not None:
            t, question = titles[str(r["id"])]
            if question and question != r.get("question"):
                raise SystemExit("title file does not match the scores file at id %s" % r["id"])
            q["titles"] = t[:n]
            q["qnorm"] = _norm(r.get("question", ""))
        q["met"] = {s: metrics(o, rel) for s, o in q["orders"].items()}
        q["wl"] = "WL2" if q["met"]["keep"]["MRR@10"] == 1.0 else "WL1"
        Q.append(q)
    return Q


# ------------------------------------------------------------------ features (the state)
# ------------------------------------------------------------------ scale-free state (E17)
# E16: the agreement rule transfers across datasets, the learned deciders do not. The rule only
# compares rankings; the deciders read raw score values, whose scale differs per dataset and per
# model. With SCALE_FREE the state holds only signals that do not change if a model's scores are
# shifted or stretched: score gaps divided by that question's score spread, z-scores within the
# question, ranks, agreement and overlap between rankings. Title signals are counts and flags,
# already scale-free.
SCALE_FREE = False


def _z(x, v):
    """Where value v sits among the scores x of this question, in standard deviations."""
    return float((v - np.mean(x)) / (np.std(x) + 1e-9))


def _gaps(x):
    """Top-score gaps of one model on one question, divided by that question's score spread."""
    srt = np.sort(x)[::-1]
    sd = float(np.std(x)) + 1e-9
    j = min(4, len(srt) - 1)
    return [(srt[0] - srt[1]) / sd, (srt[0] - srt[j]) / sd, _z(x, srt[0])]


def _rank_sim(a_scores, b_scores, n=10):
    a = np.argsort(np.argsort(-a_scores[:n]))
    b = np.argsort(np.argsort(-b_scores[:n]))
    return 1.0 - 6.0 * float(np.sum((a - b) ** 2)) / (n * (n ** 2 - 1))


def sf_gate1(q):
    s = q["rs"]
    top = s[:10]
    f = _gaps(s) + [float(np.std(top)) / (float(np.std(s)) + 1e-9), _z(s, float(np.mean(top)))]
    return f + title_gate1(q) if USE_TITLES else f


def _sf_order_feats(q, sc, order, mini=None):
    """One reranker's view, relative to the retriever (and to MiniLM, for BGE)."""
    f = _gaps(sc) + [1.0 if order[0] == 0 else 0.0,              # keeps the retriever's top passage
                     math.log1p(order.index(0)),                  # where the retriever's top lands
                     math.log1p(order[0]),                        # retriever rank of its new top
                     len(set(order[:3]) & {0, 1, 2}) / 3.0,       # top-3 overlap with the retriever
                     _rank_sim(q["rs"], sc),                       # rank correlation, top 10
                     _z(sc, float(sc[order[0]])) - _z(sc, float(sc[0]))]  # its top vs the retriever's top
    if mini is not None:
        f += [1.0 if order[0] == mini[0] else 0.0, len(set(order[:3]) & set(mini[:3])) / 3.0,
              _rank_sim(q["ms"], sc)]
    return f


def sf_gate2(q):
    mini = q["orders"]["minilm"]
    f = sf_gate1(q) + _sf_order_feats(q, q["ms"], mini)
    return f + _top_title_feats(q, mini) if USE_TITLES else f


def sf_gate3(q):
    bge, mini = q["orders"]["bge"], q["orders"]["minilm"]
    f = sf_gate2(q) + _sf_order_feats(q, q["bs"], bge, mini)
    return f + _top_title_feats(q, bge) if USE_TITLES else f


def feat_gate1(q):
    if SCALE_FREE:
        return sf_gate1(q)
    s = q["rs"]
    top = s[:10]
    f = [s[0], s[0] - s[1], s[0] - s[min(4, len(s) - 1)], s[0] - top[-1],
         float(np.std(top)), float(np.mean(top))]
    return f + title_gate1(q) if USE_TITLES else f


def feat_gate2(q):
    if SCALE_FREE:
        return sf_gate2(q)
    rs, ms = q["rs"], q["ms"]
    mini = q["orders"]["minilm"]
    srt = np.sort(ms)[::-1]
    pos = mini.index(0)  # where the retriever's top passage lands in MiniLM's order
    agree = 1.0 if mini[0] == 0 else 0.0
    overlap3 = len(set(mini[:3]) & {0, 1, 2}) / 3.0
    a = np.argsort(np.argsort(-rs[:10]))
    b = np.argsort(np.argsort(-ms[:10]))
    rho = 1.0 - 6.0 * float(np.sum((a - b) ** 2)) / (10 * (10 ** 2 - 1))  # Spearman, top 10
    f = feat_gate1(q) + [srt[0], srt[0] - srt[1], float(np.std(ms[:10])), agree,
                         math.log1p(pos), math.log1p(mini[0]), overlap3, rho,
                         srt[0] - ms[0]]
    return f + _top_title_feats(q, mini) if USE_TITLES else f



# ------------------------------------------------------------------ title signals (E11)
# RQ1: most real demotions are same-name entities ("Henry Feilden" the politician vs the
# explorer). These signals describe that from the passage titles and the question text only;
# no labels are used. They are added to the state when --titles is given.
USE_TITLES = False


def _norm(text):
    return " " + re.sub(r"[^a-z0-9 ]", " ", str(text).lower()) + " "


def _base(title):
    t = re.sub(r"\s*\([^)]*\)\s*$", "", str(title)).strip()
    return t.split(", ")[0]


def _in_question(title, qnorm):
    b = _norm(_base(title)).strip()
    return 1.0 if b and (" " + b + " ") in re.sub(r"\s+", " ", qnorm) else 0.0


def _top_title_feats(q, order, prefix_top1=True):
    """Signals for the passage an order puts first, relative to the retriever's first passage."""
    t = q["titles"]
    top, ret = t[order[0]], t[0]
    return [1.0 if top == ret else 0.0,                       # same Wikipedia page as retriever top
            1.0 if _base(top).lower() == _base(ret).lower() else 0.0,  # same name, maybe other page
            _in_question(top, q["qnorm"]),                     # its name appears in the question
            1.0 if "(" in top else 0.0]                        # qualified title, e.g. "(novel)"


def title_gate1(q):
    t = q["titles"][:10]
    bases = [_base(x).lower() for x in t]
    top_b = bases[0]
    distinct = set(t)
    same_base_other = len(set(x for x in distinct if _base(x).lower() == top_b and x != t[0]))
    return [_in_question(t[0], q["qnorm"]),
            float(np.mean([_in_question(x, q["qnorm"]) for x in t])),
            float(len(set(bases))),
            float(same_base_other),
            1.0 if "(" in t[0] else 0.0,
            float(sum(1 for x in t if x == t[0])) / len(t)]

# ------------------------------------------------------------------ small Q-network
class MLP(object):
    """Q-network: input -> tanh hidden -> one value per action. Adam updates."""

    def __init__(self, d_in, d_hidden, n_out, rng, lr=3e-3):
        self.W1 = rng.normal(0, 1.0 / math.sqrt(d_in), (d_in, d_hidden))
        self.b1 = np.zeros(d_hidden)
        self.W2 = rng.normal(0, 1.0 / math.sqrt(d_hidden), (d_hidden, n_out))
        self.b2 = np.zeros(n_out)
        self.params = [self.W1, self.b1, self.W2, self.b2]
        self.m = [np.zeros_like(p) for p in self.params]
        self.v = [np.zeros_like(p) for p in self.params]
        self.t = 0
        self.lr = lr

    def forward(self, X):
        H = np.tanh(X.dot(self.W1) + self.b1)
        return H.dot(self.W2) + self.b2, H

    def update(self, X, actions, targets):
        """Squared error on the chosen action's value only (bandit feedback)."""
        Qv, H = self.forward(X)
        n = len(X)
        dQ = np.zeros_like(Qv)
        dQ[np.arange(n), actions] = (Qv[np.arange(n), actions] - targets) / n
        gW2 = H.T.dot(dQ)
        gb2 = dQ.sum(0)
        dH = dQ.dot(self.W2.T) * (1 - H ** 2)
        gW1 = X.T.dot(dH)
        gb1 = dH.sum(0)
        self.t += 1
        for i, g in enumerate([gW1, gb1, gW2, gb2]):
            self.m[i] = 0.9 * self.m[i] + 0.1 * g
            self.v[i] = 0.999 * self.v[i] + 0.001 * g * g
            mh = self.m[i] / (1 - 0.9 ** self.t)
            vh = self.v[i] / (1 - 0.999 ** self.t)
            self.params[i] -= self.lr * mh / (np.sqrt(vh) + 1e-8)

    def n_params(self):
        return int(sum(p.size for p in self.params))


# ------------------------------------------------------------------ environment
def path_cost(q, path, unit):
    if path == "keep":
        return 0.0
    if path == "minilm":
        return q["lat_m"] / unit
    return (q["lat_m"] + q["lat_b"]) / unit  # bge reached through gate 2: MiniLM ran first


def quality(q, path, metric):
    return q["met"][path][metric]


class Decider(object):
    """Advantage form: each gate learns how much better "continue" is than "stop".

    Gate 1 stop = keep the retriever's order, value 0 by definition.
    Gate 1 continue: target = (quality of MiniLM's order - quality of the retriever's order
        - lambda * MiniLM cost) + max(0, A2(s2)), i.e. what gate 2 will make of it (Q-learning).
    Gate 2 stop = keep MiniLM's order, value 0 by definition.
    Gate 2 continue: target = quality of BGE's order - quality of MiniLM's order - lambda * BGE cost,
        observed only when BGE was actually called (bandit feedback).
    Every quality used in a target belongs to an order that was actually computed on that path,
    so training uses only information the live pipeline would have (plus the training labels).
    Measuring each step against the order that already exists removes most of the noise between
    easy and hard questions without changing which policy is best.
    """

    def __init__(self, train, lam, metric, seed, hidden=8, epochs=40, batch=32):
        self.lam, self.metric = lam, metric
        self.rng = np.random.RandomState(seed)
        X1 = np.array([feat_gate1(q) for q in train])
        X2 = np.array([feat_gate2(q) for q in train])
        self.mu1, self.sd1 = X1.mean(0), X1.std(0) + 1e-6
        self.mu2, self.sd2 = X2.mean(0), X2.std(0) + 1e-6
        self.unit = float(np.mean([q["lat_b"] for q in train]))  # cost unit = mean BGE time
        self.a1 = MLP(X1.shape[1], hidden, 1, self.rng)  # value of running MiniLM vs stopping
        self.a2 = MLP(X2.shape[1], hidden, 1, self.rng)  # value of running BGE vs stopping
        self._train(train, (X1 - self.mu1) / self.sd1, (X2 - self.mu2) / self.sd2, epochs, batch)

    def _train(self, train, X1, X2, epochs, batch):
        n = len(train)
        steps = epochs * max(1, n // batch)
        zeros = lambda m: np.zeros(m, int)
        for step in range(steps):
            eps = max(0.05, 1.0 - step / (0.6 * steps))
            idx = self.rng.randint(0, n, batch)
            cont1 = self.a1.forward(X1[idx])[0][:, 0] > 0
            ex = self.rng.rand(batch) < eps
            cont1[ex] = self.rng.rand(ex.sum()) < 0.5
            cont = idx[cont1]
            if not len(cont):
                continue
            # gate 2 on the questions that went on
            call = self.a2.forward(X2[cont])[0][:, 0] > 0
            ex2 = self.rng.rand(len(cont)) < eps
            call[ex2] = self.rng.rand(ex2.sum()) < 0.5
            called = cont[call]
            if len(called):
                t2 = np.array([quality(train[i], "bge", self.metric) - quality(train[i], "minilm", self.metric)
                               - self.lam * train[i]["lat_b"] / self.unit for i in called])
                self.a2.update(X2[called], zeros(len(called)), t2)
            # gate 1 target: observed MiniLM gain plus what gate 2 can still add
            a2v = np.maximum(0.0, self.a2.forward(X2[cont])[0][:, 0])
            t1 = np.array([quality(train[i], "minilm", self.metric) - quality(train[i], "keep", self.metric)
                           - self.lam * train[i]["lat_m"] / self.unit for i in cont]) + a2v
            self.a1.update(X1[cont], zeros(len(cont)), t1)

    def decide(self, q):
        x1 = (np.array(feat_gate1(q)) - self.mu1) / self.sd1
        if self.a1.forward(x1[None])[0][0, 0] <= 0:
            return "keep"
        x2 = (np.array(feat_gate2(q)) - self.mu2) / self.sd2
        return "bge" if self.a2.forward(x2[None])[0][0, 0] > 0 else "minilm"

    def n_params(self):
        return self.a1.n_params() + self.a2.n_params()



def feat_gate3(q):
    """Gate-2 state plus what BGE says (available only after BGE has run)."""
    if SCALE_FREE:
        return sf_gate3(q)
    bs = q["bs"]
    bge, mini = q["orders"]["bge"], q["orders"]["minilm"]
    srt = np.sort(bs)[::-1]
    a = np.argsort(np.argsort(-q["rs"][:10]))
    b = np.argsort(np.argsort(-bs[:10]))
    rho = 1.0 - 6.0 * float(np.sum((a - b) ** 2)) / (10 * (10 ** 2 - 1))
    f = feat_gate2(q) + [srt[0], srt[0] - srt[1], 1.0 if bge[0] == 0 else 0.0,
                         1.0 if bge[0] == mini[0] else 0.0, math.log1p(bge.index(0)),
                         rho, srt[0] - bs[0]]
    return f + _top_title_feats(q, bge) if USE_TITLES else f


class FallbackDecider(object):
    """Decider with fallback ("protect the top passage", supervisor's idea).

    Gate 1: run MiniLM or stop with the retriever order (as before).
    Gate 2, after MiniLM: use MiniLM's order, FALL BACK to the retriever's order, or run BGE.
    Gate 3, after BGE: use BGE's order, or fall back to MiniLM's or the retriever's order.
    Falling back costs nothing extra: those orders already exist. Each gate learns the advantage
    of each option over the newest order; options whose quality is already computable on that
    path are fully observed, BGE's gain only when BGE was called (bandit feedback).
    """

    def __init__(self, train, lam, metric, seed, hidden=8, epochs=40, batch=32):
        self.lam, self.metric = lam, metric
        self.rng = np.random.RandomState(seed)
        X = [np.array([f(q) for q in train]) for f in (feat_gate1, feat_gate2, feat_gate3)]
        self.mu = [x.mean(0) for x in X]
        self.sd = [x.std(0) + 1e-6 for x in X]
        Xn = [(x - m) / s for x, m, s in zip(X, self.mu, self.sd)]
        self.unit = float(np.mean([q["lat_b"] for q in train]))
        self.g1 = MLP(X[0].shape[1], hidden, 1, self.rng)  # run MiniLM vs keep
        self.g2 = MLP(X[1].shape[1], hidden, 2, self.rng)  # [fallback to keep, run BGE] vs MiniLM order
        self.g3 = MLP(X[2].shape[1], hidden, 2, self.rng)  # [fallback to keep, to MiniLM] vs BGE order
        self._train(train, Xn, epochs, batch)

    def _q(self, q, s):
        return quality(q, s, self.metric)

    def _train(self, train, Xn, epochs, batch):
        n = len(train)
        steps = epochs * max(1, n // batch)
        for step in range(steps):
            eps = max(0.05, 1.0 - step / (0.6 * steps))
            idx = self.rng.randint(0, n, batch)
            cont = self.g1.forward(Xn[0][idx])[0][:, 0] > 0
            ex = self.rng.rand(batch) < eps
            cont[ex] = self.rng.rand(ex.sum()) < 0.5
            c = idx[cont]
            if not len(c):
                continue
            # gate 2: fallback-to-keep advantage is always observed once MiniLM ran
            self.g2.update(Xn[1][c], np.zeros(len(c), int),
                           np.array([self._q(train[i], "keep") - self._q(train[i], "minilm") for i in c]))
            a2 = self.g2.forward(Xn[1][c])[0]
            call = a2[:, 1] > np.maximum(0.0, a2[:, 0])
            ex2 = self.rng.rand(len(c)) < eps
            call[ex2] = self.rng.rand(ex2.sum()) < 0.5
            b = c[call]
            if len(b):
                # gate 3: both fallbacks fully observed after BGE ran
                X3 = Xn[2][b]
                self.g3.update(X3, np.zeros(len(b), int),
                               np.array([self._q(train[i], "keep") - self._q(train[i], "bge") for i in b]))
                self.g3.update(X3, np.ones(len(b), int),
                               np.array([self._q(train[i], "minilm") - self._q(train[i], "bge") for i in b]))
                best3 = np.maximum(0.0, self.g3.forward(X3)[0].max(1))
                t = np.array([self._q(train[i], "bge") - self._q(train[i], "minilm")
                              - self.lam * train[i]["lat_b"] / self.unit for i in b]) + best3
                self.g2.update(Xn[1][b], np.ones(len(b), int), t)
            # gate 1 target: MiniLM's gain plus the best that gate 2 can still add
            best2 = np.maximum(0.0, self.g2.forward(Xn[1][c])[0].max(1))
            t1 = np.array([self._q(train[i], "minilm") - self._q(train[i], "keep")
                           - self.lam * train[i]["lat_m"] / self.unit for i in c]) + best2
            self.g1.update(Xn[0][c], np.zeros(len(c), int), t1)

    def _x(self, f, q, j):
        return ((np.array(f(q)) - self.mu[j]) / self.sd[j])[None]

    def decide(self, q):
        if self.g1.forward(self._x(feat_gate1, q, 0))[0][0, 0] <= 0:
            return ("keep", "none")
        a2 = self.g2.forward(self._x(feat_gate2, q, 1))[0][0]
        if a2[1] > max(0.0, a2[0]):
            a3 = self.g3.forward(self._x(feat_gate3, q, 2))[0][0]
            if max(a3) <= 0:
                return ("bge", "both")
            return ("keep" if a3[0] >= a3[1] else "minilm", "both")
        return ("keep" if a2[0] > 0 else "minilm", "minilm")

    def n_params(self):
        return self.g1.n_params() + self.g2.n_params() + self.g3.n_params()


# ------------------------------------------------------------------ evaluation
def evaluate(qs, choose, cost_mode):
    """choose(q) -> path; cost_mode 'cascade' charges MiniLM before BGE, 'fixed' does not."""
    out = {g: {m: 0.0 for m in ALL_METRICS} for g in ("ALL", "WL1", "WL2")}
    for g in out:
        out[g].update({"n": 0, "ms": 0.0, "minilm_calls": 0, "bge_calls": 0})
    for q in qs:
        path = choose(q)
        ran = None
        if isinstance(path, tuple):  # (final order, rerankers that ran): fallback decider
            path, ran = path
        if ran is not None:
            cm = 1 if ran in ("minilm", "both") else 0
            cb = 1 if ran == "both" else 0
            ms = cm * q["lat_m"] + cb * q["lat_b"]
        elif path == "keep":
            ms, cm, cb = 0.0, 0, 0
        elif path == "minilm":
            ms, cm, cb = q["lat_m"], 1, 0
        else:
            if cost_mode == "fixed":
                ms, cm, cb = q["lat_b"], 0, 1
            else:
                ms, cm, cb = q["lat_m"] + q["lat_b"], 1, 1
        for g in ("ALL", q["wl"]):
            d = out[g]
            d["n"] += 1
            for m in ALL_METRICS:
                d[m] += q["met"][path][m]
            d["ms"] += ms
            d["minilm_calls"] += cm
            d["bge_calls"] += cb
    for g, d in out.items():
        n = max(1, d["n"])
        for m in ALL_METRICS + ["ms"]:
            d[m] /= n
        d["minilm_calls"] = d["minilm_calls"] / float(n)
        d["bge_calls"] = d["bge_calls"] / float(n)
    return out


def per_query(qs, choose, cost_mode):
    """Per-question MRR@10, Hit@1, Hit@10, nDCG@10 and reranker ms (for paired bootstrap CIs)."""
    out = []
    for q in qs:
        r = evaluate([q], choose, cost_mode)["ALL"]
        c = choose(q)
        path = c[0] if isinstance(c, tuple) else c   # the order used for the final ranking
        out.append({"id": str(q["id"]), "wl": q["wl"], "ms": r["ms"], "path": path,
                    "MRR@10": r["MRR@10"], "Hit@1": r["Hit@1"], "Hit@10": r["Hit@10"], "nDCG@10": r["nDCG@10"]})
    return out


def agreement(q):
    return "minilm" if q["orders"]["minilm"][0] == 0 else "bge"


def oracle_fn(metric):
    def f(q):
        best = max(q["met"][p][metric] for p in ("keep", "minilm", "bge"))
        for p in ("keep", "minilm", "bge"):  # ties go to the cheapest
            if q["met"][p][metric] == best:
                return p
    return f


def time_decider(dec, qs, reps=3):
    t0 = time.perf_counter()
    for _ in range(reps):
        for q in qs:
            dec.decide(q)
    return (time.perf_counter() - t0) / (reps * len(qs)) * 1e6  # microseconds per question


# ------------------------------------------------------------------ main
def run(args):
    global USE_TITLES
    USE_TITLES = bool(args.titles)
    Q = load(args.data, args.csv, args.k, args.titles)
    n = len(Q)
    strat = np.array([1 if q["wl"] == "WL2" else 0 for q in Q])
    T, tstrat = load_transfer(args)
    rows = []          # one row per seed x method (test split)
    curve = []         # validation and test per lambda
    timing = []
    for seed in args.seeds:
        idx = np.arange(n)
        tr, rest = train_test_split(idx, test_size=0.4, random_state=seed, stratify=strat)
        va, te = train_test_split(rest, test_size=0.5, random_state=seed, stratify=strat[rest])
        train = [Q[i] for i in tr]
        val = [Q[i] for i in va]
        test = [Q[i] for i in te]
        if T is not None:  # transfer: learn on another dataset's training split
            ttr, _ = train_test_split(np.arange(len(T)), test_size=0.4, random_state=seed, stratify=tstrat)
            train = [T[i] for i in ttr]
        fixed = {
            "keep order": (lambda q: "keep", "fixed"),
            "always MiniLM": (lambda q: "minilm", "fixed"),
            "always BGE": (lambda q: "bge", "fixed"),
            "agreement cascade": (agreement, "cascade"),
            "oracle": (oracle_fn(args.metric), "fixed"),
        }
        val_ref = evaluate(val, lambda q: "bge", "fixed")["ALL"][args.metric]
        best_by_lam = {}
        for lam in LAMBDAS:
            cls = FallbackDecider if args.fallback else Decider
            dec = cls(train, lam, args.metric, seed, hidden=args.hidden, epochs=args.epochs)
            v = evaluate(val, dec.decide, "cascade")
            t = evaluate(test, dec.decide, "cascade")
            best_by_lam[lam] = (dec, v, t)
            curve.append((seed, lam, v["ALL"][args.metric], v["ALL"]["ms"], t))
        # operating points chosen on VALIDATION only
        lam_max = max(LAMBDAS, key=lambda l: (round(best_by_lam[l][1]["ALL"][args.metric], 4), -l))
        ok = [l for l in LAMBDAS if best_by_lam[l][1]["ALL"][args.metric] >= val_ref - args.tol]
        lam_match = max(ok) if ok else lam_max
        for name, (fn, mode) in fixed.items():
            rows.append((seed, name, evaluate(test, fn, mode)))
        tag = "RL decider + fallback" if args.fallback else "RL decider"
        rows.append((seed, tag + " (max, lambda=%g)" % lam_max, best_by_lam[lam_max][2]))
        rows.append((seed, tag + " (match, lambda=%g)" % lam_match, best_by_lam[lam_match][2]))
        dec = best_by_lam[lam_match][0]
        timing.append((dec.n_params(), time_decider(dec, test)))
        name = "RL decider + fallback" if args.fallback else "RL decider"
    report(args, rows, curve, timing, n, Q)


def load_transfer(args):
    if not args.train_data:
        return None, None
    T = load(args.train_data, args.train_csv, args.train_k, args.train_titles)
    return T, np.array([1 if q["wl"] == "WL2" else 0 for q in T])


def strip_lambda(name):
    return name.split(" (")[0] + (" (" + name.split(" (")[1].split(",")[0] + ")" if " (" in name and "RL" in name else "")


def report(args, rows, curve, timing, n, Q):
    lines = []
    p = lines.append
    nwl1 = sum(1 for q in Q if q["wl"] == "WL1")
    p("E10 RL decider | data %s | k=%s | reward metric %s | seeds %s" % (args.data, args.k or "all", args.metric, args.seeds))
    if args.train_data:
        p("TRANSFER: decider trained on the training split of %s; lambda chosen on the target validation split" % args.train_data)
    p("questions %d (WL1 %d, WL2 %d); test = 20%% per seed; mean over seeds; ms = reranker time per question" % (n, nwl1, n - nwl1))
    names = []
    for _, name, _ in rows:
        key = strip_lambda(name)
        if key not in names:
            names.append(key)
    for g in ("ALL", "WL1", "WL2"):
        p("")
        p("== %s" % g)
        p("%-28s %9s %7s %7s %8s %7s %8s %7s %7s" % ("method", "Recall@10", "Hit@10", "MRR@10", "nDCG@10", "Hit@1", "ms", "MiniLM", "BGE"))
        for key in names:
            sel = [r[2][g] for r in rows if strip_lambda(r[1]) == key]
            avg = lambda m: float(np.mean([s[m] for s in sel]))
            p("%-28s %9.3f %7.3f %7.3f %8.3f %7.3f %8.1f %6.0f%% %6.0f%%" % (
                key, avg("Recall@10"), avg("Hit@10"), avg("MRR@10"), avg("nDCG@10"), avg("Hit@1"),
                avg("ms"), 100 * avg("minilm_calls"), 100 * avg("bge_calls")))
    lams = sorted(set(r[1] for r in rows if "RL" in r[1]))
    p("")
    p("lambda chosen per seed: " + "; ".join(lams))
    p("")
    p("Decision step cost (RL decider, match point): %d parameters = %.1f KB as float32; %.0f microseconds per question on this CPU" % (
        timing[0][0], timing[0][0] * 4 / 1024.0, float(np.mean([t[1] for t in timing]))))
    p("Agreement cascade decision: 0 parameters, one comparison.")
    p("")
    p("== lambda curve (mean over seeds): validation %s / test ALL %s / test ms / test WL2 MRR@10" % (args.metric, args.metric))
    for lam in LAMBDAS:
        sel = [c for c in curve if c[1] == lam]
        p("lambda %-5g val %.3f | test %.3f | %6.1f ms | WL2 %.3f | BGE %3.0f%%" % (
            lam, np.mean([c[2] for c in sel]), np.mean([c[4]["ALL"][args.metric] for c in sel]),
            np.mean([c[4]["ALL"]["ms"] for c in sel]), np.mean([c[4]["WL2"]["MRR@10"] for c in sel]),
            100 * np.mean([c[4]["ALL"]["bge_calls"] for c in sel])))
    text = "\n".join(lines)
    print(text)
    if args.tag:
        with open("results/e10_rl_%s.txt" % args.tag, "w") as f:
            f.write(text + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, help="*_scores.jsonl from rerank_eval.py")
    ap.add_argument("--csv", required=True, help="matching per-query CSV (for latencies)")
    ap.add_argument("--k", type=int, default=0, help="use only the first k candidates (0 = all)")
    ap.add_argument("--metric", default="MRR@10", choices=METRIC_NAMES)
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    ap.add_argument("--hidden", type=int, default=8)
    ap.add_argument("--epochs", type=int, default=40)
    ap.add_argument("--tol", type=float, default=0.005, help="match point: val metric within tol of always BGE")
    ap.add_argument("--train-data", default="", help="transfer: learn on this dataset's training split")
    ap.add_argument("--train-csv", default="")
    ap.add_argument("--train-k", type=int, default=0)
    ap.add_argument("--fallback", action="store_true", help="allow falling back to an earlier order (protect the top passage)")
    ap.add_argument("--titles", default="", help="titles file from export_titles.py: adds title signals")
    ap.add_argument("--train-titles", default="")
    ap.add_argument("--tag", default="")
    run(ap.parse_args())


if __name__ == "__main__":
    main()
