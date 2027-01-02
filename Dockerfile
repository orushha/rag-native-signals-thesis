# The ReTriage demo.
#   docker build -t retriage .                        saved PopQA questions
#   docker build -t retriage --build-arg LIVE=1 .     also typed questions (large, adds PyTorch)
#   docker run --rm -p 8000:8000 retriage             then open http://127.0.0.1:8000
FROM python:3.13-slim
ARG LIVE=0
WORKDIR /app
COPY requirements.txt ./
COPY demo/requirements.txt demo/requirements-live.txt demo/
RUN pip install --no-cache-dir -r requirements.txt -r demo/requirements.txt \
    && if [ "$LIVE" = "1" ]; then pip install --no-cache-dir -r demo/requirements-live.txt; fi
COPY src src
COPY demo demo
COPY results/rerank_per_query_title_k20_scores.jsonl results/rerank_per_query_title_k20.csv \
     results/titles_popqa_k20.jsonl results/rq3_popqa_qwen7b_k20.jsonl results/
RUN useradd --create-home app
USER app
EXPOSE 8000
CMD ["uvicorn", "demo.app:app", "--host", "0.0.0.0", "--port", "8000"]
