# PopQA: what the data set is and what it looks like in this thesis

Status: 28 Nov 2026. Supervisor's request (20 Nov): understand PopQA fully. Numbers below were
computed from `results/rerank_per_query_title_k20_scores.jsonl` and
`results/titles_popqa_k20.jsonl` (the same 1,399 questions and 20 passages used in E9 to E17),
except where a source is named. Facts about the original data set are from Mallen et al. (2023)
and should be checked against the paper before they go into the thesis.

## 1. In plain words

PopQA asks short factual questions about one named thing: a person, a film, a place, a book.
"What is Henry Feilden's occupation?", "Who is the author of Afternoon?". Many of these things
are obscure: few people read their Wikipedia page. That is the point of the data set: language
models know popular facts by heart but not rare ones, so for rare facts retrieval matters.

## 2. The original data set (Mallen et al., ACL 2023)

- 14,267 questions built from Wikidata triples (subject, relation, object), turned into questions
  with one template per relation, 16 relation types. Our copy of the raw file:
  `data/popQA_raw_questions.tsv` on the HPC (14,267 rows; fields include `question`, `s_pop`,
  `s_wiki_title`, `possible_answers`).
- `s_pop`: popularity of the subject, the monthly Wikipedia page views of its page.
- `possible_answers`: a list of accepted answer strings (aliases), e.g. "politician",
  "political leader", "political figure".

## 3. The subset used here: Self-RAG's long-tail PopQA

- 1,399 questions with `s_pop < 100`, the evaluation file of Self-RAG (Asai et al., 2024),
  `popqa_longtail.jsonl`. Hugging Face mirrors `jesse-tong/selfrag-eval-data` and
  `awinml/popqa_longtail` are byte-identical (E0).
- Each question comes with 20 retrieved Wikipedia passages (`ctxs`: title, text, score, scores
  descending), from Contriever-MS MARCO (E0, E6b). We do not retrieve PopQA ourselves.
- The `_w_gs` variant mixes 5 web-search results into ranks 6 to 10; not used (E0).
- Why this subset: it is the one Self-RAG and CRAG report on, so our numbers can be placed next
  to theirs, and rare entities are where retrieval and reranking matter most.

## 4. What the 1,399 questions look like

Relation types (from the `prop` field of raw PopQA, joined by question id, job 203019):

| Relation | Questions | Example |
|---|---|---|
| country | 274 | In what country is Union State Bank, Wisconsin? |
| author | 198 | Who is the author of Afternoon? |
| sport | 196 | What sport does 2012 Georgetown Hoyas men's soccer team play? |
| place of birth | 173 | In what city was Belarmino Mario Chipongue born? |
| occupation | 121 | What is Henry Feilden's occupation? |
| genre | 113 | What genre is Drive On? |
| director | 95 | Who was the director of City of Beautiful Nonsense? |
| composer | 48 | Who was the composer of One? |
| screenwriter | 42 | Who was the screenwriter for Death of a Batman? |
| religion | 40 | What is the religion of James Albert Duffy? |
| producer | 37 | Who was the producer of Benjamin Franklin, Jr.? |
| capital / capital of | 29 / 5 | What is Kluczewsko the capital of? |
| father | 27 | Who is the father of Carl Valentin Falsen? |
| mother | 1 | Who is the mother of Louis? |

- Popularity `s_pop` (monthly page views of the subject): median 67, quartiles 49 / 67 / 82,
  range 2 to 99. 1,307 of the 1,399 questions have `s_pop` between 30 and 99.
- Questions are short: median 6 words.
- Accepted answers per question: median 3, mean 4.2, up to 43 aliases.

## 5. What the retrieved passages look like

| Measure | Value |
|---|---|
| Retriever's first passage contains an answer string (Hit@1) | 0.542 |
| An answer string in the top 10 (Hit@10) | 0.731 |
| An answer string anywhere in the 20 | 0.771 |
| No passage in the 20 contains an answer string | 320 questions (22.9%) |
| Passages with an answer string, per question: 0 / 1 / 2 / 3 / 4 / 5 or more | 320 / 327 / 121 / 62 / 64 / 505 |
| Distinct Wikipedia pages among the 20 passages (median) | 17 |
| Top 10 holds another page with the same base name as the top page, e.g. "X" and "X (film)" | 15.0% |
| WL1 / WL2 at k = 20 (retriever's first passage wrong / right) | 641 / 758 |
| A passage from the question's own Wikipedia page (gold page) among the 20 | 899 questions (64.3%) |
| Retriever's first passage is from the gold page | 0.490 |
| Gold-page passages that contain an answer string | 63.4% |

## 6. What this means for the thesis

1. **The relevance label is loose.** "Relevant" means an accepted answer string appears in the
   passage. Short answers such as "One", "Louis" or a country name can appear by chance, and a
   passage can give the answer in other words. RQ1 found that about 40% of measured demotions are
   such label artefacts. With the stricter gold-page label (E19: the passage comes from the
   question's own Wikipedia page), the agreement rule and ReTriage are equal (MRR@10 0.571 both),
   so part of the rule's lead under the answer-string label comes from the loose label.
2. **Same-name entities are the main real difficulty.** Rare subjects often share a name with a
   more popular one ("One" the song vs other works called "One"). This is why title signals help
   ReTriage on PopQA (E11) and not on TriviaQA.
3. **A quarter of the questions cannot be helped by any reranker.** 22.9% have no answer passage
   in the 20 (E13c). Gains from reranking are bounded by the pool.
4. **The questions are templated and short.** A question-only router (Genc et al.) sees little
   that distinguishes easy from hard questions, which fits its weaker results in E13.
5. **Popularity.** All questions have `s_pop < 100` (median 67); the thesis results are about rare entities.
   Results on popular entities may differ (not tested).

## Open points

- Check the `s_pop` definition against Mallen et al. (2023). Note: the long-tail subset has 15
  `prop` values (capital and capital of are separate; no color questions).
- Relation breakdown of the main results (does ReTriage or the rule do better on some relations?)
  can be computed from `results/pq_e13_popqa.jsonl` without new runs.
