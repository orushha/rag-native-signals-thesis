"""Make the online version of the demo: one page and one data file, no server.

Run from the repo root: python demo/build_page.py site
The result is published on the gh-pages branch.
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
from demo.replay import Replay  # noqa: E402


def main(out):
    os.makedirs(out, exist_ok=True)
    replay, questions = Replay(), {}
    for qid in replay.questions:
        q = replay.run(qid)
        q["retriage"] = [replay.run(qid, lam)["retriage"] for lam in replay.lambdas]
        del q["lambda"]
        questions[qid] = q
    with open(os.path.join(out, "data.json"), "w") as f:
        json.dump({"lambdas": replay.lambdas, "questions": questions}, f, separators=(",", ":"))
    with open(os.path.join(ROOT, "demo", "static", "index.html")) as f:
        page = f.read()
    with open(os.path.join(out, "index.html"), "w") as f:
        f.write(page.replace("<script>", '<script>window.SAVED = "data.json";</script>\n<script>', 1))
    open(os.path.join(out, ".nojekyll"), "w").close()  # serve the files as they are
    print("saved", len(questions), "questions to", out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "site")
