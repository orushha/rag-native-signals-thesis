"""Checks of the evaluation: ranking metrics, reranking cost and the bootstrap.

Run from the repo root: python tests/test_metrics.py (or pytest tests/).
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))

from bootstrap_ci import paired  # noqa: E402
from rl_decider import agreement, evaluate, metrics  # noqa: E402


def question(minilm_order):
    """One question with three passages. Only passage 1 holds the answer."""
    rel = [0, 1, 0]
    orders = {"keep": [0, 1, 2], "minilm": minilm_order, "bge": [1, 0, 2]}
    return {"orders": orders, "rel": rel, "wl": "WL1", "lat_m": 20.0, "lat_b": 100.0,
            "met": {p: metrics(o, rel) for p, o in orders.items()}}


def test_metrics():
    m = metrics([0, 1, 2], [0, 1, 0])
    assert m["MRR@10"] == 0.5
    assert m["Hit@1"] == 0.0
    assert m["Hit@10"] == 1.0
    assert abs(m["nDCG@10"] - 1.0 / math.log2(3)) < 1e-12
    assert metrics([0, 1], [0, 0])["MRR@10"] == 0.0


def test_agreement_rule_and_its_cost():
    same_first, new_first = question([0, 1, 2]), question([1, 0, 2])
    assert agreement(same_first) == "minilm"
    assert agreement(new_first) == "bge"
    assert evaluate([same_first], agreement, "cascade")["ALL"]["ms"] == 20.0
    assert evaluate([new_first], agreement, "cascade")["ALL"]["ms"] == 120.0


def test_bootstrap():
    low = {0: {str(i): {"m": 0.0} for i in range(50)}}
    high = {0: {str(i): {"m": 1.0} for i in range(50)}}
    data = {"low": low, "same": low, "high": high}
    assert paired(data, "low", "same", "m", B=200)[:3] == (0.0, 0.0, 0.0)
    assert paired(data, "high", "low", "m", B=200)[:3] == (1.0, 1.0, 1.0)


if __name__ == "__main__":
    test_metrics()
    test_agreement_rule_and_its_cost()
    test_bootstrap()
    print("OK")
