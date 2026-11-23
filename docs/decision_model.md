# The decision model (method description, draft for the thesis)

Status: version 1, 23 Nov 2026. Code: `src/rl_decider.py`. Results: experiment log E10.
Written so it can be moved into the Methods chapter with little change.

## 1. Idea in plain words

A retrieval pipeline has steps that cost time: a cheap reranker (MiniLM) and an expensive one
(BGE). Most questions do not need both, and some are made worse by reranking (the retriever
already had the right passage first). The decision model is a small learned controller that
stands at each point where a costly step could run, looks at what has been computed so far, and
decides whether to stop or continue. It learns by trial and error (reinforcement learning): it is
rewarded for a good final ranking and charged for the time it spends.

## 2. Where it sits

```
question -> Contriever (top k) -> [gate 1] -> MiniLM reranks -> [gate 2] -> BGE reranks
                                     |                             |
                                   stop: retriever order         stop: MiniLM order
```

Possible outcomes per question: keep the retriever order (no reranker), MiniLM order, or BGE
order (reached after MiniLM has run). The decision model replaces the hand-made agreement rule
used so far ("call BGE only if MiniLM's top passage differs from the retriever's").

## 3. Formulation

- **State at gate 1** (retriever only, 6 numbers): top score, gaps between the top score and
  ranks 2, 5 and the end of the top 10, standard deviation and mean of the top-10 scores.
- **State at gate 2** (gate-1 state plus 9 MiniLM numbers): MiniLM top score and margin, spread of
  MiniLM scores, whether MiniLM's top passage equals the retriever's (agreement), where the
  retriever's top passage lands in MiniLM's order, which retriever rank MiniLM promotes to the top,
  overlap of the two top-3 sets, Spearman correlation of the two top-10 orders, and how far
  MiniLM scores the retriever's top passage below its own top passage. These "difference"
  features describe how much the two rankings disagree.
- **Actions:** gate 1: stop or run MiniLM; gate 2: stop or run BGE.
- **Reward:** quality of the final order (MRR@10 by default) minus lambda times reranker time,
  with time measured in units of the mean BGE time on the training set. Lambda is the operator's
  cost knob.
- **Advantage form (variance reduction):** each gate learns the value of continuing relative to
  stopping, measured against the order that already exists on that path:
  - gate 2: A2(s2) = E[ q(BGE) - q(MiniLM) - lambda * c_BGE ], learned only on questions where BGE
    was actually called (bandit feedback);
  - gate 1: A1(s1) = E[ q(MiniLM) - q(retriever) - lambda * c_MiniLM + max(0, A2(s2)) ], a
    Q-learning target that includes what gate 2 will still add.
  The policy continues at a gate when its advantage is positive. Measuring each step against the
  existing order removes most of the noise between easy and hard questions without changing which
  policy is optimal.
- **Model:** one small MLP per gate (one hidden layer of 8 tanh units), 202 parameters in total
  (0.8 KB). Trained with Adam, minibatches of 32, epsilon-greedy exploration decaying from 1.0 to
  0.05 over the first 60% of training.
- **Environment:** a replay of saved scores. Both rerankers scored every question once, so any
  path can be looked up without a GPU; a path gives exactly the ranking a live run gives, because
  a cross-encoder scores each (question, passage) pair independently. Training takes seconds to a
  minute on a CPU.

## 4. Evaluation protocol

- Splits: 60/20/20 train, validation and test, stratified by workload, seeds 0 to 4; mean over
  seeds on test.
- Lambda grid 0 to 1; two operating points chosen on validation only: "max" (best validation
  quality) and "match" (largest lambda whose validation quality is within 0.005 of always BGE).
- Workloads (supervisor's design): WL1 = questions where the retriever order has MRR@10 < 1,
  WL2 = MRR@10 = 1. WL1 shows whether a method fixes bad rankings; WL2 shows whether it damages
  good ones. On WL2 a wrong decision should cost only time, not quality.
- Metrics: Recall@10, Hit@10, MRR@10, nDCG@10 (pool-based: relevant passages among the k
  candidates), Hit@1, reranker time per question, share of questions calling MiniLM and BGE, and
  the decision step's own parameters and time per decision.
- k = 20 candidates reranked, evaluated at 10, so Recall@10 and Hit@10 can change.
- Baselines: keep order, always MiniLM, always BGE, agreement cascade, oracle (best path per
  question, ties to the cheapest).

## 5. Limitations of version 1 (to address)

- With 840 training questions (PopQA) the per-question gain of BGE over MiniLM is small (about
  +0.02 MRR when they disagree) compared with its noise, so the learned gates are noisy.
- Gate 1 sees only retriever scores, which are a weak signal (consistent with Genc et al.).
- Latency is from the RTX 2070 runs; SciFact times at k = 20 are scaled from the k = 100 run.
