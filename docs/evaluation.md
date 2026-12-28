# Evaluation overview

How this project was evaluated, and what each experiment number means. **E3 is short for experiment 3.** The
numbers follow the order in which the experiments were planned. The full notes and the command of every experiment are in the
[experiment log](experiment_log.md).

## How the evaluation works

| Part | Choice |
|---|---|
| Ranking quality | MRR@10 in the main setting, nDCG@10 on BEIR, Hit@1 and Hit@10 as support |
| Answer quality | Share of questions where the model's answer contains an accepted answer |
| Cost | Reranking time per question in milliseconds |
| Data split | 60% training, 20% validation, 20% test, repeated with five random seeds |
| Significance | Paired bootstrap over questions, 95% intervals |
| Baselines | No reranking, always the cheap reranker, always the expensive one |
| Related work | CRAG, Self-RAG and Adaptive Re-Ranking, used as decision steps on the same data |
| Error analysis | All 62 PopQA cases where the expensive reranker broke a correct ranking, read by hand |

## Which experiments answer what

### Ranking: do rerankers help, and where do they fail?

| Eval | Question | Result file in `results/` |
|---|---|---|
| E1, E2 | Does reranking put the answer first more often? | `rerank_per_query_title.csv` |
| E3 | How much could a perfect decision gain? | `e3_title.txt` |
| E2e, E14 | Does it help to rerank more passages? | `e14_depth_scifact_msmarco.txt` |
| E19 | Do the findings hold with a stricter relevance label? | `e19_gold_page_popqa.txt` |
| E23 | Which question types gain most from reranking? | `e23_relations_popqa.txt` |
| E32 | Why do strong rerankers push correct passages down? | `rq1_bge_breaks_k20_hand.csv` |

### Decisions: which step chooses best?

| Eval | Question | Result file in `results/` |
|---|---|---|
| E4, E4b, E7 | Can a simple classifier choose the reranker? | `e4b_cascade_title.txt` |
| E10, E11 | Can reinforcement learning do it? This became ReTriage. | `e10_rl_popqa_k20_titles_fb.txt` |
| E12 | Can it keep learning while it runs? | `e12_online_popqa_from_trivia.txt` |
| **E13** | **Main comparison of all strategies** | `e13_compare_popqa.txt`, `e13_compare_trivia.txt` |
| E15, E17, E29 | Do other training methods or signals help? | `e15_anchored_popqa.txt`, `e29_qtype_popqa.txt` |
| E21 | What if the expensive reranker is even stronger? | `e13_compare_m3_popqa.txt` |

### Transfer: does it work on new data?

| Eval | Question | Result file in `results/` |
|---|---|---|
| E5 | Train on one dataset, test on another | `e5_transfer_trivia_to_popqa.txt` |
| E16 | What if the questions change over time? | `e16_shift_mixed.txt` |
| E24 | Can the Adaptive Re-Ranking paper be replicated? | `e24_ar_replication_beir.txt` |
| **E25** | **Eight BEIR datasets, four of them never seen in training** | `e25_ar_pooled.txt`, `e25_ci_pooled.txt` |
| E27 | Why does the router that reads only the question fail? | `e27_router_errors.txt` |
| E31 | Does more training data fix it? | `e31_ar_pooled50k.txt` |

### Answers and speed: does it matter in a RAG system?

| Eval | Question | Result file in `results/` |
|---|---|---|
| E18, E22 | Does better ranking give better answers? | `e18_rq3_popqa_qwen7b_k20_n1.txt` |
| E20 | How fast are the rerankers and decision models on the same GPU? | `e20_latency_a30.txt` |
| E26, E30 | How much of a query is reranking time? | `e26_gen_latency_a30.txt` |

## Not everything worked

- **Online learning (E12, E16)** did not beat the simple Agreement rule, also not when the questions changed.
- **A small neural network (E7)** was no better than logistic regression as a router.
- **Adding the question type (E29)** saved time but did not improve the ranking significantly.
