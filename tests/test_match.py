"""Tiny check of --match: "US" is inside "focus" as a substring but not as a word.

Run from the repo root: python3 tests/test_match.py (or pytest tests/).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))

from rerank_eval import first_hit_rank  # noqa: E402


def test_us_in_focus():
    texts = ["We focus on long-tail questions.", "He moved to the US in 1990."]
    assert first_hit_rank(texts, ["US"], "substring") == 1
    assert first_hit_rank(texts, ["US"], "word") == 2
    assert first_hit_rank(texts[:1], ["US"], "word") == 0


if __name__ == "__main__":
    test_us_in_focus()
    print("OK")
