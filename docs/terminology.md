# Names used in the thesis

One name per strategy, defined once in the method chapter (a table before any result) and used the
same way in the text, tables, figures and captions. Write "Always-BGE" with a hyphen, so it reads as
a name and not as "we always use BGE".

## Why we compare against "Always" strategies

A decision step such as ReTriage is only worth having if it is at least as good as the simple
alternatives that make the same choice for every question, without deciding anything:

- **No reranking** is the cheapest possible pipeline (0 ms of reranking): the lower bound on cost.
- **Always-MiniLM** is the cheapest way to rerank every question.
- **Always-BGE** is what a RAG pipeline usually does when it uses a strong reranker: rerank everything.
  It is the setting studied by Jacob et al. (2025) and the quality a decision step should keep.

Together these "fixed strategies" span the range from cheapest to most expensive. A decision step
earns its place if it reaches the quality of the expensive one at a cost closer to the cheap ones.
Adaptive Re-Ranking (Genc et al., 2026), the closest related work, use the same three fixed pipelines (no reranking,
light reranker, heavy reranker) as baselines, so our comparison follows the same logic.

The **oracle** is the opposite end: the best path per question, chosen by looking at the answers.
It cannot be used in practice; it shows how much a perfect decision step could gain.

## Fixed strategies (the same choice for every question)

| Name in text | Short form | Definition |
|---|---|---|
| No reranking | No-rerank | Use the retriever's order of the candidates as it is. |
| Always-MiniLM | MiniLM | Rerank every question's candidates with the cheap reranker (cross-encoder/ms-marco-MiniLM-L-6-v2). |
| Always-BGE | BGE | Rerank every question's candidates with the expensive reranker (BAAI/bge-reranker-base). |
| Always-m3 | m3 | The same with BAAI/bge-reranker-v2-m3 (robustness check only). |

## Decision steps (a choice per question)

| Name in text | Short form | Definition |
|---|---|---|
| Agreement rule | Rule | Always run MiniLM; also run BGE only when MiniLM's top passage differs from the retriever's. No training. |
| ReTriage | ReTriage | The learned decision model of this thesis (three gates). Offline unless written "ReTriage (online)". |
| CRAG gate | CRAG | CRAG's evaluator (T5-large) used as a gate: keep the order if it judges the retrieval correct (score >= 0.59), else rerank with BGE. |
| Self-RAG gate | Self-RAG | Self-RAG's critic (7B) used as a gate: keep the order if it judges the top passage relevant, else rerank with BGE. |
| Adaptive Re-Ranking router | Adaptive Re-Ranking | The question-only BERT router of Adaptive Re-Ranking (Genc et al., ICTIR 2026), re-trained on our data. Write "Adaptive Re-Ranking (Genc et al., 2026)" at first mention; not the graph-based adaptive re-ranking (GAR) of MacAvaney et al. (2022). |
| Oracle | Oracle | The best path per question, chosen with the answers known: an upper bound, not a usable method. |

## Other terms

| Term | Meaning |
|---|---|
| Candidates (k) | The passages from the retriever that are given to the reranker (20 in the main results). |
| @10 | Quality measured on the top 10 of the final order (MRR@10, Hit@10, nDCG@10, Recall@10). |
| WL1 | Questions where the retriever's order is not already perfect (keep-order MRR@10 below 1): reranking has something to fix. |
| WL2 | Questions where the retriever's order is already perfect (keep-order MRR@10 = 1): reranking can only make it worse. |
| Fixed / broken | A question is fixed when its first passage gains the answer, broken when it loses it, compared with no reranking. |
| Pool ceiling | Share of questions with an answer passage anywhere among the candidates. |
| Reranker time | Time per question spent in rerankers; the decision step's own time is reported separately. |
