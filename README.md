# When Is Reranking Worth It? Cost-Aware Per-Query Reranker Selection for RAG

Code, results and LaTeX source of the MSc thesis by Orusha Thapa Magar, IT University of Copenhagen.

The thesis studies when a retrieval-augmented generation pipeline should rerank. For each question it
chooses between keeping the retrieval order, reranking with a cheap cross-encoder (MiniLM) and
reranking with an expensive one (BGE). It compares ReTriage, a small reinforcement learning agent, with
the training-free Agreement rule and with decision steps from related work.

## Contents

| Folder | What it holds |
|---|---|
| `src/` | Python code for scoring, decision steps, evaluation and figures |
| `slurm/` | Job scripts for the GPU runs on the HPC cluster |
| `results/` | Saved reranker scores, generated answers, result tables and intervals |
| `figures/` | Figures and the data behind them (`figures/data/`) |
| `docs/` | Experiment log with the command of every experiment, and notes on the data and the method |
| `thesis/` | LaTeX source of the thesis |
| `tools/` | Scripts that build the PDF and Word versions |
| `tests/` | Test of the answer matching |

## Reproduce the main results

The reranker scores are saved, so these commands need only a CPU, Python 3 with `numpy` and
`scikit-learn`, and a few minutes. Run them from the root of the repository.

Main setting on PopQA (Table B.1) and its bootstrap intervals:

```
python src/compare_deciders.py --tag popqa --per-query results/pq_e13_popqa.jsonl
python src/bootstrap_ci.py results/pq_e13_popqa.jsonl --preset e13 --tag e13_popqa
```

Replication of the Adaptive Re-Ranking benchmark (Table 6.2):

```
python src/ar_replication.py --ds scifact nfcorpus fiqa msmarco --router "results/ar_router_{ds}.jsonl"
```

The commands for TriviaQA, the transfer test and the answers are in `docs/experiment_log.md`. The
per-question decisions on TriviaQA (`results/pq_e13_trivia.jsonl`) are too large for the repository
and are created again by the TriviaQA command there.

New reranker scores or answers need a GPU. The job scripts in `slurm/` show how they were made.

## Names in the code

| In the code | In the thesis |
|---|---|
| keep order | No reranking |
| always MiniLM, always BGE | Always-MiniLM, Always-BGE |
| Genc et al. router | Adaptive Re-Ranking router |
| CRAG evaluator gate, Self-RAG critic gate | CRAG gate, Self-RAG gate |
