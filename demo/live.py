"""Typed questions over a few sample contract clauses, with the Agreement rule and real rerankers.

ReTriage is not used here. Its signals come from Wikipedia page titles, and it was trained on PopQA.
The rule needs no training: run the cheap reranker, and run the expensive one only if the first passage changes.
"""
import json
import math
import os
import re
import time
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
CHEAP = "cross-encoder/ms-marco-MiniLM-L-6-v2"
EXPENSIVE = "BAAI/bge-reranker-base"
STOP = set("a an and are as at be by can do does for how i if in is it may must of on or our the their this to "
           "what when which who will with".split())


def tokens(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]


class RerankerUnavailable(Exception):
    pass


class BM25:
    def __init__(self, texts, k1=0.9, b=0.4):
        self.k1, self.b = k1, b
        self.docs = [Counter(tokens(t)) for t in texts]
        self.len = [sum(d.values()) for d in self.docs]
        self.avg = sum(self.len) / len(self.len)
        df = Counter(w for d in self.docs for w in d)
        self.idf = {w: math.log(1 + (len(texts) - n + 0.5) / (n + 0.5)) for w, n in df.items()}

    def rank(self, query, k):
        def score(d, n):
            return sum(self.idf[w] * d[w] * (self.k1 + 1) / (d[w] + self.k1 * (1 - self.b + self.b * n / self.avg))
                       for w in tokens(query) if w in d)
        s = [score(d, n) for d, n in zip(self.docs, self.len)]
        return sorted(range(len(s)), key=lambda i: -s[i])[:k]


def load_reranker(name):
    from sentence_transformers import CrossEncoder
    return CrossEncoder(name, max_length=512)


class Live:
    def __init__(self, loader=load_reranker, k=10):
        with open(os.path.join(HERE, "contracts.json")) as f:
            self.clauses = json.load(f)
        self.texts = ["%s. %s. %s" % (c["contract"], c["heading"], c["text"]) for c in self.clauses]
        self.bm25, self.k, self.loader, self.models = BM25(self.texts), k, loader, {}

    def _rerank(self, name, question, ids):
        pairs = [(question, self.texts[i]) for i in ids]
        if name not in self.models:  # load and warm up first, so loading is not counted as reranking time
            try:
                model = self.loader(name)
            except ImportError:
                raise RerankerUnavailable("Live mode needs the rerankers: pip install -r demo/requirements-live.txt")
            except Exception as e:  # no internet, blocked site, full disk: the library raises many types
                raise RerankerUnavailable("%s could not be loaded (%s). The first live question needs internet access."
                                          % (name, type(e).__name__))
            model.predict(pairs[:1])
            self.models[name] = model
        t0 = time.perf_counter()
        scores = self.models[name].predict(pairs)
        ms = (time.perf_counter() - t0) * 1000
        return [i for _, i in sorted(zip(scores, ids), key=lambda x: -float(x[0]))], ms

    def run(self, question):
        retrieved = self.bm25.rank(question, self.k)
        cheap, cheap_ms = self._rerank(CHEAP, question, retrieved)
        steps = [self._step("Retrieval (BM25)", retrieved, None), self._step("Cheap reranker (MiniLM)", cheap, cheap_ms)]
        changed = cheap[0] != retrieved[0]
        if changed:
            final, ms = self._rerank(EXPENSIVE, question, retrieved)
            steps.append(self._step("Expensive reranker (BGE)", final, ms))
        else:
            final = cheap
        return {"question": question, "changed": changed, "steps": steps, "best": self.clauses[final[0]],
                "ms": round(sum(s["ms"] or 0 for s in steps), 1)}

    def _step(self, name, order, ms):
        return {"name": name, "ms": None if ms is None else round(ms, 1),
                "top": [{k: self.clauses[i][k] for k in ("contract", "clause", "heading")} for i in order[:3]]}
