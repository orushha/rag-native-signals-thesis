"""ReTriage demo. From the repo root: uvicorn demo.app:app, then open http://127.0.0.1:8000"""
import os
import threading
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from demo.live import Live, RerankerUnavailable
from demo.replay import Replay

HERE = os.path.dirname(os.path.abspath(__file__))
app = FastAPI(title="ReTriage demo")
replay, live = Replay(), Live()
one_at_a_time = threading.Lock()  # the rerankers share one CPU, so parallel runs would distort the times


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=300)


@app.get("/", include_in_schema=False)
def page():
    return FileResponse(os.path.join(HERE, "static", "index.html"))


@app.get("/health")
def health():
    return {"status": "ok", "questions": len(replay.questions)}


@app.get("/api/questions")
def questions(q: str = ""):
    return {"lambdas": replay.lambdas, "questions": replay.search(q)}


@app.get("/api/replay/{qid}")
def run_replay(qid: str, lam: Optional[float] = None):
    if qid not in replay.questions:
        raise HTTPException(404, "Unknown question")
    if lam is not None and lam not in replay.lambdas:
        raise HTTPException(422, "Choose one of %s" % replay.lambdas)
    return replay.run(qid, lam)


@app.post("/api/live")
def run_live(body: Question):
    try:
        with one_at_a_time:
            return live.run(body.question)
    except RerankerUnavailable as e:
        raise HTTPException(503, str(e))
