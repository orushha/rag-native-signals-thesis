# When Is Reranking Worth It?

**Cost-aware reranker selection for retrieval-augmented generation (RAG).**
MSc thesis project by Orusha Thapa Magar, IT University of Copenhagen.

Many RAG pipelines rerank every question with a slow cross-encoder. This is expensive, and sometimes it
makes a correct ranking worse. This project decides per question whether to rerank at all, use a
cheap reranker or pay for an expensive one.

> Think before you rerank.

**Contents:** [The problem](#the-problem) · [Main results](#main-results) · [How it works](#how-it-works) ·
[Evaluation](#evaluation) · [Data and models](#data-and-models) · [Quick start](#quick-start) · [Reproduce more](#reproduce-more) ·
[Where to look](#where-to-look) · [So far](#what-i-have-learned-so-far)

## The problem

A RAG system searches a collection, gives the best passages to a language model and lets it answer. The model
reads only the first few passages, so their order matters. A reranker improves the order, but a strong one takes
124 ms per question on an NVIDIA A30, against 22 ms for a small one.

Strong rerankers also get confused. For the question *"Who is the author of Fire?"* the retriever put the right novel first.
The strong reranker replaced it with a different novel that is also called *Fire*. So the project asks three questions:

1. What do rerankers do to the passage that holds the answer, and why do they sometimes push it down?
2. Can a small decision step keep the ranking quality with fewer expensive calls, also on new datasets?
3. Does it keep the quality of the final answers?

![The pipeline with its three decision gates](figures/f22_pipeline.png)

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

![Ranking quality against time per question](figures/f15_compact.png)

**Limits.** ReTriage does not beat the Agreement rule in this setting. Its advantages are lower cost and a cost
weight that can be adjusted. On TriviaQA the cheap reranker alone is already close to the best.

### On datasets it was not trained on

Difference in nDCG@10 to a BERT router that reads only the question (Adaptive Re-Ranking, Genc et al., 2026).
Positive means better than the router. A star marks a 95% bootstrap interval that excludes zero.

| Dataset | Seen in training | Agreement rule | ReTriage |
|---|---|---:|---:|
| SciFact | yes | +0.024* | +0.027* |
| NFCorpus | yes | +0.013* | +0.008* |
| FiQA | yes | +0.029* | +0.024* |
| MS MARCO | yes | +0.107* | +0.104* |
| ArguAna | no | +0.012* | -0.029* |
| Quora | no | +0.046* | +0.037* |
| DBPedia | no | +0.086* | +0.080* |
| FEVER | no | +0.131* | +0.127* |

The router learns how often a dataset needs each reranker, but not which of its questions need it.

### In the final answers

Share of PopQA questions that Qwen2.5-7B answers correctly when it reads one passage:

| No reranking | Always MiniLM | Always BGE | Agreement rule | ReTriage |
|---:|---:|---:|---:|---:|
| 51.4% | 53.1% | 56.0% | 56.8% | 56.6% |

ReTriage does not differ significantly from always using BGE or from the rule. With five passages, reranking no longer
helps on PopQA.

## How it works

1. A retriever returns the top passages for a question.
2. Gate 1 decides whether to stop or run the cheap reranker.
3. Gate 2 decides whether to keep that order, go back to the retrieval order or run the expensive reranker.
4. Gate 3 decides which of the three orders the language model reads.

The gates are small neural networks. They read score gaps, page titles and the agreement between the rankings.
They learn from a reward of ranking quality minus a cost for time:

```
reward = MRR@10 - lambda * (reranking time / mean time of the expensive reranker)
```

A larger `lambda` makes reranking more expensive, so the agent reranks less.

| Gate | Decides after | Options | Signals |
|---|---|---|---:|
| 1 | the retriever | stop, or run MiniLM | 12 |
| 2 | MiniLM | keep it, go back, or run BGE | 25 |
| 3 | BGE | keep it, or go back to MiniLM or the retriever | 36 |

The Agreement rule needs none of this. It always runs MiniLM, and runs BGE only if MiniLM puts a different
passage first.

## Evaluation

| What is tested | How |
|---|---|
| Ranking quality | MRR@10 and nDCG@10 on PopQA, TriviaQA and eight BEIR datasets |
| Answer quality | Accuracy of the answers from Qwen2.5 with 1, 3 and 5 passages |
| Speed | Rerankers, decision models and language models timed on one type of GPU (NVIDIA A30) |
| Transfer | Four datasets that were never seen in training |
| Significance | Five random splits and paired bootstrap intervals |
| Errors | 62 reranker mistakes read by hand |

The experiments are numbered E0 to E32. [`docs/evaluation.md`](docs/evaluation.md) says what each one tests, where
the result is, and what did not work.

## Data and models

| Part | What is used |
|---|---|
| Main questions | PopQA long tail (1,399) and TriviaQA (11,313), with 20 Wikipedia passages each |
| Transfer test | Eight BEIR datasets, with 50 passages from BM25 |
| Retrievers | Contriever-MS MARCO and BM25 |
| Cheap reranker | ms-marco-MiniLM-L-6-v2 (22.7M parameters) |
| Expensive rerankers | bge-reranker-base (278M) and bge-reranker-v2-m3 (568M) |
| Language models | Qwen2.5-7B-Instruct, and Qwen2.5-3B-Instruct as a check |
| Compared with | CRAG and Self-RAG used as gates, and the Adaptive Re-Ranking router |
| Evaluation | Five random splits, MRR@10, nDCG@10, answer accuracy, paired bootstrap intervals |

## Quick start

The reranker scores are saved in the repository, so you need no GPU and no model downloads.

```
git clone https://github.com/orushha/rag-native-signals-thesis.git
cd rag-native-signals-thesis
pip install -r requirements.txt
python tests/test_match.py
python tests/test_metrics.py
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
| [`docs/evaluation.md`](docs/evaluation.md) | All evaluations in one overview |
| [`src/rl_decider.py`](src/rl_decider.py) | ReTriage: the gates, the reward and the training |
| [`src/compare_deciders.py`](src/compare_deciders.py) | Comparison of all strategies |
| [`src/ar_replication.py`](src/ar_replication.py) | Replication on the BEIR datasets |
| [`src/generate_rq3.py`](src/generate_rq3.py) | Answer generation with Qwen2.5 |
| `slurm/` | GPU job scripts for the HPC cluster |
| `results/` | Saved scores, answers, result tables and intervals |
| `figures/` | Figures and the data behind them |
| `docs/` | Experiment log and notes on the data and the method |
| `pilot/` | Early experiments, not used in the thesis |

In the code, "keep order" is No reranking and "Genc et al. router" is the Adaptive Re-Ranking router.

## What I have learned so far

- **Start with the simple rule.** So far, one yes-or-no check is as good as the trained agent or better in most tests.
- **Keep reading the errors by hand.** 22 of the 62 "errors" turned out to be wrong labels, not reranker mistakes.
- **Look behind the average.** A reranker can look better on average and still break rankings that were right.
- **Time everything on one machine.** Times from different GPUs cannot be compared.

**Still curious about:** running the decision step in a live pipeline, using it with LLM rerankers, and searching
again when the answer was never retrieved.

## Tools

Python, PyTorch, Hugging Face Transformers, scikit-learn, NumPy, BM25, Contriever, cross-encoder rerankers,
Qwen2.5, SLURM.

## About

Written for the MSc in Software Design at the IT University of Copenhagen.
