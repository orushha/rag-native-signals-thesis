# When Is Reranking Worth It?

**Cost-aware reranker selection for retrieval-augmented generation (RAG).**
MSc thesis project by Orusha Thapa Magar, IT University of Copenhagen.

Many RAG pipelines rerank every question with a slow cross-encoder. This is expensive, and sometimes it
makes a correct ranking worse. This project decides per question whether to rerank at all, use a
cheap reranker or pay for an expensive one.

![The pipeline with its three decision gates](thesis/figures/f22_pipeline.png)

## Main results

- **Same ranking quality in less than half the time on PopQA.** ReTriage, a reinforcement learning agent with
  653 parameters, matches always using the expensive reranker with 44% of its reranking time.
- **A simple rule is hard to beat.** The Agreement rule runs the expensive reranker only when the cheap one
  changes the first passage. It needs no training and has the best MRR@10 on PopQA.
- **Look at the results, not only the question.** On eight BEIR datasets the Agreement rule beats a BERT router
  that reads only the question on all eight, and ReTriage beats it on seven.
- **Strong rerankers make mistakes too.** I read all 62 cases on PopQA where the expensive reranker moved a
  correct first passage down. 40 were real errors, and 30 of those confused entities with similar names.

| Strategy | PopQA MRR@10 | PopQA ms | TriviaQA MRR@10 | TriviaQA ms |
|---|---:|---:|---:|---:|
| No reranking | 0.600 | 0 | 0.606 | 0 |
| Always the cheap reranker (MiniLM) | 0.640 | 40 | 0.673 | 33 |
| Always the expensive reranker (BGE) | 0.652 | 197 | 0.677 | 166 |
| **Agreement rule** | **0.660** | 133 | **0.677** | 140 |
| **ReTriage** | 0.651 | 87 | 0.673 | 83 |

Time is the mean reranking time per question on an NVIDIA RTX 2070.

![Ranking quality against time per question](thesis/figures/f15_compact.png)

**Limits.** ReTriage does not beat the Agreement rule in this setting. Its advantages are lower cost and a cost
weight that can be adjusted. On TriviaQA the cheap reranker alone is already close to the best.

## How it works

1. A retriever returns the top passages for a question.
2. Gate 1 decides whether to stop or run the cheap reranker.
3. Gate 2 decides whether to keep that order, go back to the retrieval order or run the expensive reranker.
4. Gate 3 decides which of the three orders the language model reads.

The gates are small neural networks. They read score gaps, page titles and the agreement between the rankings.
They learn from a reward of ranking quality minus a cost for time.

## Quick start

The reranker scores are saved in the repository, so you need no GPU and no model downloads.

```
git clone https://github.com/orushha/rag-native-signals-thesis.git
cd rag-native-signals-thesis
pip install -r requirements.txt
python tests/test_match.py
python src/compare_deciders.py --tag popqa --per-query results/pq_e13_popqa.jsonl
```

The last command trains ReTriage and prints the PopQA results in about a minute.

## Reproduce more

Bootstrap intervals for PopQA:

```
python src/bootstrap_ci.py results/pq_e13_popqa.jsonl --preset e13 --tag e13_popqa
```

Replication of the Adaptive Re-Ranking benchmark (Table 6.2):

```
python src/ar_replication.py --ds scifact nfcorpus fiqa msmarco --router "results/ar_router_{ds}.jsonl"
```

The commands for all other experiments are in [`docs/experiment_log.md`](docs/experiment_log.md). The per-question
decisions on TriviaQA are too large for the repository and are created again by the command there. New
reranker scores or answers need a GPU, and the job scripts are in `slurm/`.

## Where to look

| Path | What it holds |
|---|---|
| [`src/rl_decider.py`](src/rl_decider.py) | ReTriage: the gates, the reward and the training |
| [`src/compare_deciders.py`](src/compare_deciders.py) | Comparison of all strategies |
| [`src/ar_replication.py`](src/ar_replication.py) | Replication on the BEIR datasets |
| [`src/generate_rq3.py`](src/generate_rq3.py) | Answer generation with Qwen2.5 |
| `slurm/` | GPU job scripts for the HPC cluster |
| `results/` | Saved scores, answers, result tables and intervals |
| `docs/` | Experiment log and notes on the data and the method |
| `thesis/` | LaTeX source of the thesis |
| `pilot/` | Early experiments, not used in the thesis |

In the code, "keep order" is No reranking and "Genc et al. router" is the Adaptive Re-Ranking router.

## Tools

Python, PyTorch, Hugging Face Transformers, scikit-learn, NumPy, BM25, Contriever, cross-encoder rerankers,
Qwen2.5, SLURM.

Claude was used as an assistant for code and text, as described in the thesis (Appendix A).
