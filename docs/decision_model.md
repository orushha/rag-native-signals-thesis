# ReTriage, the decision model: method description, draft for the thesis

Status: frozen version, 23 Nov 2026. Code: `src/rl_decider.py` (offline training and
evaluation), `src/online_decider.py` (online learning). Results: experiment log E10 to E12.
Written so it can be moved into the Methods chapter with little change. Numbers are pilot results.

## 1. Idea in plain words

A retrieval pipeline has steps that cost time: a cheap reranker (MiniLM) and an expensive one
(BGE). Most questions do not need both, and some are made worse by reranking: the retriever
already had the right passage first. The decision model is a small learned controller that stands
at each point where a costly step could run, looks at what has been computed so far, and decides
whether to stop, continue, or fall back to an order that already exists. It learns by trial and
error (reinforcement learning): it is rewarded for a good final ranking and charged for the time
it spends, and it keeps learning while it is in use.

## 2. Where it sits

```
question -> Contriever (top k) -> [gate 1] -> MiniLM -> [gate 2] -> BGE -> [gate 3] -> final order
                                     |                    |                  |
                              stop: retriever    MiniLM order, or      BGE order, or fall back
                                   order         fall back, or BGE     to MiniLM / retriever order
```

Falling back costs nothing: the earlier orders already exist. This implements the supervisor's
point that reranking should not disturb a ranking that was already right.

## 3. State: what the decider sees (no labels)

- Gate 1, retriever only: score features (top score, gaps to ranks 2, 5 and 10, spread and mean of
  the top 10) and title signals (is the top passage's name in the question, share of top-10 names
  in the question, number of distinct names, other pages with the same name as the top page,
  qualified title such as "(novel)", share of the top 10 from the top page).
- Gate 2, plus MiniLM: MiniLM top score and margin, spread, agreement of MiniLM's and the
  retriever's top passage, where the retriever's top passage lands in MiniLM's order, which
  retriever rank MiniLM promotes, top-3 overlap, Spearman correlation of the two orders, the score
  gap between MiniLM's top passage and the retriever's top passage; title signals for MiniLM's top
  passage (same page as the retriever's top, same name only, name in the question, qualified).
- Gate 3, plus BGE: the same kinds of signals for BGE's order.

The title signals target the main failure found in RQ1: rerankers promote a passage about a
different entity with the same name.

## 4. Actions, reward and learning

- Actions: gate 1 {stop, run MiniLM}; gate 2 {MiniLM order, fall back to retriever order, run BGE};
  gate 3 {BGE order, fall back to MiniLM order, fall back to retriever order}.
- Reward: quality of the final order (MRR@10) minus lambda times reranker time, time in units of
  the mean BGE time. Lambda is the operator's cost knob (0.02 in the online runs).
- Advantage form: each gate estimates how much better each option is than the newest order on
  that path. Options whose quality is already known on the path (fall-backs) are learned from full
  feedback; the value of calling BGE only from questions where BGE was actually called (bandit
  feedback). Gate 1 and gate 2 use Q-learning targets that include what the next gate can still
  add. Measuring each option against the existing order removes most of the noise between easy and
  hard questions without changing which policy is optimal.
- Model: one MLP per gate, one hidden layer of 8 tanh units, 653 parameters in total (2.6 KB as
  float32); about 0.2 ms per decision on a laptop CPU.
- Online learning: questions arrive one at a time; epsilon-greedy exploration (5%, counted in the
  results); each question's observed outcomes go into a replay buffer and after every question each
  gate takes one Adam step on up to 32 stored questions (experience replay). "Warm" start: the
  decider is first trained offline on another dataset (TriviaQA) and then keeps learning on the
  new one (PopQA).
- Feedback assumption: after each question the quality of the orders computed on its path becomes
  known (in practice from answer labels or user feedback). Only orders that were actually computed
  are ever scored.

## 5. Environment: replay of saved scores

Both rerankers scored every question once on the HPC (`rerank_eval.py`). Because a cross-encoder
scores each (question, passage) pair independently, any path the decider takes gives exactly the
ranking a live run would give, so the pipeline can be replayed without a GPU. Reranker times are
the per-question times measured in those runs.

## 6. Evaluation protocol

- Workloads (supervisor's design): WL1 = questions where the retriever order has MRR@10 < 1,
  WL2 = MRR@10 = 1. WL1 shows whether a method fixes bad rankings; WL2 whether it damages good ones.
- Metrics: Recall@10, Hit@10, MRR@10, nDCG@10 (pool-based, relevant passages among the k
  candidates), Hit@1, reranker time per question, how often MiniLM and BGE run, and the decision
  step's own parameters and time.
- k = 20 candidates reranked, evaluated at 10, so Recall@10 and Hit@10 can change.
- Offline runs: 60/20/20 split stratified by workload, 5 seeds, lambda chosen on validation.
- Online runs: 5 random stream orders; results per window of 200 questions and by workload.
- Baselines: keep order, always MiniLM, always BGE, agreement rule (hand-made cascade), oracle.

## 7. Main results so far (PopQA, MRR@10, reranker ms per question)

| Method | ALL | WL1 | WL2 | ms |
|---|---|---|---|---|
| always BGE | 0.650 | 0.296 | 0.950 | 197 |
| agreement rule | 0.654 | 0.283 | 0.968 | 131 |
| ReTriage, online warm (whole stream) | 0.644 | 0.248 | 0.980 | 80 |
| ReTriage, online warm (last 200 questions) | 0.647 | | | 105 |

## 8. Findings that shaped the design

- Score signals alone cannot beat the agreement rule, whatever the learner: a full-information
  model that sees every score after both rerankers ran still scores below the rule (E10d).
- Title signals add information on PopQA (entity questions) but little on TriviaQA (E11).
- Online learning lets the decider adapt to a new dataset; starting from another dataset helps (E12).

## 9. Limitations

- ReTriage fixes fewer bad rankings (WL1) than always BGE or the agreement rule.
- Learning needs feedback on answer quality after each question.
- Reranker times come from an RTX 2070; SciFact times at k = 20 are scaled from the k = 100 run.
- Title signals assume Wikipedia-style passages with titles.
