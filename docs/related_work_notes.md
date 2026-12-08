# Related work notes: cascades, adaptive reranking, depth (checked 18 Nov 2026)

Status per item: VERIFIED = I read the paper or its official abstract page; TO VERIFY = only seen
in a search result or a second-hand summary, check before citing.

## Closest work

| Work | What it does | How my work differs | Status |
|---|---|---|---|
| Genc, Korukluoglu, Allan, "Adaptive Re-Ranking", ICTIR 2026, arXiv 2606.25249 | BM25 top 50; a fine-tuned BERT router on the query text only picks no reranker, MiniLM-L6 or bge-reranker-v2-m3 per query. BEIR (FiQA, NFCorpus, MS MARCO, SciFact in-domain; FEVER, ArguAna, DBPedia, Quora zero-shot). 1.15 to 53x lower median latency than always BGE, nDCG@10 change -17.5% to +4.0%; router accuracy about 65%. Tested BM25 top-1/top-2 score gap and found it weak (Spearman at most 0.14). | Their decision is made before any reranker runs, from the query alone. Mine escalates after the cheap reranker, from its top-1 agreement with the retriever, needs no training, and is judged on end-to-end RAG answers. Their weak score-gap result matches my E4. | VERIFIED (arXiv PDF) |
| Yoon, Kim, Cho, Hwang, "AcuRank: Uncertainty-Aware Adaptive Computation for Listwise Reranking", NeurIPS 2025 | Adapts the amount and target of LLM listwise reranking computation per query with a Bayesian (TrueSkill) uncertainty model; TREC-DL and BEIR. | Adaptive computation inside one LLM reranker; no cheap-to-expensive escalation between models and no RAG answer evaluation. | VERIFIED (NeurIPS abstract page) |
| Novais et al., "Optimizing Efficiency in Multi-Stage Semantic Re-ranking Architectures", PROPOR 2026 | Evaluates a "semantic funnel": rerankers of increasing cost over shrinking candidate sets; Portuguese legal documents; 60.3% lower latency, about 2 points recall loss. | Classic cascade: every query passes all stages on fewer candidates. Mine keeps k fixed and decides per query whether the expensive stage runs. | VERIFIED (ACL Anthology abstract) |
| Ni, Bi, Guo, Wu, Han, Cheng, "Can LLM Rerankers Predict Their Own Ranking Performance?", arXiv 2606.03535 | Reranker-internal QPP for LLM rerankers: self-consistency over sampled rankings, verbalized confidence; TREC DL. Suggests using it to trigger stronger reranking but does not implement that step. | They predict quality; I use a cheap agreement signal to make the escalation decision and evaluate it end to end. | VERIFIED (arXiv PDF) |

## Depth

| Work | Finding | Relation | Status |
|---|---|---|---|
| Jacob, Lindgren, Zaharia, Carbin, Khattab, Drozdov, "Drowning in Documents: Consequences of Scaling Reranker Inference", ReNeuIR 2025 at SIGIR, arXiv 2411.11767 | Cross-encoders (incl. bge-reranker-v2-m3) gain little or lose recall as depth K grows ("phantom hits"); includes BEIR SciFact. | Consistent with my E2e/E6: rank 1 flat from k = 10 to 100 on SciFact while cost grows tenfold. | VERIFIED (arXiv PDF) |
| BRIGHT+ (Chen et al., 2025) | MiniLM at depth 100 worse than no reranking. | Same direction. | from earlier notes, re-check |

## Older ideas to cite as precedent

| Work | Idea | Status |
|---|---|---|
| Aslam and Pavlu, "Query hardness estimation using Jensen-Shannon divergence among multiple scoring functions", ECIR 2007 | Disagreement between ranked lists of several systems predicts query difficulty. Conceptual precedent for using retriever/reranker disagreement as a signal. | TO VERIFY (title seen in search results only) |
| Wang, Lin, Metzler, cascade ranking model, SIGIR 2011; Chen et al., cost-aware cascade ranking, SIGIR 2017 | Classic multi-stage cascades that prune candidates stage by stage. | TO VERIFY |
| ARDS (Gonzalez-Gamella et al., ICEIS 2026) | Described second-hand as a skip/rerank decision from retrieval score distributions. | TO VERIFY (paper not found yet) |
| Chifu et al., QPP limits, TOIS, doi 10.1145/3774427 | Limits of query performance prediction. | from earlier notes |

## Positioning sentence (draft, hedged)

Based on the literature reviewed so far, adaptive reranking work decides before reranking from the
query (Genc et al.) or adapts computation inside one LLM reranker (AcuRank), while multi-stage
funnels run every stage on shrinking pools. Using the cheap cross-encoder's top-1 agreement with
the dense retriever as a training-free trigger for the expensive cross-encoder, and measuring its
effect on end-to-end RAG answer accuracy, appears not to have been studied; disagreement between
rankings as a difficulty signal itself has precedent in query performance prediction.
