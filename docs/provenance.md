# What this thesis takes from others (provenance)

Purpose: for the defence and the method chapter. For every outside source: what was taken
(formula, setting, model, data, code), what was not, and where it is used in this repository.
Update this file whenever something new is taken from someone else.

Rule of thumb: no code was copied from another project. Formulas and settings were taken from
papers and re-implemented; models and datasets were downloaded as released by their authors.

## 1. Adaptive Re-Ranking (Genc, Korukluoglu, Allan, ICTIR 2026; arXiv 2606.25249)

The closest related work. Name in the thesis: "Adaptive Re-Ranking (Genc et al., 2026)"; it is not
the graph-based adaptive re-ranking (GAR) of MacAvaney et al. (2022).

Taken from the paper (re-implemented, not copied):
- **Utility formula for labels (Eq. 1 and 2):** effectiveness e = 1/2 nDCG@10 + 1/2 MRR@10;
  utility u = (1 - lambda) e + lambda (1 - latency / slowest latency on that query); lambda = 0.05.
- **Three options:** BM25 only, BM25 + MiniLM (L6), BM25 + bge-reranker-v2-m3.
- **First stage:** BM25 with k1 = 1.2, b = 0.75, English stemming, documents as title + text,
  top 50 candidates.
- **Router recipe:** bert-base-uncased with a 3-label classification head, reads the query only;
  AdamW, learning rate 3e-5, 20 epochs, best model by validation accuracy; classes down-sampled
  to the minority class.
- **Datasets and metrics:** BEIR SciFact, NFCorpus, FiQA, MS MARCO (dev); nDCG@10, MRR@10, latency
  measured per query in single-query mode.

Where: `src/bm25_beir.py` (first stage), `slurm/bm25_beir.sh`, `slurm/rerank_beir.sh`,
`src/genc_router.py` (router recipe, main setting), `src/ar_router.py` and `slurm/router_beir.sh`
(router recipe, replication), `src/ar_replication.py` (labels, oracle and comparison table).

Not stated in the paper, chosen by me: router batch size 32, queries truncated and padded to 64
tokens; one router per dataset (the paper may pool all training queries; to check with the
supervisor).

Differences from the paper (state them in the thesis):
- BM25 index: bm25s with the Snowball stemmer; the paper used its own Python inverted index with
  NLTK tokenisation. First-stage scores can differ slightly.
- Splits: the paper uses a 75/25 train/test ratio on each dataset's official train split; this
  thesis trains on the official train split and evaluates on the official test (dev for MS MARCO)
  split. MS MARCO training uses a random sample of 10,000 training queries (seed 0), not all 502k.
  E31 repeats the pooled comparison with a sample of 50,000 (seed 0; it contains the 10,000).
- Hardware: the paper ran rerankers in FP16 on an L40S; the replication scores on a V100. Times
  are not compared across papers, only within this thesis.
- In the main thesis setting (Contriever, PopQA and TriviaQA), the same recipe is re-trained with
  BGE base as the heavy reranker and time in units of the mean BGE time.

Their public code (github.com/emirkaan5/adaptive-reranker, GPL-3): read to check settings, not
copied, not run. It differs from the paper (no stemming, 100 candidates by default, latency
averaged over the dataset); this thesis follows the paper.

## 2. CRAG (Yan et al., 2024)

- **Model:** the retrieval evaluator released by the CRAG authors (T5-large, fine-tuned on PopQA
  questions outside the long-tail test set), used as released.
- **Settings:** input "question [SEP] passage" as in their CRAG_Inference.py; top 10 passages;
  threshold 0.59 for a correct retrieval (their PopQA upper threshold).
- **Not used:** CRAG's web search and knowledge refinement. Only the evaluator, as a gate.
- Where: `src/baseline_deciders.py` (mode crag), `src/compare_deciders.py`.

## 3. Self-RAG (Asai et al., 2024)

- **Model:** the Self-RAG 7B critic (selfrag_llama2_7b), used as released.
- **Settings:** relevance score P([Relevant]) / (P([Relevant]) + P([Irrelevant])) with the prompt of
  their run_short_form.py; threshold 0.5 on the top passage.
- **Data:** the Self-RAG evaluation files for PopQA long tail and TriviaQA (20 Contriever passages
  per question), from a Hugging Face mirror (jesse-tong/selfrag-eval-data, checked against
  awinml/popqa_longtail), because the official link no longer works.
- Where: `src/baseline_deciders.py` (mode selfrag), `data/selfrag/`.

## 4. Jacob et al. (ReNeuIR at SIGIR 2025), "Drowning in Documents"

- Only the setting: always reranking with a strong cross-encoder (Always-BGE) and the question of
  reranking depth. No code, no model.

## 5. Datasets

| Dataset | Source | Used for |
|---|---|---|
| PopQA long tail (Mallen et al., 2023) | Self-RAG evaluation file + raw PopQA (relation, page title) | main setting |
| TriviaQA test (Joshi et al., 2017) | Self-RAG evaluation file | main setting |
| SciFact, NFCorpus, FiQA, MS MARCO (BEIR, Thakur et al., 2021) | official BEIR files, UKP server | depth study, Adaptive Re-Ranking replication |

## 6. Models (all used as released; the only model I trained on top of a released one is the router)

| Role | Model |
|---|---|
| Retriever | facebook/contriever-msmarco |
| Light reranker | cross-encoder/ms-marco-MiniLM-L-6-v2 |
| Heavy reranker | BAAI/bge-reranker-base; BAAI/bge-reranker-v2-m3 (check, and replication) |
| Generator | Qwen2.5-7B-Instruct, Qwen2.5-3B-Instruct |
| Router (Adaptive Re-Ranking) | bert-base-uncased, fine-tuned by me with their recipe |

## 7. Libraries

PyTorch, Hugging Face Transformers, sentence-transformers (CrossEncoder), scikit-learn, NumPy,
bm25s, PyStemmer, matplotlib.

## 8. My own work (not taken from anyone)

- ReTriage: the three gates, their signals (score, agreement and title signals), the reward with
  lambda, the fall-back options, offline and online training.
- The agreement rule (the general idea of a cascade is well known; using agreement between the
  retriever and the light reranker as the trigger is my design).
- The replay of saved scores, the WL1/WL2 analysis, the demotion analysis (RQ1), all figures.

## 9. AI assistance

Declared separately in the AI statement (thesis appendix), as ITU's generative AI guidelines
require: which tool, and what it was used for (code, figures, analysis scripts, drafting text).
