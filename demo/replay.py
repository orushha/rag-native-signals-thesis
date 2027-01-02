"""Saved PopQA questions: ReTriage decides again, the reranker scores and answers are the recorded ones."""
import html
import json
import os
import sys

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
import rl_decider as R  # noqa: E402

RES = os.path.join(ROOT, "results")
R.USE_TITLES = True
ANSWER_OF = {"keep": "keep", "minilm": "cheap", "bge": "exp"}  # names in the answer file


class SavedReTriage(R.FallbackDecider):
    """The trained gates, loaded from demo/retriage_weights.json instead of trained again."""

    def __init__(self, saved):
        self.mu = [np.array(m) for m in saved["mu"]]
        self.sd = [np.array(s) for s in saved["sd"]]
        gates = []
        for W1, b1, W2, b2 in saved["gates"]:
            g = R.MLP.__new__(R.MLP)
            g.W1, g.b1, g.W2, g.b2 = np.array(W1), np.array(b1), np.array(W2), np.array(b2)
            gates.append(g)
        self.g1, self.g2, self.g3 = gates


class Replay:
    def __init__(self):
        with open(os.path.join(ROOT, "demo", "retriage_weights.json")) as f:
            saved = json.load(f)
        self.lambdas = saved["lambdas"]
        self.held_out = saved["held_out"]  # question id -> the model that never saw it
        self.chosen = [m["chosen_lambda"] for m in saved["models"]]
        self.models = [{float(l): SavedReTriage(w) for l, w in m["by_lambda"].items()} for m in saved["models"]]
        Q = R.load(os.path.join(RES, "rerank_per_query_title_k20_scores.jsonl"),
                   os.path.join(RES, "rerank_per_query_title_k20.csv"), 0,
                   os.path.join(RES, "titles_popqa_k20.jsonl"))
        self.questions = {str(q["id"]): q for q in Q if str(q["id"]) in self.held_out}
        self.answers = {}
        with open(os.path.join(RES, "rq3_popqa_qwen7b_k20.jsonl")) as f:
            for line in f:
                r = json.loads(line)
                self.answers[str(r["id"])] = r

    def search(self, text="", limit=20):
        words = text.lower().split()
        hits = [(i, q["question"]) for i, q in self.questions.items()
                if all(w in q["question"].lower() for w in words)]
        return [{"id": i, "question": t} for i, t in sorted(hits, key=lambda x: (len(x[1]), x[1]))[:limit]]

    def _result(self, q, name, order, ran):
        ms = (q["lat_m"] if ran in ("minilm", "both") else 0.0) + (q["lat_b"] if ran in ("bge", "both") else 0.0)
        a = self.answers[str(q["id"])][ANSWER_OF[order]]
        first = next((r + 1 for r, i in enumerate(q["orders"][order]) if q["rel"][i]), None)
        return {"strategy": name, "order": order, "ran": ran, "ms": round(ms, 1), "first_relevant": first,
                "answer": a["answer"], "correct": a["correct"]}

    def run(self, qid, lam=None):
        q = self.questions[qid]
        seed = self.held_out[qid]
        lam = self.chosen[seed] if lam is None else lam
        order, ran = self.models[seed][lam].decide(q)
        rule = R.agreement(q)
        passages = {name: [{"title": html.unescape(q["titles"][i]), "retrieval_rank": int(i) + 1, "relevant": bool(q["rel"][i])}
                           for i in o[:5]] for name, o in q["orders"].items()}
        return {
            "id": qid, "question": q["question"], "accepted": self.answers[qid]["answers"][:5],
            "lambda": lam, "chosen_lambda": self.chosen[seed],
            "retriage": self._result(q, "ReTriage", order, ran),
            "others": [self._result(q, "No reranking", "keep", "none"),
                       self._result(q, "Always-MiniLM", "minilm", "minilm"),
                       self._result(q, "Always-BGE", "bge", "bge"),
                       self._result(q, "Agreement rule", rule, "both" if rule == "bge" else "minilm")],
            "passages": passages,
        }
