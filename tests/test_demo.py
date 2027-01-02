"""Checks of the web demo. Run from the repo root: pytest tests/test_demo.py

No model is downloaded: live mode is tested with stand-in rerankers.
"""
import json
import os
import sys

from fastapi.testclient import TestClient

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
from demo import app as web  # noqa: E402
from demo.live import CHEAP, EXPENSIVE, Live  # noqa: E402

client = TestClient(web.app)


def test_same_decisions_as_the_experiment():
    """The saved gates choose the same order, at the same cost, as in the main comparison."""
    seen = 0
    with open(os.path.join(ROOT, "results", "pq_e13_popqa.jsonl")) as f:
        for line in f:
            r = json.loads(line)
            names = {"ReTriage (offline)": None, "agreement rule": "Agreement rule"}
            if r["method"] not in names or web.replay.held_out[r["id"]] != r["seed"]:
                continue
            out = web.replay.run(r["id"])
            mine = out["retriage"] if names[r["method"]] is None else out["others"][3]
            assert (mine["order"], mine["ms"]) == (r["path"], round(r["ms"], 1)), r["id"]
            seen += 1
    assert seen == 2 * len(web.replay.questions)


def test_pages_and_errors():
    assert client.get("/").status_code == 200
    assert client.get("/health").json()["questions"] == 925
    assert client.get("/api/questions", params={"q": "author of fire"}).json()["questions"]
    assert client.get("/api/replay/4109854", params={"lam": 0.1}).json()["lambda"] == 0.1
    assert client.get("/api/replay/4109854", params={"lam": 7}).status_code == 422
    assert client.get("/api/replay/nope").status_code == 404
    assert client.post("/api/live", json={"question": ""}).status_code == 422


class StandIn:
    """Prefers clauses that contain one word."""

    def __init__(self, word):
        self.word = word

    def predict(self, pairs):
        return [float(self.word in text) for _, text in pairs]


def test_live_rule_runs_the_expensive_reranker_only_when_needed():
    question = "liability limit per event"
    first = Live().clauses[Live().bm25.rank(question, 1)[0]]
    agree = Live(lambda name: StandIn(first["text"])).run(question)
    assert not agree["changed"] and len(agree["steps"]) == 2 and agree["best"] == first
    loaded = []

    def loader(name):
        loaded.append(name)
        return StandIn("roof")

    differ = Live(loader, k=16).run(question)
    assert differ["changed"] and loaded == [CHEAP, EXPENSIVE] and differ["best"]["heading"] == "Maintenance"


def test_live_explains_a_missing_reranker(monkeypatch):
    def no_internet(name):
        raise ConnectionError

    monkeypatch.setattr(web, "live", Live(no_internet))
    answer = client.post("/api/live", json={"question": "How can I end the lease?"})
    assert answer.status_code == 503 and "could not be loaded" in answer.json()["detail"]
