# Experiment log

One entry per experiment: goal, setup, command, result, what it means, next step.
All numbers are from single runs on PopQA long tail and count as pilot-level until
the held-out router experiments (E4 onward) are done.

Shared setup unless stated otherwise:

- Data: `data/selfrag/popqa_longtail.jsonl` (Self-RAG eval file, 1,399 questions, s_pop < 100).
- Candidates: the first k = 10 Contriever passages per question, in retriever order.
- Rerankers: `ms-marco-MiniLM-L-6-v2` (cheap) and `bge-reranker-base` (expensive), cross-encoder logits, max_length 512.
- Label: a passage is relevant if it contains an answer alias (case-insensitive). "Loose" = substring (PopQA convention), "strict" = whole word (`--match word`).
- Hardware: ITU HPC, one NVIDIA RTX 2070 (8 GB), `scavenge` partition.
- Fixes / breaks: question moves from "correct passage not at rank 1" to "at rank 1" (fix) or the reverse (break), relative to retriever order.

## Compute and models (reference for the methods chapter, 18 Nov 2026)

**Why the HPC.** The rerankers and the generator need a GPU; Qwen2.5-7B alone needs about 15 GB
of GPU memory in bfloat16. The project rules also say no models run on my laptop. ITU's HPC gives
students GPU time through SLURM, and every run gets a job id, which makes runs traceable.

**Hardware.**

| Use | GPU | Partition | How it ran |
|---|---|---|---|
| Reranking runs (E1 onward), reranker timings | NVIDIA RTX 2070, 8 GB (as logged for E1) | `scavenge` | one question at a time, batch of passages per question |
| RQ3 generation | NVIDIA H100 | `scavenge`, `--gres=gpu:h100:1` given at submit time | batches of 16 questions |
| Routers, MLPs, analysis, figures | CPU | n/a | scikit-learn, seconds to minutes |

Not used: `dgx1` (needs the `-A students` account flag) and `acltr` (queue of several days; the
default in `slurm/rq3_generate.sh` but overridden at submit time).

TO VERIFY before writing the thesis: most job files request "any 1 GPU" (`--gpus=1`), so later
reranking jobs may have landed on another GPU type. Check per job on the HPC with
`sacct -j <jobid> -o JobID,JobName,NodeList,AllocTRES%60` (and the `nvidia-smi` line in each log
where it exists). Reranker latencies are only comparable if measured on the same GPU type.

**Models.** Parameter counts are the commonly reported sizes; confirm on each model card before citing.

| Role | Model (local path under `models/`) | Size | Notes |
|---|---|---|---|
| Retriever (PopQA, TriviaQA passages) | Contriever-MS MARCO, via the Self-RAG eval files | about 110M (BERT-base) | passages come precomputed in the Self-RAG files |
| Retriever (SciFact) | `facebook/contriever-msmarco` (main), `facebook/contriever` (unsupervised, E6) | about 110M | `src/beir_retrieve.py` |
| Cheap reranker | `cross-encoder/ms-marco-MiniLM-L-6-v2` | about 22M | cross-encoder, max_length 512, input "title. text" |
| Expensive reranker | `BAAI/bge-reranker-base` | about 278M | cross-encoder, same input |
| Generator (RQ3) | `Qwen/Qwen2.5-7B-Instruct` | about 7.6B | bfloat16, greedy decoding, max 32 new tokens, top 5 passages |
| Routers | scikit-learn LogisticRegression, MLPClassifier (32, 16) and (64, 32) | tiny | CPU |
| Planned (E8) | `BAAI/bge-reranker-v2-m3` | about 568M | stronger expensive reranker, not run yet |

**Software.** `env/` (Python 3.6) for reranking; `env310/` (Python 3.10, torch 2.5.1 + CUDA 12.1,
transformers 4.49, scikit-learn 1.7) for vectors, MLPs and the generator. All jobs run with
`TRANSFORMERS_OFFLINE=1` and `HF_HUB_OFFLINE=1` (models are stored locally in `models/`).

**AI assistance.** Analysis scripts, SLURM job files, figures and drafts of this log were written
with Claude (Anthropic) as a coding assistant; I designed the experiments, ran all jobs and checked
the results. To be declared in the thesis as the ITU generative AI guidelines require.

---

## E0: data check (17 Nov 2026)

**Goal.** Find a PopQA file with retrieved passages and confirm its format.

**Finding 1.** The old `data/popqa_longtail_w_gs.jsonl` on the HPC was the raw PopQA
questions TSV (14,267 rows, no passages). Renamed to `data/popQA_raw_questions.tsv`.
The pilot numbers (91.27% Hit@1, 72.83%) cannot have come from this file and are not used.

**Finding 2.** The official Self-RAG Google Drive link for `eval_data` is dead.
Downloaded from two Hugging Face mirrors instead:

- `jesse-tong/selfrag-eval-data` (full `eval_data` folder, includes TriviaQA)
- `awinml/popqa_longtail`

`popqa_longtail.jsonl` from both mirrors is byte-identical
(md5 `3261df460235651631ec3c9e1160cc99`), 1,399 rows, 20 passages per question,
every passage has `title`, `text`, `score`, scores descending. Wikipedia titles,
so these are Contriever hits.

**Finding 3.** `popqa_longtail_w_gs.jsonl` has 25 passages per question: the same
Contriever list with 5 unscored items (web search results, some empty "Category:" pages)
inserted at ranks 6 to 10.

**Decision.** Use `popqa_longtail.jsonl` (no web results) for the reranking diagnostic,
because RQ1 is about how rerankers move Contriever passages.

---

## E1/E2: rerank top-10, text only, loose label (job 182538, commit d4385c4)

**Command.** `sbatch slurm/rerank_e1_e2.sh` (about 3 minutes).

**Result.**

| System | Hit@1 | Hit@5 | Hit@10 | MRR |
|---|---|---|---|---|
| Retriever order | 0.5418 | 0.6862 | 0.7305 | 0.6042 |
| MiniLM | 0.5776 | 0.7034 | 0.7305 | 0.6322 |
| BGE | 0.5254 | 0.7041 | 0.7305 | 0.6031 |

- MiniLM: change in Hit@1 +0.0357, 95% bootstrap CI [+0.0172, +0.0543]; 118 fixes, 68 breaks.
- BGE: change in Hit@1 -0.0164, CI [-0.0379, +0.0057]; 112 fixes, 135 breaks.
- 377 questions (26.9%) have no answer in the top 10.
- 305 questions have an answer of 2 characters or fewer (risk for the loose label).

**Meaning.** In this setting MiniLM helps at rank 1, BGE does not. Superseded as the
main setting by E2c (title + text); kept as an ablation.

---

## E2b: same as E1/E2 with strict whole-word label (job 182542)

**Command.** `sbatch slurm/rerank_e2b_word.sh` (`--match word`).

**Result.**

| System | Hit@1 | Hit@5 | Hit@10 | MRR |
|---|---|---|---|---|
| Retriever order | 0.4789 | 0.6447 | 0.7034 | 0.5504 |
| MiniLM | 0.5211 | 0.6655 | 0.7034 | 0.5835 |
| BGE | 0.4696 | 0.6690 | 0.7034 | 0.5556 |

- MiniLM: +0.0422, CI [+0.0236, +0.0608]; 125 fixes, 66 breaks.
- BGE: -0.0093, CI [-0.0315, +0.0129]; 121 fixes, 134 breaks.

**Meaning.** The loose label inflates absolute numbers by about 6 points at rank 1,
but the comparison between systems does not change.

**Open decision.** Loose label as primary (comparable with PopQA, Self-RAG, CRAG),
strict label for router training and as a robustness check. To confirm with Omar.

---

## E3: routing headroom, text only (`src/analyze_routing_room.py`)

**Goal.** How much can a per-question choice between keep, MiniLM and BGE gain over
the best fixed choice? Oracle = cheapest strategy that puts a relevant passage at rank 1.

| | Loose | Strict |
|---|---|---|
| Best fixed (MiniLM) Hit@1 | 0.5776 | 0.5211 |
| Oracle Hit@1 | 0.6512 | 0.5997 |
| Oracle minus best fixed | +0.0736 [+0.0608, +0.0879] | +0.0786 [+0.0650, +0.0936] |
| Oracle reranker calls | 153 (10.9%) | 169 (12.1%) |

**Meaning.** Clear headroom, but see E2c: part of it came from BGE being handicapped.

---

## E2c + E3: rerank with title + text, loose label

**Command.** `sbatch slurm/rerank_e2c_title.sh` (`--with-title`: reranker input is
`"<title>. <text>"`; the label still uses the text only, so labels are unchanged).
Analysis output in `results/e3_title.txt` on the HPC.

**Result.**

| System | Hit@1 | Hit@5 | MRR | ms/query (mean) | Fixes | Breaks |
|---|---|---|---|---|---|---|
| Retriever order | 0.5418 | 0.6862 | 0.6042 | 0 | | |
| MiniLM | 0.5804 | 0.7127 | 0.6374 | 18.2 | 121 | 67 |
| BGE | 0.5976 | 0.7134 | 0.6461 | 89.6 | 129 | 51 |

- Overlap of fixes: both 93, only MiniLM 28, only BGE 36. Breaks: both 28, only MiniLM 39, only BGE 23.
- Oracle Hit@1 0.6540; oracle minus best fixed (BGE) +0.0565, 95% CI [+0.0450, +0.0693].
- Oracle labels: keep 758, MiniLM 121, BGE 36, none 484. Oracle reranker calls 157 (11.2%).
- BGE vs retriever: +0.0558, 95% CI [+0.0379, +0.0743]. MiniLM vs retriever: +0.0386, CI [+0.0200, +0.0572].
- The job ran twice (182547, 182560) with identical numbers: the run is deterministic.

By retriever score gap between passage 1 and 2 (gap12), Hit@1:

| Quintile | gap12 range | keep | MiniLM | BGE | oracle |
|---|---|---|---|---|---|
| Q1 | 0.000 to 0.016 | 0.286 | 0.332 | 0.350 | 0.429 |
| Q2 | 0.016 to 0.041 | 0.379 | 0.414 | 0.461 | 0.543 |
| Q3 | 0.041 to 0.074 | 0.455 | 0.538 | 0.541 | 0.602 |
| Q4 | 0.074 to 0.163 | 0.696 | 0.718 | 0.732 | 0.786 |
| Q5 | 0.163 to 0.792 | 0.893 | 0.900 | 0.904 | 0.911 |

Exploratory, in-sample (not a result): reranking with BGE only for the 70% of questions
with the smallest gap12 gives Hit@1 0.5940 vs 0.5976 for always BGE, at about 30% fewer calls.

**Meaning.**

1. Without the title, BGE often cannot tell which entity a passage is about
   (for example "Feilden was born in Lincoln ..."). Adding the title cuts BGE's breaks
   from 135 to 51 and makes it the best fixed strategy. Missing context is one concrete,
   testable cause of demotions (RQ1).
2. Correction to E3 text-only: the pattern "rerankers hurt when the retriever is confident"
   was mostly an artefact of the missing title. With titles, reranking no longer hurts in
   the largest-gap quintile; it just adds little there (0.893 to 0.904).
3. The score gap still says where reranking has room: most oracle reranker labels are in
   Q1 to Q3, almost none in Q5 (1.8%).
4. A per-question router has about 5.6 points of headroom over always BGE (upper bound)
   and the oracle needs a reranker for about 11% of questions.

**Proposed decision (to confirm with Omar).** Title + text is the main setting from now on
(standard Contriever / Self-RAG format); text-only becomes an RQ1 ablation.

**Next.** E4: first held-out router experiment on the title + text results
(fixed train / validation / test split, score-gap rule, logistic regression,
query-only baseline, all compared against fixed strategies and the oracle).

---

## E4: first held-out router (`src/router_e4.py`, title + text, loose label)

**Goal.** RQ2: can a per-question choice between keep, MiniLM and BGE match or beat the
best fixed strategy with fewer reranker calls, using only information available before
any reranker runs?

**Setup.** 60/20/20 train/validation/test split, stratified by oracle label, seeds 0 to 4.
Methods, all tuned on train/validation only and scored once on test:

- gap rule: gap12 >= t_hi keep, t_lo <= gap12 < t_hi MiniLM, below t_lo BGE (grid of percentiles).
- lr_score: one logistic regression per strategy predicting P(rank 1) from s1, gap12, gap15, score_std;
  choose argmax P_s - lambda * cost_s.
- lr_query: same, from the question text only (TF-IDF words and character n-grams). Query-only baseline.
- Operating points: "max" = best validation Hit@1; "match" = cheapest setting reaching the best fixed
  strategy's validation Hit@1.

**Command.** `python3 src/router_e4.py results/rerank_per_query_title.csv --tag title`
(first run in the cloud session with scikit-learn 1.9; to be re-run on the HPC with 0.24 for the record).

**Result (mean over 5 seeds, test sets of 280 questions).**

| Method | Hit@1 | MRR | ms/query |
|---|---|---|---|
| keep | 0.539 | 0.603 | 0 |
| always MiniLM | 0.584 | 0.638 | 18.3 |
| always BGE | 0.599 | 0.649 | 89.5 |
| gap rule (max) | 0.581 | 0.637 | 40.5 |
| lr_score (max) | 0.589 | 0.640 | 43.2 |
| lr_query (max) | 0.594 | 0.645 | 52.0 |
| oracle | 0.652 | 0.684 | 6.2 |

Seed 0, paired bootstrap vs always BGE: lr_score/max +0.004 [-0.007, +0.014] at 60 ms;
lr_query/max -0.025 [-0.050, -0.004]. "match" was not reachable on validation for some seeds.

**Meaning.**

1. No router beats always BGE. The routers save 40 to 55% of the time at a cost of
   0.5 to 1.9 points of Hit@1 (pilot, test sets are small).
2. Compared with simply mixing always MiniLM and always BGE in the same proportion
   (the straight line between them on a cost/quality plot), the routers are within
   -0.8 to +0.3 points. So, in this setting, the pre-rerank features (retriever scores,
   question text) carry little information about which reranker a question needs.
3. The query-only router is not worse than the score-feature router here, so the
   claim "retrieval-native signals beat query-only routing" is not supported yet.
4. The oracle is still about 5 points above always BGE: the room exists, but the
   features used so far do not find it.

This is consistent with what Singh, Reddy and Chopra (2026) report for routers versus
the best fixed strategy, based on the literature reviewed so far.

**Next.** E4b cascade: always run MiniLM (18 ms), then decide whether BGE is worth
90 ms from what MiniLM did (does its top-1 agree with the retriever's, its score margin).
`rerank_eval.py` now also writes `top1pos_<model>`, `margin_<model>` and a
`*_scores.jsonl` file with per-passage scores and relevance flags (also needed for RQ1
manual inspection of demotions).

---

## E4b: cascade router (`src/cascade_e4b.py`, title + text, loose label)

**Goal.** E4 showed that pre-rerank features do no better than mixing fixed strategies.
Test a cascade: always run MiniLM, then decide whether BGE is worth calling from what
MiniLM did.

**Setup.** Same splits and protocol as E4 (seeds 0 to 4, 60/20/20, tuned on validation,
scored once on test). E2c re-run (job 182569, commit ea33a65, identical ranks) to save
MiniLM's top-1 position, score margin and per-passage scores
(`results/rerank_per_query_title_scores.jsonl`). Cascade time = MiniLM time on every
question + BGE time when called.

- agree_rule: call BGE only if MiniLM's top-1 is not the retriever's top-1. No tuning.
- margin_rule: call BGE only if MiniLM's top-1 vs top-2 margin is below t.
- lr_cascade: logistic regression P(rank 1) for MiniLM order and BGE order from retriever
  and MiniLM features; call BGE if P_BGE - P_MiniLM > lambda * BGE time.

MiniLM keeps the retriever's top-1 on 55.2% of questions.

**Result (mean over 5 seeds, test sets of 280).**

| Method | Hit@1 | MRR | ms/query | BGE called |
|---|---|---|---|---|
| keep | 0.539 | 0.603 | 0 | 0% |
| always MiniLM | 0.584 | 0.638 | 18.3 | 0% |
| always BGE | 0.599 | 0.649 | 89.7 | 100% |
| agree_rule | 0.604 | 0.650 | 57.8 | 44.6% |
| margin_rule (match) | 0.594 | 0.646 | 55.2 | 42.2% |
| lr_cascade (max) | 0.599 | 0.646 | 49.2 | 34.8% |
| cascade oracle | 0.636 | 0.669 | 23.0 | 5.3% |

Seed 0, paired bootstrap vs always BGE: agree_rule -0.004 [-0.018, +0.007];
lr_cascade/max +0.004 [-0.014, +0.021].

Against mixing always MiniLM and always BGE at the same average time:
agree_rule +1.1 points, lr_cascade/max +0.8, margin_rule +0.2.

**Meaning.**

1. First positive RQ2 result (pilot): the agreement rule, with no tuning, matches
   always BGE (0.604 vs 0.599) while calling BGE on 45% of questions and using 36% less
   time. The learned cascade matches it at 45% less time.
2. Unlike E4, the cascades sit above the line between the fixed strategies, so the
   cheap reranker's behaviour carries information the pre-rerank features do not:
   when MiniLM disagrees with the retriever, the question is worth a second opinion.
3. Differences to always BGE are within the CIs; the claim is "matches at lower cost",
   not "beats".
4. The cascade oracle (0.636 at 23 ms, BGE on 5%) shows there is still room.

**Caveats.** One dataset, 280-question test sets, loose label. The cascade always pays for
MiniLM, so "reranker calls" should be reported separately for each reranker.

**Next.** Robustness (strict label; text-only input), transfer to TriviaQA, RQ1 manual
inspection of BGE demotions using the per-passage scores, MLP methods (needs a newer
Python environment).

---

## E2d + E4b strict: title + text with the strict whole-word label (job 182571)

| System | Hit@1 | Hit@5 | MRR | Change in Hit@1 vs retriever |
|---|---|---|---|---|
| Retriever order | 0.4789 | 0.6447 | 0.5504 | |
| MiniLM | 0.5261 | 0.6733 | 0.5891 | +0.0472 [+0.0286, +0.0658] |
| BGE | 0.5325 | 0.6755 | 0.5930 | +0.0536 [+0.0350, +0.0729] |

Cascade on the strict label (`results/e4b_cascade_title_word.txt`, generated in the cloud
session with scikit-learn 1.9; mean over 5 seeds): always BGE 0.537 at 89.5 ms;
agree_rule 0.544 at 56.7 ms (BGE on 43.6%); lr_cascade/max 0.540 at 35.2 ms (BGE on 19.6%).

**Meaning.** The E4b conclusion holds under the strict label: the cascade matches always
BGE at 37 to 61% less time.

---

## RQ1: why do rerankers demote the answer-bearing passage? (`src/inspect_demotions.py`)

**Setup.** Title + text, loose label. For each break (retriever had a relevant passage at
rank 1, reranker does not) and fix, compare the answer-string label with a gold-page label
(passage title equals the question's `s_wiki_title`). Cases with passage text are in
`results/rq1_<model>_cases.md`; per-question metadata in `results/rq1_meta_rerank_per_query_title.csv`.

**Gold-page label, whole set.** The gold page is in the top 10 for 61.3% of questions.
Top-1 passage is from the gold page: retriever 0.490, MiniLM 0.504, BGE 0.528.

**Breaks, classified.**

| Type | BGE (51) | MiniLM (67) |
|---|---|---|
| A. Retriever top-1 is the gold page; reranker moves a different page to rank 1 | 26 (51%) | 33 (49%) |
| B. Reranker picks another passage of the gold page that lacks the answer string | 5 (10%) | 4 (6%) |
| C. Retriever top-1 is not the gold page; it contained the answer string anyway | 20 (39%) | 30 (45%) |

**Fixes.** BGE's new top-1 is from the gold page in 94 of 129 fixes (73%); MiniLM 87 of 121 (72%).

**Reading all 51 BGE breaks by hand (first pass).**

- Type A is almost always **same-name entity confusion**. PopQA long-tail questions name the
  subject only by its surface form, and BGE moves a different entity with the same or a
  similar name to rank 1: "Miss You" (1929 song vs the Rolling Stones song), "Fire",
  "Empire", "Eclipse", "Falling", "Opus" (different novels), "Vanity" (1935 vs 1947 film),
  "Henry Feilden" (politician vs Arctic explorer), "Walter Pfeiffer" (footballer vs rower).
  Often the other entity is better known, and its passage matches the question words well
  (for example "novel by", "song by") but is about the wrong subject.
- Type B: the right page, but a chunk without the answer (for example a career paragraph
  instead of the birth-date paragraph).
- Type C: mostly **label coincidences**. The retriever's top passage was about another
  entity but happened to contain a frequent answer string ("United States", "football",
  "Paris"), so it counted as correct. These are not real ranking errors by the reranker.
  A few are genuinely relevant (for example "South Orange Open", formerly the gold
  tournament's name).

**Meaning (pilot, one dataset).**

1. About 40% of measured demotions are artefacts of the answer-string label (type C), so
   the answer-string label overstates reranker harm. RQ1 should report both labels.
2. The main real failure is entity disambiguation: with titles, rerankers mostly fix
   questions by finding the gold page, and mostly break them by moving to a same-name
   entity. This also explains E2c: without titles, many passages do not say which entity
   they are about.
3. Router implication: questions whose top-10 contains several pages with the same base
   name (same title before the parenthesis) are where reranking is risky. This is a
   candidate feature for the next router round.

**Caveat.** The A/B/C split uses exact title match with `s_wiki_title`; redirects or
renamed pages can make a gold page look like "other page". The hand reading is a first
pass by one reader; categories should be double-checked on a second dataset.

---

## E4c: same-name title features (`src/title_features.py`, `--extra`)

**Goal.** Test whether the RQ1 finding (same-name entity confusion) gives a useful router feature.
Features from the top-10 titles only: n_pages, n_bases, top1_paren, same_base_top1,
max_same_base, top1_page_share (`results/title_feats_popqa.csv`).

**Descriptive (title + text, loose).** Questions where other top-10 pages share the top-1
page's base name are harder and gain less from BGE:

| same_base_top1 | n | keep Hit@1 | BGE Hit@1 | BGE fixes | BGE breaks |
|---|---|---|---|---|---|
| 0 | 1152 | 0.582 | 0.641 | 107 | 38 |
| 1 | 118 | 0.390 | 0.458 | 14 | 6 |
| 2 or more | 129 | 0.326 | 0.333 | 8 | 7 |

**Router results with the features added (mean over 5 seeds).**

| Method | Loose Hit@1 / ms | Strict Hit@1 / ms |
|---|---|---|
| always BGE | 0.599 / 89.7 | 0.537 / 89.5 |
| agree_rule (unchanged, no features) | 0.604 / 57.8 | 0.544 / 56.7 |
| lr_cascade/max without title features | 0.599 / 49.2 | 0.540 / 35.2 |
| lr_cascade/max with title features | 0.597 / 37.6 | 0.542 / 49.1 |
| lr_score/max without | 0.589 / 43.2 | (not run) |
| lr_score/max with | 0.586 / 38.9 | 0.536 / 20.8 |

**Meaning.** The features describe where reranking has little to gain (strongly ambiguous
lists: BGE fixes 8, breaks 7), but adding them to the logistic regression does not change
quality beyond the seed-to-seed spread (sd about 0.01 to 0.02). With 839 training questions
the linear models cannot use them; worth retrying with more training data (TriviaQA) or a
non-linear model. Reported as a negative result for now.

---

## E2e (part 1): candidate depth k = 1, 3, 5, 10 (`src/depth_analysis.py`, title + text, loose)

**Why.** Check whether reranking fewer or more than 10 passages changes the picture. A
cross-encoder scores every (question, passage) pair independently, so the top-k result for
any k up to the scored depth follows from one run. Part 1 uses the existing k = 10 scores;
part 2 (job `slurm/rerank_e2e_k20.sh`) scores all 20 Self-RAG passages.

**Result** (`results/e2e_depth_rerank_per_query_title.txt`; ms are estimates: time at k = 10 times k/10).

| k | keep | MiniLM | BGE | cascade (agree) | oracle | answer in top-k | ms MiniLM / BGE / cascade |
|---|---|---|---|---|---|---|---|
| 5 | 0.542 | 0.587 | 0.597 | 0.595 | 0.650 | 0.686 | 9 / 45 / 27 |
| 10 | 0.542 | 0.580 | 0.598 | 0.600 | 0.654 | 0.731 | 18 / 89 / 58 |

(Hit@1. The k = 10 row reproduces E2c exactly, which checks the script.)

**Meaning (preliminary).** Going from 5 to 10 candidates raises the share of questions with an
answer in the pool (0.686 to 0.731) but barely changes Hit@1 after reranking (BGE 0.597 to 0.598),
at twice the cost. The extra relevant passages at ranks 6 to 10 are rarely moved to rank 1.
Depth is a cost lever of its own; k = 20 will show whether this continues.

---

## E5: TriviaQA (job 182572) and transfer (`src/transfer_e5.py`)

**Data.** `data/selfrag/triviaqa_test.jsonl`: 11,313 questions, 20 Contriever passages each
(same Self-RAG format), top 10 reranked, title + text, loose label. 843 questions have an
answer of 2 characters or fewer. No gold-page field, so the RQ1 gold-page analysis is PopQA only.

**Fixed strategies (whole set).**

| System | Hit@1 | Hit@5 | Hit@10 | MRR | ms/query |
|---|---|---|---|---|---|
| Retriever order | 0.5160 | 0.7315 | 0.7831 | 0.6080 | 0 |
| MiniLM | 0.5992 | 0.7537 | 0.7831 | 0.6660 | 16.4 |
| BGE | 0.6075 | 0.7567 | 0.7831 | 0.6712 | 83.6 |

- BGE vs retriever +0.0915 [+0.0834, +0.0997]; 1,707 fixes, 672 breaks.
- MiniLM vs retriever +0.0832 [+0.0752, +0.0912]; 1,527 fixes, 586 breaks.
- Oracle Hit@1 0.6971 (+0.090 over BGE); oracle needs a reranker on 18.1% of questions.
- MiniLM keeps the retriever's top-1 on only 38.1% of questions (PopQA: 55.2%).

**In-domain routers and cascades (train and test on TriviaQA, mean over 5 seeds, test sets of 2,263).**

| Method | Hit@1 | ms/query | BGE called |
|---|---|---|---|
| always MiniLM | 0.6035 | 16.3 | 0% |
| always BGE | 0.6112 | 83.6 | 100% |
| agree_rule | 0.6109 | 67.9 | 61.6% |
| margin_rule (match) | 0.6055 | 37.6 | 25.6% |
| lr_cascade (max) | 0.6093 | 62.6 | 55.7% |
| lr_score router (max) | 0.6103 | 58.0 | |
| oracle | 0.6994 | 8.3 | |

**Transfer (train on one dataset, test on the other's same test splits; mean over 5 seeds).**

| Method | PopQA to TriviaQA | in-domain TriviaQA | TriviaQA to PopQA | in-domain PopQA |
|---|---|---|---|---|
| agree_rule (no training) | 0.611 / 67.9 ms | 0.611 / 67.9 ms | 0.604 / 57.8 ms | 0.604 / 57.8 ms |
| lr_cascade (max) | 0.608 / 50.4 ms | 0.609 / 62.6 ms | 0.602 / 60.6 ms | 0.599 / 49.2 ms |
| margin_rule (max) | 0.611 / 67.3 ms | 0.612 / 63.5 ms | 0.596 / 55.1 ms | 0.594 / 60.3 ms |
| lr_score router (max) | 0.591 / 40.7 ms | 0.610 / 58.0 ms | 0.590 / 57.7 ms | 0.589 / 43.2 ms |

(always BGE: TriviaQA 0.611 / 83.6 ms, PopQA 0.599 / 89.7 ms.)

**Meaning.**

1. Reranking helps much more on TriviaQA (+9 points) than on PopQA (+4 to +6), and MiniLM is
   almost as good as BGE there (0.604 vs 0.611 at a fifth of the time).
2. The cascades transfer: trained on one dataset, they keep the target's in-domain quality
   (within 0.3 points) and stay close to always BGE. The agreement rule needs no training
   and gives the same result in both directions.
3. The pre-rerank router (lr_score) transfers worse: PopQA to TriviaQA drops to 0.591, below
   always MiniLM, with high variance (sd 0.022).
4. On TriviaQA the savings are smaller than on PopQA (agree_rule 19% less time) because MiniLM
   disagrees with the retriever on 62% of questions, and MiniLM and BGE are close, so there is
   little quality to gain from escalation. The cheapest good option there is always MiniLM.

**Phase 1 status.** Diagnostic, first router round and one transfer pair done. Depth runs
(k = 20, jobs 182585 and 182587) pending.

---

## E2e (part 2): candidate depth up to k = 20 (job 182585, PopQA, title + text, loose)

**Command.** `sbatch slurm/rerank_e2e_k20.sh`, then
`python3 src/depth_analysis.py results/rerank_per_query_title_k20.csv 1 3 5 10 15 20`
(`results/e2e_depth_rerank_per_query_title_k20.txt`). The k = 10 row reproduces E2c exactly.
ms at k = 20 are measured (MiniLM 40.5, BGE 196.8); smaller k are scaled by k/20, an estimate.

| k | answer in top-k | keep | MiniLM | BGE | cascade (agree) | oracle | BGE Hit@5 | ms MiniLM / BGE / cascade |
|---|---|---|---|---|---|---|---|---|
| 3 | 0.647 | 0.542 | 0.580 | 0.594 | 0.589 | 0.625 | 0.647 | 6 / 30 / 16 |
| 5 | 0.686 | 0.542 | 0.587 | 0.597 | 0.595 | 0.650 | 0.686 | 10 / 49 / 30 |
| 10 | 0.731 | 0.542 | 0.580 | 0.598 | 0.600 | 0.654 | 0.713 | 20 / 98 / 64 |
| 15 | 0.757 | 0.542 | 0.582 | 0.598 | 0.601 | 0.660 | 0.718 | 30 / 148 / 99 |
| 20 | 0.771 | 0.542 | 0.582 | 0.597 | 0.603 | 0.665 | 0.720 | 41 / 197 / 132 |

(Hit@1 unless stated.) Whole-set run at k = 20: BGE vs retriever +0.0550 [+0.0357, +0.0751],
MiniLM +0.0400 [+0.0207, +0.0593].

**Meaning.**

1. Rank 1 saturates early: BGE reaches 0.594 at k = 3 and stays at 0.597 to 0.598 up to k = 20,
   while its cost grows about linearly (about 30 ms to 197 ms).
2. Deeper pools do hold more answers (0.647 at k = 3 to 0.771 at k = 20) and lift Hit@5 a little
   (BGE 0.686 to 0.720). This matters for RQ3, where the generator reads the top 5.
3. The cascade's advantage holds at every depth from 10 up (0.600 to 0.603, above always BGE),
   and the oracle headroom grows with depth (0.654 to 0.665).
4. Depth is a cost lever separate from the choice of reranker: for rank 1 alone, k = 5 gives
   nearly everything; for a top-5 context, k = 10 to 20 adds a few points of Hit@5.

---

## E5b: TriviaQA depth up to k = 20 (job 182587, title + text, loose)

`results/e2e_depth_trivia_rerank_per_query_title_k20.txt` (ms scaled from measured k = 20 times).

| k | answer in top-k | keep | MiniLM | BGE | cascade (agree) | BGE Hit@5 | ms BGE / cascade |
|---|---|---|---|---|---|---|---|
| 3 | 0.679 | 0.516 | 0.572 | 0.578 | 0.579 | 0.679 | 25 / 17 |
| 5 | 0.732 | 0.516 | 0.585 | 0.595 | 0.595 | 0.732 | 41 / 31 |
| 10 | 0.783 | 0.516 | 0.599 | 0.608 | 0.608 | 0.757 | 83 / 68 |
| 20 | 0.818 | 0.516 | 0.601 | 0.609 | 0.611 | 0.767 | 165 / 140 |

Same shape as PopQA: rank 1 flattens after k = 10 while cost doubles; the cascade calls BGE
more often on TriviaQA (48 to 65%), so it saves less time there.

---

## E6: BEIR SciFact, Contriever top-100 (job 182601; `src/beir_retrieve.py`, `--match qrels`)

**Data.** BEIR SciFact test: 300 claims, corpus 5,183 abstracts, 339 human relevance judgments
(md5 corpus `26537f8ae036fdb77d847ec4f7ac1858`, qrels `cd0b61fe12d16a9605897affe40e3f02`).
Retrieval by my own Contriever run over the whole corpus with `models/contriever`, which its
README identifies as `facebook/contriever` (unsupervised). The Self-RAG PopQA and TriviaQA passages
come from Contriever-MS MARCO (per the Self-RAG paper), so E6 uses a weaker retriever than E1 to E5;
E6b re-runs SciFact with `facebook/contriever-msmarco`. Relevance = qrels, so no
answer-string artefacts. Rerankers see "title. text"; batches of 32 pairs.

**Depth (`results/e2e_depth_scifact_rerank_per_query_k100.txt`; ms measured at k = 100, scaled below).**

| k | gold in top-k | keep | MiniLM | BGE | cascade (agree) | oracle | BGE Hit@5 | ms MiniLM / BGE / cascade |
|---|---|---|---|---|---|---|---|---|
| 10 | 0.803 | 0.517 | 0.577 | 0.603 | 0.610 | 0.683 | 0.770 | 52 / 229 / 149 |
| 20 | 0.840 | 0.517 | 0.577 | 0.600 | 0.603 | 0.690 | 0.790 | 104 / 459 / 305 |
| 50 | 0.907 | 0.517 | 0.577 | 0.607 | 0.613 | 0.697 | 0.803 | 261 / 1147 / 769 |
| 100 | 0.930 | 0.517 | 0.577 | 0.607 | 0.617 | 0.700 | 0.803 | 522 / 2294 / 1562 |

**Held-out routers at k = 10** (`src/slice_k.py` makes the k = 10 file from the k = 100 run;
validated on PopQA: slicing k = 20 to 10 reproduces the real k = 10 run with 0 mismatches).
Test sets are only 60 claims, so these are noisy (sd 0.01 to 0.03).

| Method (mean over 5 seeds) | Hit@1 | ms/query |
|---|---|---|
| always MiniLM | 0.567 | 52 |
| always BGE | 0.583 | 230 |
| agree_rule (no training) | 0.583 | 146 |
| lr_cascade/max, trained on SciFact | 0.577 | 101 |
| lr_cascade/max, trained on PopQA | 0.577 | 150 |
| lr_cascade/max, trained on TriviaQA | 0.577 | 153 |
| lr_score router/max, trained on SciFact | 0.570 | 39 |
| oracle | 0.650 | 21 |

**Meaning.**

1. Third dataset, different domain and human labels, same depth result: the pool holds the
   gold abstract far more often at k = 100 (93% vs 80% at k = 10), but BGE's rank 1 stays at
   0.60 to 0.61 while its time grows tenfold (229 ms to 2.3 s per claim). Hit@5 rises a little
   (0.770 to 0.803).
2. The agreement cascade is at or slightly above always BGE at every depth and calls BGE on
   42 to 45% of claims; at k = 100 that saves about 0.7 s per claim.
3. On SciFact the learned cascades and routers do not beat the training-free agreement rule,
   whether trained on SciFact (180 claims) or transferred from PopQA or TriviaQA. Across three
   datasets the agreement rule is the most robust cascade.
4. Because the labels are human judgments, the RQ1 label-artefact issue does not apply here,
   and the reranker gains (+8.7 points BGE at k = 10) are not inflated by it.

---

## E7 (part 1): small MLP instead of logistic regression (`src/mlp_e7.py`)

**Setup.** Same features, splits and operating points as E4 (pre-rerank routers) and E4b
(cascades); every logistic regression replaced by `MLPClassifier(hidden_layer_sizes=(32, 16),
alpha=1e-3, early_stopping=True)`. Run in the cloud session (scikit-learn 1.9). Mean Hit@1 over
5 seeds (ms per question in brackets).

| Method | PopQA | TriviaQA | SciFact (k = 10) |
|---|---|---|---|
| always BGE | 0.599 (90) | 0.611 (84) | 0.583 (230) |
| agree_rule (no training) | 0.604 (58) | 0.611 (68) | 0.583 (146) |
| pre-rerank router on scores, LR | 0.589 (43) | 0.610 (58) | 0.570 (39) |
| pre-rerank router on scores, MLP | 0.590 (56) | 0.602 (42) | 0.543 (65) |
| question-only router, LR | 0.594 (52) | 0.605 (47) | 0.553 (92) |
| question-only router, MLP | 0.574 (38) | 0.600 (48) | 0.550 (111) |
| learned cascade, LR | 0.599 (49) | 0.609 (63) | 0.577 (101) |
| learned cascade, MLP | 0.589 (52) | 0.607 (51) | 0.567 (83) |

**Meaning.** On these small feature sets, a small neural network is no better than logistic
regression and often worse (PopQA cascade 0.589 vs 0.599; SciFact router 0.543 vs 0.570), most
likely because there are few training questions (839, 6,787, 180) and few features. The
training-free agreement rule stays the best or equal-best cascade on all three datasets.
Next: E7 part 2, an MLP on Contriever vectors of the question and top-3 passages (richer input),
which needs an embedding job in `env310`.

---

## E6b: SciFact with Contriever-MS MARCO (job 182614), compared with E6 (unsupervised Contriever)

Same pipeline as E6, retriever `facebook/contriever-msmarco` (downloaded to `models/contriever-msmarco`),
the retriever behind the Self-RAG PopQA and TriviaQA passages. This is now the main SciFact setting;
E6 stays as a retriever ablation. Files: `results/scifact_msmarco_*`.

**Whole set, k = 10 (Hit@1).**

| | Unsupervised Contriever (E6) | Contriever-MS MARCO (E6b) |
|---|---|---|
| Gold in top-10 / top-100 | 0.803 / 0.930 | 0.827 / 0.950 |
| Retriever order | 0.517 | 0.557 |
| MiniLM | 0.577 | 0.583 |
| BGE | 0.603 | 0.607 |
| BGE minus retriever | +0.087 | +0.050 (at k = 100: +0.047, CI [+0.000, +0.093]) |
| Agreement cascade | 0.610, BGE on 42% | 0.607, BGE on 34% |
| Cascade ms (BGE ms) | 149 (229) | 133 (232) |

**Depth with MS MARCO** (`results/e2e_depth_scifact_msmarco_rerank_per_query_k100.txt`): gold in pool
0.827 / 0.873 / 0.917 / 0.950 at k = 10 / 20 / 50 / 100; BGE Hit@1 0.607 / 0.603 / 0.597 / 0.603;
cascade 0.607 / 0.603 / 0.610 / 0.617; BGE 232 ms at k = 10 to 2,319 ms at k = 100.

**Held-out at k = 10 (5 seeds, 60 test claims each, noisy).** always BGE 0.580 (232 ms);
agree_rule 0.590 (131 ms, BGE on 33%); lr_cascade/max 0.590 (89 ms); lr_score router 0.580 (39 ms).

**Meaning.**

1. A better retriever lifts the starting point (+4 points at rank 1) but the rerankers end at the
   same place (BGE 0.603 vs 0.607). So the gain from reranking shrinks as the retriever improves
   (+8.7 to +5.0 points at k = 10), and the reranker's value depends on how good the retriever already is.
2. With the better retriever MiniLM agrees with it more often, so the cascade calls BGE less
   (34% instead of 42%) and saves more time (43% instead of 35%) at the same quality.
3. The depth finding holds with both retrievers: rank 1 does not improve beyond k = 10.

---

## E7 (part 2): routers and cascades that see Contriever vectors (job 182618, env310)

**Setup.** `src/embed_router_inputs.py` encodes each question and its top-3 retrieved passages
with Contriever-MS MARCO (mean pooling). `src/mlp_vectors_e7b.py` adds 6 cosines (question vs
passage 1 to 3, passages vs each other) and a 32-dimensional PCA of [q, p1, p2, p3, q * p1]
(fitted on the training split only) to the scalar features, then trains logistic regression
and an MLP (64, 32). Pre-rerank router: keep / MiniLM / BGE. Cascade: MiniLM always, BGE on
demand. Same splits and "max" operating point as E4/E4b. scikit-learn 1.7 (env310).

**Result (mean Hit@1 over 5 seeds, ms per question in brackets).**

| Method | PopQA | TriviaQA | SciFact (MS MARCO, k = 10) |
|---|---|---|---|
| always MiniLM | 0.584 (18) | 0.604 (16) | 0.580 (53) |
| always BGE | 0.599 (90) | 0.611 (84) | 0.580 (232) |
| agree_rule (no training) | 0.604 (58) | 0.611 (68) | 0.590 (131) |
| router with vectors, LR | 0.587 (35) | 0.605 (42) | 0.577 (16) |
| router with vectors, MLP | 0.583 (28) | 0.605 (44) | 0.587 (54) |
| cascade with vectors, LR | 0.593 (50) | 0.608 (58) | 0.597 (130) |
| cascade with vectors, MLP | 0.591 (42) | 0.610 (46) | 0.577 (118) |

Distance to the mixing line between always MiniLM and always BGE at the same time:
PopQA agree_rule +1.1 points, vector cascades +0.2 to +0.3; TriviaQA vector-MLP cascade +0.3,
agree_rule +0.2.

**Meaning.**

1. Giving the decision models the actual question and passage vectors does not beat the
   agreement rule on PopQA or SciFact.
2. TriviaQA, the dataset with the most training questions (6,787), is the one place where the
   vector MLP cascade gives a slightly better trade-off: 0.610 at 46 ms, against 0.611 at 68 ms
   for the agreement rule and 84 ms for always BGE. The difference is within the seed spread.
3. So, based on these three datasets: learned decisions, including small neural networks on rich
   inputs, add little over a training-free agreement rule; they may help when thousands of
   labelled questions are available.

---

## RQ3: answer accuracy with a generator (jobs 182647 PopQA, 182648 TriviaQA; `src/generate_rq3.py`, `src/rq3_analysis.py`)

**Setup.** Generator `Qwen/Qwen2.5-7B-Instruct` (bfloat16, greedy, at most 32 new tokens) on one
H100 (`scavenge`), in batches of 16. For each question and strategy (keep order, always MiniLM,
always BGE, agreement cascade) the top 5 of the 10 candidates are given as "[i] title: text" with
a short instruction to answer in a few words. Accuracy = an answer alias appears in the output
(PopQA / Self-RAG convention); strict = whole word. Identical passage lists share one generation
(4,176 of 5,596 PopQA slots; 33,781 of 45,252 TriviaQA slots). Title + text rankings, loose label.
Summaries: `results/rq3_summary_popqa_qwen7b.txt`, `results/rq3_summary_trivia_qwen7b.txt`.

**Result.**

| Strategy | PopQA acc | vs always BGE [95% CI] | TriviaQA acc | vs always BGE [95% CI] | Reranker ms (PopQA / TriviaQA) |
|---|---|---|---|---|---|
| keep order | 0.550 | -0.002 [-0.016, +0.011] | 0.663 | -0.019 [-0.025, -0.014] | 0 / 0 |
| always MiniLM | 0.545 | -0.007 [-0.020, +0.006] | 0.675 | -0.007 [-0.012, -0.003] | 18 / 16 |
| always BGE | 0.552 | | 0.682 | | 89 / 84 |
| agreement cascade | 0.550 | -0.001 [-0.009, +0.007] | 0.680 | -0.002 [-0.005, +0.000] | 58 / 68 |
| any strategy correct (upper bound) | 0.602 | | 0.725 | | |

Strict accuracy is 0.4 to 0.5 points lower for every strategy; the comparison does not change.
The cascade called BGE on 44.8% (PopQA) and 61.9% (TriviaQA) of questions.

**Accuracy by what the generator read** (always BGE; the other strategies are similar):
relevant passage at rank 1: PopQA 0.849, TriviaQA 0.910; relevant only at ranks 2 to 5: 0.296 / 0.682;
none in the top 5: 0.035 / 0.116. With keep order, a relevant passage at ranks 2 to 5 still gives
0.535 on PopQA, against 0.27 to 0.30 after reranking.

**Meaning.**

1. RQ3 answer (pilot, two datasets, one generator): the agreement cascade keeps answer accuracy at
   the always-BGE level (difference -0.1 and -0.2 points, CIs include or touch 0) while using 35%
   (PopQA) and 19% (TriviaQA) less reranker time.
2. On PopQA, reranking does not change answer accuracy at all (BGE vs keep +0.2 points, CI includes
   0), although it raised Hit@1 by 5.6 points. The generator reads 5 passages, and the answer
   passage is usually already among them. On TriviaQA, BGE adds +1.9 points [+1.4, +2.5].
3. Where a reranker pushes the relevant passage below rank 1, the passage it puts first tends to be
   a convincing distractor (often the same-name entity from RQ1), and the generator follows it
   (PopQA 0.30 vs 0.54 for keep order in that situation). Example: "What is Henry Feilden's
   occupation?" keep order "Conservative Party politician" (correct); MiniLM and BGE
   "Arctic explorer" (the other Henry Feilden).
4. So rank-1 gains overstate the end-to-end gain from reranking when the generator reads several
   passages; Hit@5 and distractor quality matter more for RAG.

**Caveat on time.** Reranker times were measured on an RTX 2070 one question at a time; generator
times on an H100 in batches of 16 (about 55 to 60 ms per question as throughput). They are not
comparable, so I do not report a reranker share of total time. An end-to-end latency comparison
needs both measured on the same GPU per request.

## E9: WL1 / WL2 split (supervisor's suggestion, 20 Nov 2026)

**Goal.** Omar's whiteboard: split queries by the retriever's own result. WL1 = keep order MRR@10 < 1
(relevant passage not at rank 1), WL2 = keep order MRR@10 = 1. Report Recall@10, MRR@10 (and nDCG@10)
per strategy on each group. Rerankers can only help on WL1 and can only hurt on WL2.

**Setup.** No new GPU runs; computed from saved scores. `python src/wl_split.py <scores.jsonl>`.
Loose (answer-string) label, title + text. Recall@10 and nDCG@10 use the candidate pool as the known
relevant set (pool recall). With a pool of 10, reranking cannot change Recall@10, so the k = 20 runs
(rerank top 20, evaluate top 10) are the ones where Recall@10 moves.

**Result (PopQA, k = 10: 641 WL1, 758 WL2).**

| Group | Strategy | MRR@10 | Hit@1 | nDCG@10 |
|---|---|---|---|---|
| WL1 | keep | 0.136 | 0.000 | 0.214 |
| WL1 | MiniLM | 0.266 | 0.189 | 0.299 |
| WL1 | BGE | 0.275 | 0.201 | 0.304 |
| WL1 | cascade | 0.262 | 0.178 | 0.297 |
| WL2 | keep | 1.000 | 1.000 | 0.942 |
| WL2 | MiniLM | 0.952 | 0.912 | 0.926 |
| WL2 | BGE | 0.960 | 0.933 | 0.928 |
| WL2 | cascade | 0.974 | 0.958 | 0.937 |

Cascade BGE calls: 466 on WL1, 161 on WL2. 377 of the 641 WL1 queries have no relevant passage in the
top 10 (MRR 0), so no reranker can help them at k = 10. PopQA k = 20 and TriviaQA k = 20: same pattern
(full numbers from the script).

**What it means.** The cascade's advantage comes from WL2: it breaks fewer already-correct queries
(Hit@1 0.958 vs 0.933 for BGE). On WL1 it is slightly below always BGE because it skips BGE on 175
WL1 queries. A learned decider has two clear targets: skip reranking on WL2, and call BGE on WL1.

**Next.** Use WL1 / WL2 as the reporting split for the RL decision model; add Recall@10 with k >= 20.

## E10: RL decision model, version 1 (23 Nov 2026)

**Goal.** Replace the hand-made agreement rule with a small reinforcement-learning decider that
decides at two gates (run MiniLM? then run BGE?), as suggested by the supervisor. Method
description: `docs/decision_model.md`.

**Setup.** `src/rl_decider.py`, CPU only, replay of saved scores. k = 20 candidates reranked,
metrics at 10. Reward MRR@10 minus lambda times reranker time. 5 seeds, 60/20/20 split
stratified by WL1/WL2. Commands:
`python src/rl_decider.py --data results/rerank_per_query_title_k20_scores.jsonl --csv results/rerank_per_query_title_k20.csv --tag popqa_k20`
`python src/rl_decider.py --data results/trivia_rerank_per_query_title_k20_scores.jsonl --csv results/trivia_rerank_per_query_title_k20.csv --epochs 20 --tag trivia_k20`
`python src/rl_decider.py --data results/scifact_msmarco_rerank_per_query_k100_scores.jsonl --csv results/scifact_msmarco_rerank_per_query_k100.csv --k 20 --tag scifact_k20`
Full tables: `results/e10_rl_<tag>.txt`.

**Result (test, mean of 5 seeds, MRR@10 and reranker ms per question).**

| Dataset | Method | ALL MRR@10 | WL1 MRR@10 | WL2 MRR@10 | ms |
|---|---|---|---|---|---|
| PopQA | always BGE | 0.652 | 0.304 | 0.949 | 197 |
| PopQA | agreement cascade | 0.660 | 0.294 | 0.972 | 133 |
| PopQA | RL decider | 0.639 | 0.265 | 0.957 | 66 |
| TriviaQA | always BGE | 0.677 | 0.407 | 0.929 | 166 |
| TriviaQA | agreement cascade | 0.677 | 0.382 | 0.954 | 140 |
| TriviaQA | RL decider (max) | 0.674 | 0.386 | 0.945 | 63 |
| SciFact | always BGE | 0.678 | 0.354 | 0.940 | 464 |
| SciFact | agreement cascade | 0.663 | 0.306 | 0.950 | 278 |
| SciFact | RL decider (match) | 0.642 | 0.243 | 0.962 | 57 |

Decision step: 202 parameters (0.8 KB), about 30 to 70 microseconds per decision on a CPU.

**What it means.** Version 1 is much cheaper than the agreement cascade (about half or less of the
reranker time) but does not reach its quality on PopQA; on TriviaQA (more training data) it is
close (0.674 vs 0.677). On SciFact it protects good rankings best (WL2 0.962) but gives up WL1
gains. The learning signal is small: when MiniLM and the retriever disagree, BGE beats MiniLM by
only about +0.02 MRR@10 on average. Pilot result, first version.

**Next.** Improve the decider before comparing with other methods: more training signal (train on
TriviaQA, test on PopQA), a "protect the top passage" action, and checking whether a linear policy
is as good. Then add the comparison rows (other methods' decision steps).

## E10b: RL decider trained on TriviaQA, tested on PopQA (23 Nov 2026)

**Goal.** Test whether the RL decider fell short on PopQA because 840 training questions are too few.

**Setup.** Same as E10, but the decider learns on the TriviaQA training split (6,787 questions per
seed); lambda chosen on the PopQA validation split; tested on the same PopQA test splits.
`python src/rl_decider.py --data results/rerank_per_query_title_k20_scores.jsonl --csv results/rerank_per_query_title_k20.csv --train-data results/trivia_rerank_per_query_title_k20_scores.jsonl --train-csv results/trivia_rerank_per_query_title_k20.csv --epochs 20 --tag popqa_from_trivia_k20`

**Result (PopQA test, mean of 5 seeds).** RL decider: MRR@10 ALL 0.641, WL1 0.281, WL2 0.947,
60 ms, MiniLM 88%, BGE 12%. Always MiniLM: 0.640 / 0.282 / 0.944 at 40 ms. Agreement cascade:
0.660 / 0.294 / 0.972 at 133 ms.

**What it means.** More training data does not close the gap: the decider learns little beyond
"usually run MiniLM, rarely BGE", so it lands at always-MiniLM quality. Data size is not the main
problem; the signal it learns from is weak (see E10).

**Next.** Step 1b: a "protect the top passage" option aimed at WL2, then decide the final version.

## E10c and E10d: fallback option, and the ceiling of score-based deciders (23 Nov 2026)

**Goal.** E10c: add the supervisor's "protect the top passage" idea as a fallback: after MiniLM
(or BGE) has run, the decider may still return the retriever's (or MiniLM's) order, at no extra
cost. E10d: test how much any decider can learn from the score signals at all.

**Setup.** E10c: `python src/rl_decider.py ... --fallback` (PopQA k = 20, seeds 0 to 2).
E10d: `cd src && python ceiling_check.py ../results/rerank_per_query_title_k20_scores.jsonl ../results/rerank_per_query_title_k20.csv`
(TriviaQA: first 5,000 questions). Gradient boosting, 5-fold CV, sees all signals after both
rerankers ran, no cost.

**Result.** Always protecting the top passage is the same as keep order for MRR@10 (no new
headroom). E10c (PopQA test, 3 seeds): RL decider + fallback MRR@10 0.634 (WL1 0.253, WL2 0.957)
at 95 ms; agreement cascade 0.653 (0.283, 0.967) at 132 ms. E10d (MRR@10):

| Dataset | Full-information model | Agreement rule | Always BGE | Oracle |
|---|---|---|---|---|
| PopQA (1,399) | 0.646 | 0.654 | 0.650 | 0.703 |
| TriviaQA (5,000) | 0.673 | 0.679 | 0.677 | 0.747 |

**What it means.** Even a model that sees everything for free cannot beat the agreement rule. The
retriever, MiniLM and BGE scores do not contain the information needed to tell which ordering is
right for a question; the hand-made rule already extracts what is there. So no decider (RL or
supervised) built only on these score signals can beat it. A better decider needs new
information, e.g. about the text (same-name entities, the main RQ1 failure), or the RL decider's
value is the cost knob rather than higher quality. Decision to take with the supervisor.

## E11: RL decider with title signals (23 Nov 2026)

**Goal.** Give the active RL decider information the scores lack (E10d): title signals for the
same-name entity problem found in RQ1.

**Setup.** Titles of the top 20 passages exported on the HPC with `src/export_titles.py`
(`results/titles_popqa_k20.jsonl`, `results/titles_trivia_k20.jsonl`). Signals (no labels used):
gate 1: is the top passage's name in the question, share of top-10 names in the question, number
of distinct names, other pages with the same name as the top passage, qualified title "(...)",
share of top 10 from the top page; gates 2 and 3: is the reranker's new top passage from the same
page as the retriever's top, or only the same name, is its name in the question, is it qualified.
Decider with fallback (E10c), 5 seeds, k = 20.
`python src/rl_decider.py --data results/rerank_per_query_title_k20_scores.jsonl --csv results/rerank_per_query_title_k20.csv --titles results/titles_popqa_k20.jsonl --fallback --tag popqa_k20_titles_fb`
(TriviaQA: same with the trivia files and `--epochs 20 --tag trivia_k20_titles_fb`.)
Ceiling check with titles: `cd src && python ceiling_check.py <scores> <csv> 0 <titles>`.

**Result (test, mean of 5 seeds, MRR@10, reranker ms).**

| Dataset | Method | ALL | WL1 | WL2 | ms |
|---|---|---|---|---|---|
| PopQA | always BGE | 0.652 | 0.304 | 0.949 | 197 |
| PopQA | agreement cascade | 0.660 | 0.294 | 0.972 | 133 |
| PopQA | RL decider, scores only (E10) | 0.639 | 0.265 | 0.957 | 66 |
| PopQA | RL decider + titles + fallback (max) | 0.651 | 0.269 | 0.977 | 87 |
| TriviaQA | agreement cascade | 0.677 | 0.382 | 0.954 | 140 |
| TriviaQA | RL decider + titles + fallback (max) | 0.671 | 0.376 | 0.948 | 77 |

Ceiling check (full-information model, MRR@10): PopQA 0.646 without titles, 0.653 with titles
(agreement rule 0.654); TriviaQA (5,000) 0.673 and 0.674 (rule 0.679).

**What it means.** On PopQA, whose questions name one entity, the title signals help: the decider
reaches always-BGE quality with 44% of its reranker time, and it is the best method on WL2 (0.977:
it damages already-correct rankings least). It still trails the agreement rule overall because it
gains less on WL1. On TriviaQA the titles add almost nothing. Pilot result.

**Next.** Decide the final form of "Ours" with the supervisor's points in mind (WL2 safety, cost),
then online learning (the decider keeps learning while it runs) and the comparison rows.

## E12: the decider as an active, online learner (23 Nov 2026)

**Goal.** The supervisor asked for an active, quick-learning decider. Here it keeps learning while
it works: PopQA questions arrive one by one in random order; for each, the decider acts, sees the
outcome, and updates at once. Question: how fast does it adapt to a new dataset, and what do its
mistakes cost on the way?

**Setup.** `python src/online_decider.py --tag popqa_from_trivia` (defaults: stream PopQA k = 20
with titles; source TriviaQA k = 20 with titles; lambda 0.02; exploration 0.05, counted in the
results; experience replay, one Adam step per question on up to 32 stored questions; 5 seeds =
5 stream orders). Learners: frozen (trained on TriviaQA, never updated), online cold (starts
untrained), online warm (starts from the TriviaQA decider, keeps learning). Only outcomes of orders
computed on that question's path are used for learning. Full table:
`results/e12_online_popqa_from_trivia.txt`.

**Result (MRR@10 and reranker ms, mean of 5 stream orders).**

| Method | Whole stream | WL1 | WL2 | ms | Last 200 questions |
|---|---|---|---|---|---|
| always BGE | 0.650 | 0.296 | 0.950 | 197 | 0.638 (197 ms) |
| agreement rule | 0.654 | 0.283 | 0.968 | 131 | 0.650 (132 ms) |
| frozen (TriviaQA) | 0.641 | 0.267 | 0.958 | 43 | 0.631 (45 ms) |
| online, cold | 0.637 | 0.229 | 0.982 | 64 | 0.640 (83 ms) |
| online, warm (TriviaQA) | 0.644 | 0.248 | 0.980 | 80 | 0.647 (105 ms) |

**What it means.** The online learners improve as the stream goes on: the warm learner moves from
below always MiniLM (0.629 in the first 200 questions) to always-BGE quality and close to the
agreement rule (0.647 vs 0.650 in the last 200) at about 80% of the rule's reranker time. Both
online learners are the safest on WL2 (0.98, best of all methods), at the price of weaker WL1
gains. Starting from another dataset helps (warm beats cold). Pilot result; exploration costs
are included.

**Next.** Fix "Ours" (warm online decider with titles and fallback), write it up in
`docs/decision_model.md`, then the comparison rows for other methods.

## E13: other methods' decision steps on my data (started 23 Nov 2026)

**Goal.** Fill the supervisor's comparison tables (WL1 / WL2: Recall@10, Hit@10, MRR@10, latency,
decision-step size) with the decision steps of the compared papers, run on the same PopQA
questions and passages.

**What each row is (checked against the papers and their code).**
- Jacob et al. (ReNeuIR 2025): no decision step, always rerank: the "always BGE" row.
- Genc et al. (ICTIR 2026): bert-base-uncased, 3 classes, question text only, utility labels
  (mean of nDCG@10 and MRR@10 minus 0.05 x latency), classes down-sampled, AdamW 3e-5, 20 epochs
  (arXiv 2606.25249). Their router was trained for BM25 top 50 on BEIR, so I re-train the same
  recipe on my labels (`src/genc_router.py`), on PopQA and, as a variant, on TriviaQA.
- CRAG: released retrieval evaluator, T5-large (0.77B), fine-tuned by the authors on PopQA
  questions outside the 1,399 long-tail set, on the same Self-RAG Contriever passages; input
  "question [SEP] passage", PopQA thresholds (0.59, -0.99) (arXiv 2401.15884, github HuskyInSalt/CRAG).
  Adapted as a gate: "Correct" (a top-10 score >= 0.59) keeps the retriever order, else rerank with BGE.
  This is the fine-tuned reference the supervisor asked for.
- Self-RAG: released 7B model (selfrag/selfrag_llama2_7b); critic score P([Relevant]) for the
  retriever's top passage with the prompt of Self-RAG's run_short_form.py. Gate: >= 0.5 keeps the
  retriever order, else rerank with BGE.
- Ours: RL decider with titles and fallback (offline-trained per seed).

**Setup.** GPU part (HPC): `src/baseline_deciders.py` (CRAG, Self-RAG), `src/genc_router.py`,
job `slurm/baseline_deciders.sh` (MODE=crag | selfrag | genc). CPU part: `src/compare_deciders.py`.

**Status.** Code ready; CPU table runs with the rows available so far. Waiting for the HPC runs.

## E12b: online decider, other direction (PopQA to TriviaQA) (24 Nov 2026)

**Goal.** Check whether the online learning result of E12 holds in the other direction: start
from a decider trained on PopQA and keep learning on a TriviaQA stream (11,313 questions).

**Setup.**
`python src/online_decider.py --data results/trivia_rerank_per_query_title_k20_scores.jsonl --csv results/trivia_rerank_per_query_title_k20.csv --titles results/titles_trivia_k20.jsonl --src-data results/rerank_per_query_title_k20_scores.jsonl --src-csv results/rerank_per_query_title_k20.csv --src-titles results/titles_popqa_k20.jsonl --src-epochs 40 --seeds 0 1 2 --tag trivia_from_popqa`
Same settings as E12 (lambda 0.02, exploration 0.05); 3 stream orders. Full table:
`results/e12_online_trivia_from_popqa.txt`. (Script fix: the warm and frozen rows are now named
after the source dataset.)

**Result (TriviaQA stream, MRR@10, reranker ms).**

| Method | ALL | WL1 | WL2 | ms | ALL, 2nd half |
|---|---|---|---|---|---|
| always MiniLM | 0.671 | 0.391 | 0.934 | 33 | 0.671 |
| always BGE | 0.676 | 0.414 | 0.922 | 165 | 0.676 |
| agreement rule | 0.678 | 0.388 | 0.949 | 140 | 0.678 |
| frozen (PopQA) | 0.658 | 0.335 | 0.961 | 76 | 0.660 |
| online, cold | 0.664 | 0.358 | 0.951 | 87 | 0.671 |
| online, warm (PopQA) | 0.668 | 0.368 | 0.948 | 100 | 0.671 |

**What it means.** The online learners again improve over the stream (warm: 0.668 overall, 0.671
in the second half), but on TriviaQA they only reach always-MiniLM quality, at about three times
MiniLM's reranker time, and stay below the agreement rule. The safety pattern holds: the frozen
PopQA decider damages already-correct rankings least (WL2 0.961). On TriviaQA, MiniLM alone is
already close to BGE (0.671 vs 0.676), so there is little for a decider to win. The benefit of
Ours is dataset-dependent: clearer on PopQA (entity questions) than on TriviaQA. Pilot result.

## E13 results, part 1: CRAG and Genc et al. rows (27 Nov 2026)

**Runs.** HPC jobs 199084 (CRAG evaluator, Tesla V100 32 GB, 22 min) and 199085 (Genc et al.
router, 5 seeds, PopQA-trained and TriviaQA-trained, 24 min), both COMPLETED. Self-RAG (199086)
failed: the Llama tokenizer needs `protobuf`, which env310 lacked; installed with
`slurm/install_protobuf.sh` (a job, following the HPC rules) and resubmitted on `acltr` with an A30.
Table: `python src/compare_deciders.py --tag popqa` -> `results/e13_compare_popqa.txt`.

**Result (PopQA, k = 20, test splits, mean of 5 seeds; MRR@10; reranker ms; decision step).**

| Method | ALL | WL1 | WL2 | rerank ms | decision step |
|---|---|---|---|---|---|
| keep order | 0.600 | 0.131 | 1.000 | 0 | none |
| always MiniLM | 0.640 | 0.282 | 0.944 | 40 | none |
| always BGE (Jacob et al. setting) | 0.652 | 0.304 | 0.949 | 197 | none |
| agreement rule | 0.660 | 0.294 | 0.972 | 133 | 0 parameters |
| CRAG evaluator gate | 0.628 | 0.228 | 0.969 | 110 | 0.77 B, 923 ms (V100) |
| Genc et al. router (PopQA-trained) | 0.612 | 0.193 | 0.969 | 29 | 110 M, 8 ms |
| Genc et al. router (TriviaQA-trained) | 0.626 | 0.223 | 0.969 | 66 | 110 M, 8 ms |
| Ours (RL decider, offline) | 0.651 | 0.269 | 0.977 | 87 | 653 parameters, 0.2 ms (CPU) |

Recall@10, Hit@10 and nDCG@10 per row are in the result file.

**What it means.** Ours beats both compared decision steps on all three groups (ALL, WL1, WL2),
including CRAG's evaluator, which was fine-tuned on PopQA by its authors, while its decision step is
about 170,000 times smaller than Genc's router and over a million times smaller than CRAG's, and
much faster. On WL2 Ours keeps already-correct rankings best of all reranking methods (0.977). The
hand-made agreement rule stays best overall (0.660). The CRAG and Self-RAG gates are my adaptation
of their decision steps to a reranking decision (keep the retriever order if judged good, else BGE).
Pilot results.

## E13c: metrics at cutoff 20 (27 Nov 2026)

**Goal.** Check what we miss by measuring only at 10, using the same saved scores (no HPC).

**Setup.** `rl_decider.metrics` now also gives Recall@20, Hit@20, MRR@20 and nDCG@20;
`compare_deciders.py` prints an extra "@20" table. The @10 numbers are unchanged (checked with a
diff against the earlier result file). Command: `python src/compare_deciders.py --tag popqa`
-> `results/e13_compare_popqa.txt`.

**Result (PopQA, test splits, mean of 5 seeds, ALL).**

| Method | Hit@10 | Hit@20 | MRR@10 | MRR@20 | nDCG@20 |
|---|---|---|---|---|---|
| keep order | 0.722 | 0.772 | 0.600 | 0.604 | 0.605 |
| always MiniLM | 0.744 | 0.772 | 0.640 | 0.642 | 0.641 |
| always BGE | 0.754 | 0.772 | 0.652 | 0.654 | 0.646 |
| agreement rule | 0.754 | 0.772 | 0.660 | 0.662 | 0.652 |
| CRAG evaluator gate | 0.745 | 0.772 | 0.628 | 0.630 | 0.626 |
| Genc et al. router (TriviaQA-trained) | 0.739 | 0.772 | 0.626 | 0.628 | 0.626 |
| Ours (RL decider, offline) | 0.741 | 0.772 | 0.651 | 0.653 | 0.642 |

Whole data set (1,399 questions): 320 (22.9%) have no answer-bearing passage anywhere in the 20;
57 (4.1%) have one only at retriever ranks 11 to 20.

**What it means.** The pool holds 20 passages, so at cutoff 20 Recall and Hit are the same for
every method (0.772): reordering cannot add passages. This is the ceiling for any reranking
decision. MRR@20 is only about 0.002 above MRR@10 for every method, so the ranking order of
methods does not change. The bigger limit is the pool itself: almost a quarter of the questions
have no answer passage in the top 20, which no reranker can fix. Hit@10 of the best methods
(0.754) is 0.018 below the ceiling. Pilot results.

**Next step.** Depth experiments (planned 28 Nov): SciFact at k = 20, 50, 100 with ReTriage, and
ask Omar whether a deeper PopQA retrieval (own Contriever index over Wikipedia) is needed.

## E13 results, part 2: Self-RAG critic row (28 Nov 2026)

**Run.** HPC job 201609 (Self-RAG Llama-2 7B critic, `acltr`, NVIDIA A30 on cn18, 16 min,
COMPLETED). Scores in `results/selfrag_isrel_popqa.jsonl` (1,399 questions, P([Relevant]) for each
of the top 10 passages). Table: `python src/compare_deciders.py --tag popqa`.

**Result (PopQA, test splits, mean of 5 seeds; MRR@10).**

| Method | ALL | WL1 | WL2 | rerank ms | decision step |
|---|---|---|---|---|---|
| Self-RAG critic gate | 0.608 | 0.147 | 1.000 | 9 | 7 B, 46 ms per passage (A30) |
| Ours (RL decider, offline) | 0.651 | 0.269 | 0.977 | 87 | 653 parameters, 0.2 ms (CPU) |

Other rows as in part 1.

**What it means.** The Self-RAG critic judges the retriever's top passage relevant in 96.3% of
all questions (mean P([Relevant]) 0.930), so the gate almost never reranks and behaves close to
keep order: perfect on WL2 (nothing to break) but weak on WL1 (0.147 vs 0.269 for Ours). Ours is
better on ALL and WL1; Self-RAG is better on WL2, by not reranking. With this row added, Ours
beats every compared decision step on ALL and WL1, but not on WL2. Self-RAG's critic is a
generation-time relevance judge, not built for this decision, and my gate is an adaptation of it.
Pilot results.

## E14: decision steps by reranking depth k = 20, 50, 100 (SciFact, 28 Nov 2026)

**Goal.** Check whether reranking more candidates changes the picture: does quality at the top
improve, how fast does reranker time grow, and does ReTriage still save time at larger depth?

**Setup.** `src/depth_deciders.py` (new), CPU, replay of the saved SciFact scores (300 claims, 100
candidates each, qrels labels, no title signals). For each k the first k candidates are reranked.
Same 60/20/20 WL-stratified splits, seeds 0 to 4 (about 60 test claims per seed, so noisy).
ReTriage = FallbackDecider, lambda chosen on validation. Reranker time measured at k = 100 and
scaled linearly to k. Pool ceiling = share of claims with a relevant abstract anywhere in the k.
Commands:
`python src/depth_deciders.py --data results/scifact_msmarco_rerank_per_query_k100_scores.jsonl --csv results/scifact_msmarco_rerank_per_query_k100.csv --tag scifact_msmarco`
`python src/depth_deciders.py --data results/scifact_rerank_per_query_k100_scores.jsonl --csv results/scifact_rerank_per_query_k100.csv --tag scifact_unsup`
-> `results/e14_depth_<tag>.txt`

**Result (Contriever-MS MARCO, main SciFact setting; ALL; MRR@10 / Hit@10 / reranker ms).**

| Method | k = 20 | k = 50 | k = 100 |
|---|---|---|---|
| pool ceiling | 0.873 | 0.917 | 0.950 |
| keep order | 0.632 / 0.810 / 0 | 0.632 / 0.810 / 0 | 0.632 / 0.810 / 0 |
| always MiniLM | 0.651 / 0.827 / 107 | 0.640 / 0.803 / 267 | 0.632 / 0.777 / 533 |
| always BGE | 0.678 / 0.850 / 464 | 0.669 / 0.863 / 1159 | 0.678 / 0.853 / 2318 |
| agreement rule | 0.663 / 0.847 / 278 | 0.673 / 0.857 / 730 | 0.677 / 0.833 / 1475 |
| ReTriage (offline) | 0.665 / 0.827 / 172 | 0.652 / 0.800 / 250 | 0.657 / 0.813 / 993 |
| oracle | 0.745 / 0.863 / 62 | 0.747 / 0.890 / 179 | 0.758 / 0.897 / 349 |

WL2 MRR@10 (k = 20 / 50 / 100): always BGE 0.940 / 0.930 / 0.929, agreement 0.950 / 0.950 / 0.944,
ReTriage 0.955 / 0.969 / 0.954. Unsupervised Contriever (E6 setting) shows the same pattern:
always BGE MRR@10 0.694 / 0.704 / 0.696, pool ceiling 0.840 / 0.907 / 0.930.

**What it means.**
1. Depth adds answers to the pool (ceiling 0.873 to 0.950) but hardly any to the top 10: always
   BGE stays at MRR@10 about 0.67 to 0.68 and Hit@10 about 0.85 to 0.86, while its time grows
   five times (464 to 2,318 ms). Reranking deeper costs a lot and gives almost nothing here.
2. The cheap reranker gets worse with depth (MiniLM Hit@10 0.827 to 0.777, below keep order at
   k = 100): with more candidates, more wrong abstracts can be pushed above the right one. This
   agrees with what Jacob et al. (ReNeuIR 2025) report for scaling reranker depth.
3. ReTriage at k = 20 is level with the agreement rule (0.665 vs 0.663) at 62% of its time
   (172 vs 278 ms), and best at protecting good rankings (WL2) at every depth. At k = 50 and 100
   it falls below the rule on ALL and WL1: with 180 training claims it learns to rerank less.
4. The oracle stays far above every method (about 0.75), so the per-claim headroom is there;
   the signals are what limits the deciders.
Pilot results: small test sets (about 60 claims per seed), no confidence intervals yet.

**Next step.** Ask Omar whether a deeper PopQA pool (own Contriever index over Wikipedia) is
needed; the SciFact result suggests depth mainly adds cost. Confidence intervals for E13 and E14.

## E15: rule-anchored ReTriage, learn only when to deviate from the agreement rule (28 Nov 2026)

**Goal.** Beat the agreement rule (PopQA MRR@10 0.660), which every learned decider so far
stayed below. Idea: follow the rule by default and learn, at each point where it acts, whether
an alternative is better; deviate only if the predicted gain is above a margin tau.

**Setup.** `src/anchored_decider.py` (new), CPU, replay of saved scores, title signals. Four gates
(879 parameters): skip reranking before MiniLM; when MiniLM agrees, fall back to the retriever
order or escalate to BGE (bandit feedback, epsilon 0.2); when it disagrees, skip BGE; after BGE,
fall back. lambda in {0, 0.02, 0.05, 0.1} and tau in {0, 0.01, 0.02, 0.05, 0.1, 0.2, infinity}
chosen on validation (tau = infinity is the rule itself). Same splits as E13, seeds 0 to 4.
Commands:
`python src/anchored_decider.py --tag popqa` (gates trained on PopQA's training split)
`python src/anchored_decider.py --train-data results/trivia_rerank_per_query_title_k20_scores.jsonl --train-csv results/trivia_rerank_per_query_title_k20.csv --train-titles results/titles_trivia_k20.jsonl --tag popqa_from_trivia`
-> `results/e15_anchored_<tag>.txt`

**Result (PopQA test, mean of 5 seeds; ALL MRR@10, reranker ms, share of questions where it
deviates from the rule).**

| Method | MRR@10 | ms | deviates |
|---|---|---|---|
| agreement rule | 0.660 | 133 | 0% |
| anchored, gates trained on PopQA | 0.654 | 113 | 0 to 85% (per seed) |
| anchored, gates trained on TriviaQA | 0.658 | 129 | 0 to 17% |
| anchored, tau = 0 (no margin), TriviaQA-trained | 0.629 | 76 | many |
| oracle | 0.701 | 19 | |

Per-seed difference to the rule (TriviaQA-trained): +0.000, +0.000, -0.005, +0.000, -0.006.

**What it means.** Anchoring to the rule works as a safety net: the decider loses at most 0.006
and on three of five seeds simply is the rule. But it never beats the rule on test. Deviations that
help on validation do not carry over to test, even with 11,313 TriviaQA questions to learn from.
Together with the ceiling check (E10d: a full-information model on the same signals cannot beat
the rule), this is strong evidence that with these signals (retriever, reranker and title
features), the agreement rule is close to the best per-question choice available, although the
oracle (0.701) shows the per-question headroom exists. Beating the rule on a fixed dataset needs
new information, not a better learner. Pilot results.

**Next step.** Test where a learner should matter: a stream whose question type changes
(distribution shift), where a fixed rule cannot adapt.

## E16: distribution shift, the question type changes during the stream (28 Nov 2026)

**Goal.** Test where an active learner should beat a fixed rule: a stream whose questions change
from one dataset to another, so that a decider tuned on one kind of question meets another.

**Setup.** `src/shift_stream.py` (new), CPU, replay of saved scores, k = 20 everywhere. Same
online learner as E12 (lambda 0.02, epsilon 0.05 counted, experience replay, one update per
question). Frozen and warm deciders are trained on 4,000 TriviaQA questions that are not in the
stream. Two streams, 5 seeds (random order and split per seed):
- mixed, no title signals: TriviaQA (1,500) -> PopQA (1,399) -> SciFact (300) -> TriviaQA (1,500)
- titles: TriviaQA (1,500) -> PopQA (1,399) -> TriviaQA (1,500)
"Best fixed, hindsight" = per segment, the best of keep / MiniLM / BGE / agreement rule on that
segment, chosen after seeing it. Utility = MRR@10 minus lambda times ms / mean BGE ms.
Commands: `python src/shift_stream.py --stream mixed --tag mixed`,
`python src/shift_stream.py --stream titles --tag titles` -> `results/e16_shift_<tag>.txt`

**Result, mixed stream (MRR@10 / reranker ms per segment, mean of 5 seeds).**

| Method | TriviaQA | PopQA | SciFact | TriviaQA again |
|---|---|---|---|---|
| always BGE | 0.672 / 165 | 0.650 / 197 | 0.688 / 464 | 0.677 / 165 |
| agreement rule | 0.673 / 139 | 0.654 / 131 | 0.679 / 276 | 0.678 / 141 |
| frozen ReTriage | 0.664 / 53 | 0.639 / 42 | 0.679 / 119 | 0.668 / 55 |
| online ReTriage, cold | 0.653 / 76 | 0.642 / 109 | 0.672 / 204 | 0.667 / 98 |
| online ReTriage, warm | 0.663 / 93 | 0.643 / 110 | 0.674 / 219 | 0.667 / 99 |

The titles stream gives the same picture (rule 0.673 / 0.654 / 0.678; online warm 0.657 /
0.645 / 0.671; frozen 0.665 / 0.638 / 0.666 at about 60 ms).

**What it means.**
1. The hypothesis is not supported: online learning does not beat the agreement rule after a
   shift, and here it is not better than the frozen decider either. It spends more reranker time
   (warm: 93 to 219 ms) without gaining quality. Pilot result with one lambda (0.02).
2. The agreement rule is robust to the shift: it is the best fixed choice on every segment except
   SciFact (where always BGE is). A likely reason: the rule only compares two rankings (does
   MiniLM keep the retriever's top passage?), which does not depend on how large the scores are.
   The learned deciders use raw score values, and score scales differ between datasets.
3. The frozen ReTriage is the cheapest reasonable decider everywhere: on SciFact it equals the
   rule's quality (0.679) at 43% of its time (119 vs 276 ms), and overall it uses about 40% of the
   rule's time for about 0.01 less MRR@10.
4. Under the cost-aware utility with lambda 0.02, always MiniLM is best on most segments: at this
   price of BGE time, the small extra quality from BGE is not worth it.

**Next step.** Make ReTriage's state scale-free (ranks, agreement and overlap signals, scores
normalised per question), the property that seems to make the rule robust, and repeat E13 and E16.
Also run E16 at several lambdas to draw the cost-quality curve.

## E17: scale-free state for ReTriage (28 Nov 2026)

**Goal.** Test the explanation from E16: the agreement rule transfers because it only compares
rankings, while ReTriage reads raw score values whose scale differs between datasets. If that is
the reason, a state without raw score values should make ReTriage transfer and adapt better.

**Setup.** `rl_decider.SCALE_FREE` (flag `--scale-free` in `compare_deciders.py`,
`shift_stream.py`, `depth_deciders.py`, `anchored_decider.py`). State = score gaps divided by
that question's score spread, z-scores within the question, ranks, agreement and top-3 overlap
between rankings, rank correlations, plus the title signals (already scale-free). Everything else
as in E13, E14 and E16. Commands: the E13, E14 and E16 commands with `--scale-free` and tags
`popqa_sf`, `scifact_msmarco_sf`, `mixed_sf`, `titles_sf`.

**Result (MRR@10 / reranker ms; raw-score state from E13, E14, E16 in brackets).**

| Setting | Agreement rule | ReTriage, scale-free | (ReTriage, raw scores) |
|---|---|---|---|
| PopQA test, offline (E13 setting) | 0.660 / 133 | 0.643 / 70 | (0.651 / 87) |
| SciFact k = 20, offline (E14) | 0.663 / 278 | 0.676 / 177 | (0.665 / 172) |
| SciFact k = 100, offline (E14) | 0.677 / 1475 | 0.660 / 1094 | (0.657 / 993) |
| Mixed shift stream, frozen, whole (E16) | 0.669 / 146 | 0.661 / 69 | (0.659 / 55) |
| Mixed shift stream, frozen, SciFact segment | 0.679 / 276 | 0.669 / 167 | (0.679 / 119) |
| Mixed shift stream, online warm, whole | 0.669 / 146 | 0.658 / 116 | (0.659 / 108) |
| Titles shift stream, frozen, whole | 0.669 / 137 | 0.659 / 67 | (0.657 / 60) |

**What it means.** The explanation is not supported: removing raw score values does not make
ReTriage transfer better. Results move by about 0.01 in both directions and the agreement rule
stays ahead on every stream. The one gain is SciFact k = 20 (0.676, above the rule at 64% of its
time, below always BGE 0.678), on about 60 test claims per seed, so it may be noise. So score scale
is not what holds the learned deciders back. Together with E10d (ceiling check) and E15
(rule-anchored), the evidence is consistent: the signals available before and during reranking
predict too little about which path is best for a question to improve on the agreement rule,
even though the oracle shows large per-question headroom (PopQA 0.701). Pilot results.

**Next step.** Stop adding decider variants for now. Write up the three-part finding (ReTriage
gives the cheapest good trade-off; the rule is a strong, robust baseline; why learners do not
beat it), add confidence intervals, and discuss with the supervisor which direction to take
(for example new signals such as a cheap answer-presence check, or a cost-budget framing).

## CI1: paired bootstrap confidence intervals for E13, E14 and E16 (28 Nov 2026)

**Goal.** Check which differences in the tables are larger than the luck of which questions are
in the test set.

**Setup.** `src/bootstrap_ci.py` (new). The experiment scripts now write per-question results
with `--per-query` (`compare_deciders.py`, `depth_deciders.py`, `shift_stream.py`). Paired
bootstrap over unique questions (the seeds' test splits overlap, so seeds are not independent):
each draw resamples question ids with replacement, each seed's difference is weighted by how often
its test questions were drawn, the statistic is the mean over seeds. 10,000 draws (E16: 2,000),
95% percentile interval, two-sided p. Commands:
`python src/compare_deciders.py --tag popqa --per-query results/pq_e13_popqa.jsonl`
`python src/bootstrap_ci.py results/pq_e13_popqa.jsonl --preset e13 --tag e13_popqa`
`python src/depth_deciders.py ... --per-query results/pq_e14_scifact_msmarco.jsonl` then
`python src/bootstrap_ci.py results/pq_e14_scifact_msmarco.jsonl --preset e14 --filter k=20 --metrics MRR@10 ms --tag e14_scifact_k20` (also k = 50, 100)
`python src/shift_stream.py --stream mixed --tag mixed --per-query results/pq_e16_mixed.jsonl` then
`python src/bootstrap_ci.py results/pq_e16_mixed.jsonl --preset e16 --group-key segment --groups ALL TriviaQA PopQA SciFact --metrics MRR@10 ms --B 2000 --tag e16_mixed` (also titles)
-> `results/ci_*.txt`. The E16 per-question files are large and not in git (see `.gitignore`).

**Result (E13, PopQA, MRR@10 difference, 95% interval; * = interval excludes 0; 925 unique test
questions).**

| ReTriage (offline) minus | ALL | WL1 | WL2 |
|---|---|---|---|
| agreement rule | -0.009 [-0.021, +0.002] | -0.026 [-0.047, -0.007]* | +0.005 [-0.007, +0.017] |
| always BGE | -0.001 [-0.015, +0.012] | -0.035 [-0.058, -0.015]* | +0.028 [+0.013, +0.043]* |
| always MiniLM | +0.011 [-0.000, +0.024] | -0.014 [-0.032, +0.005] | +0.033 [+0.018, +0.048]* |
| CRAG evaluator gate | +0.023 [+0.010, +0.036]* | +0.040 [+0.017, +0.065]* | +0.008 [-0.005, +0.021] |
| Self-RAG critic gate | +0.044 [+0.029, +0.059]* | +0.122 [+0.093, +0.152]* | -0.023 [-0.033, -0.014]* |
| Genc et al. (TriviaQA-trained) | +0.025 [+0.013, +0.038]* | +0.046 [+0.024, +0.068]* | +0.008 [-0.004, +0.019] |

Agreement rule minus always BGE: +0.008 [+0.001, +0.016]* on ALL. ReTriage's reranker time is
lower than the rule's by 46 ms [39, 54]* and than always BGE's by 110 ms [104, 116]*.

E14 (SciFact, 196 unique test claims): no MRR@10 difference between ReTriage, the rule and always
BGE is significant at any depth (for example k = 20: ReTriage minus rule +0.003 [-0.020, +0.027]).

E16 (streams): frozen and online ReTriage are below the rule on the whole stream by about 0.010
(for example mixed, online warm: -0.010 [-0.014, -0.007]*), and on the TriviaQA and PopQA
segments; on SciFact (300) nothing is significant. Online warm minus frozen: no difference on the
whole stream, but on the PopQA segment of the titles stream online warm is better by +0.007
[+0.003, +0.011]*: there, learning on the stream does help a little.

**What it means.**
1. ReTriage vs the agreement rule on PopQA is NOT a significant difference overall (-0.009, interval
   includes 0); ReTriage vs always BGE is not either. So "same quality as always BGE and the rule,
   at 44% and 65% of their reranker time" is supported on PopQA. On the streams with 10,000+
   questions the rule's small lead (about 0.01) is significant.
2. ReTriage is significantly better than the CRAG, Self-RAG and Genc decision steps on ALL and WL1.
   Self-RAG is significantly better on WL2 (it almost never reranks).
3. The agreement rule beats always BGE significantly on PopQA (+0.008): reranking everything
   with the strong model is not the best fixed choice.
4. On SciFact the test sets are too small to separate the methods.
5. The online learner helps a little on PopQA after the shift (titles stream), the first
   significant sign that adapting on the stream pays off.

**Also done.** "Ours" renamed to "ReTriage" in the scripts, result files, figures (f11, f12;
x-axis labels shortened to Keep / MiniLM / BGE / Rule / ReTriage so they do not overlap) and
`docs/decision_model.md`. Copies in `thesis/figures/` updated (upload them to Overleaf again).

## F13: cost-quality figure (28 Nov 2026)

`src/make_tradeoff_figure.py` (new) draws `figures/f13_tradeoff.pdf` from existing result files
(E10/E11 lambda curves, `results/e10_rl_<data>_k20_titles_fb.txt`; E13 for the other papers'
decision steps). No new runs. Reading: on PopQA the ReTriage curve lies above always MiniLM and
above the CRAG, Self-RAG and Genc decision steps at the same reranker time (for example
lambda = 0.1: 0.642 at 31 ms vs MiniLM 0.640 at 40 ms); the agreement rule lies above the curve
(0.660 at 133 ms). On TriviaQA the curve stays below always MiniLM (best point 0.671 at 82 ms vs MiniLM 0.673 at 33 ms).
Each point uses a fixed lambda on the test splits (not chosen on validation), so it shows the
trade-off, not a tuned result.

## E13 on TriviaQA: all decision steps compared (29 Nov 2026)

**Runs.** HPC jobs 202091 (Self-RAG critic, A30 on cn7, 1 h 14 min), 202092 (CRAG evaluator,
V100 on cn5, 2 h 54 min), 202093 (Genc et al. router trained on TriviaQA and on PopQA, V100 on cn6,
32 min), all COMPLETED, node-local `/scratch` used. Table on a CPU:
`python src/compare_deciders.py --name TriviaQA --transfer-from PopQA --data results/trivia_rerank_per_query_title_k20_scores.jsonl --csv results/trivia_rerank_per_query_title_k20.csv --titles results/titles_trivia_k20.jsonl --crag results/crag_scores_trivia.jsonl --selfrag results/selfrag_isrel_trivia.jsonl --genc results/genc_router_trivia.jsonl --genc-transfer results/genc_router_trivia_from_popqa.jsonl --per-query results/pq_e13_trivia.jsonl --tag trivia`
-> `results/e13_compare_trivia.txt`; intervals: `python src/bootstrap_ci.py results/pq_e13_trivia.jsonl --preset e13 ... --tag e13_trivia` -> `results/ci_e13_trivia.txt`.
CRAG keeps its PopQA threshold (0.59); the CRAG paper gives none for TriviaQA.

**Result (TriviaQA, 11,313 questions, test splits, mean of 5 seeds; MRR@10).**

| Method | ALL | WL1 | WL2 | rerank ms | decision step |
|---|---|---|---|---|---|
| keep order | 0.606 | 0.187 | 1.000 | 0 | |
| always MiniLM | 0.673 | 0.388 | 0.940 | 33 | |
| always BGE | 0.677 | 0.407 | 0.929 | 166 | |
| agreement rule | 0.677 | 0.382 | 0.954 | 140 | 0 parameters |
| CRAG evaluator gate | 0.649 | 0.320 | 0.958 | 91 | 0.77 B, 920 ms (V100) |
| Self-RAG critic gate | 0.613 | 0.203 | 0.998 | 9 | 7 B, 37 ms per passage (A30) |
| Genc et al. router (TriviaQA-trained) | 0.648 | 0.312 | 0.963 | 41 | 110 M, 6 ms |
| Genc et al. router (PopQA-trained) | 0.632 | 0.267 | 0.974 | 19 | 110 M, 6 ms |
| ReTriage (offline) | 0.673 | 0.375 | 0.953 | 83 | 653 parameters, 0.3 ms |

Intervals (ReTriage minus, ALL MRR@10): rule -0.004 [-0.008, -0.000]*; always BGE -0.003
[-0.008, +0.001]; always MiniLM +0.000 [-0.003, +0.004]; CRAG +0.024*, Self-RAG +0.060*,
Genc (TriviaQA-trained) +0.025*, Genc (PopQA-trained) +0.041* (all intervals exclude 0).

**What it means.** The PopQA picture holds on a second, 8 times larger dataset: ReTriage is
significantly better than the CRAG, Self-RAG and Genc decision steps, about equal to always BGE,
and a little below the rule (-0.004, just significant with 7,621 unique test questions). On
TriviaQA, always MiniLM is as good as ReTriage at 40% of its time: the cheap reranker is already
strong here, so a decision step has little to add. Pilot results.

## E18 (RQ3): answer accuracy of every decision step, Qwen2.5-7B at k = 20 (29 Nov 2026)

**Goal.** RQ3: does the choice of decision step change the final answers, and does ReTriage keep
the answer accuracy of the best fixed strategy?

**Setup.** HPC job 202094 (`slurm/rq3_generate_k20.sh`, A30 on cn7, 1 h 55 min, COMPLETED):
Qwen2.5-7B-Instruct answers every question from the top-5 passages of the retriever, MiniLM and BGE
orders, 20 candidates reranked. `src/rq3_deciders.py` (new, CPU) looks up the answer of the order
each decision step chose per question (`path` in the per-question files) and computes accuracy
(an accepted answer string in the answer) with paired bootstrap intervals.
`python src/rq3_deciders.py --pq results/pq_e13_popqa.jsonl --rq3 results/rq3_popqa_qwen7b_k20.jsonl --tag popqa`
`python src/rq3_deciders.py --pq results/pq_e13_trivia.jsonl --rq3 results/rq3_trivia_qwen7b_k20.jsonl --B 3000 --tag trivia`
-> `results/e18_rq3_<tag>.txt`

**Result (answer accuracy, test splits, mean of 5 seeds).**

| Method | PopQA ALL | PopQA WL1 | PopQA WL2 | TriviaQA ALL | TriviaQA WL1 | TriviaQA WL2 |
|---|---|---|---|---|---|---|
| keep order | 0.560 | 0.199 | 0.868 | 0.664 | 0.409 | 0.904 |
| always MiniLM | 0.550 | 0.230 | 0.823 | 0.689 | 0.458 | 0.905 |
| always BGE | 0.558 | 0.236 | 0.832 | 0.690 | 0.464 | 0.902 |
| agreement rule | 0.559 | 0.231 | 0.839 | 0.692 | 0.464 | 0.905 |
| CRAG evaluator gate | 0.561 | 0.222 | 0.849 | 0.679 | 0.441 | 0.903 |
| Self-RAG critic gate | 0.560 | 0.197 | 0.869 | 0.667 | 0.414 | 0.903 |
| Genc et al. (cross-trained) | 0.556 | 0.219 | 0.844 | 0.671 | 0.425 | 0.901 |
| ReTriage (offline) | 0.556 | 0.220 | 0.843 | 0.689 | 0.458 | 0.905 |

PopQA: no difference between any two methods on ALL is significant (for example always BGE minus
keep order -0.002 [-0.024, +0.020]; ReTriage minus rule -0.003 [-0.017, +0.011]).
TriviaQA: reranking helps (always BGE minus keep order +0.026 [+0.018, +0.034]*); ReTriage equals
always MiniLM, always BGE and the rule (all intervals include 0) and is significantly better than
CRAG (+0.010*), Self-RAG (+0.022*) and both Genc routers (+0.010*, +0.018*).

**What it means.**
1. On PopQA, better ranking does not give better answers: reranking helps the hard questions
   (WL1, about +3 points) and hurts the easy ones (WL2, about -4 points), and the two cancel out.
   The same was seen at k = 10 (RQ3, 17 Nov). The generator reads 5 passages, so moving the answer
   passage from rank 4 to rank 1 changes little, while pushing it out of the top 5 hurts.
2. On TriviaQA, reranking helps answers by 2.5 points, and ReTriage keeps all of that gain at half
   of always BGE's reranker time (83 vs 166 ms). Always MiniLM does the same at 33 ms.
3. RQ3 answer: ReTriage keeps the answer accuracy of the best fixed strategy on both datasets
   (no significant loss), and beats the CRAG, Self-RAG and Genc decision steps on TriviaQA. But
   the cheapest fixed strategy (always MiniLM) is just as good in answers, so the time saving that
   matters for answers is "rerank cheaply", not "choose per question". Pilot results; one
   generator, one answer-match label.

## E19: stricter gold-page label on PopQA (29 Nov 2026)

**Goal.** Check whether the results depend on the loose answer-string label. New label: a passage
is relevant if it comes from the question's own Wikipedia page (`s_wiki_title` of raw PopQA).

**Setup.** HPC job 203019 (`slurm/gold_page.sh`, CPU, `src/export_gold_page.py`): joins raw
PopQA (14,267 rows) with the long-tail file by id; all 1,399 matched. Writes gold page, `s_pop`,
relation and a gold-page flag per retrieved passage (`results/popqa_gold_page_k20.jsonl`).
Analysis on a CPU: `python src/gold_page_eval.py --tag popqa` -> `results/e19_gold_page_popqa.txt`.
Deciders trained exactly as in E13 (answer-string label), evaluated with both labels on the same
test splits; paired bootstrap (5,000 draws) on the gold-page label.

**Result.**
- Label agreement: 899 questions (64.3%) have a gold-page passage among the 20, 1,079 (77.1%) an
  answer-string passage; 862 have both, 217 only an answer string, 37 only the gold page. 63.4%
  of gold-page passages contain an answer string. The retriever's first passage is from the gold
  page for 0.490 of questions (answer string: 0.542).
- Popularity: `s_pop` median 67 (quartiles 49, 67, 82; range 2 to 99). The 18 questions with
  `s_pop` below 10 never have the gold page among the 20.

| Method (ALL, test, mean of 5 seeds) | answer label MRR@10 | gold-page MRR@10 | gold-page Hit@1 |
|---|---|---|---|
| keep order | 0.600 | 0.527 | 0.489 |
| always MiniLM | 0.640 | 0.548 | 0.502 |
| always BGE | 0.652 | 0.567 | 0.528 |
| agreement rule | 0.660 | 0.571 | 0.539 |
| ReTriage (offline) | 0.651 | 0.571 | 0.540 |

Gold-page label, ReTriage minus rule: -0.001 [-0.011, +0.009]; ReTriage minus always BGE
+0.003 [-0.009, +0.015]; always BGE minus always MiniLM +0.020 [+0.005, +0.034]*; always BGE minus
keep order +0.040 [+0.024, +0.057]*. On gold-page WL2, ReTriage and the rule beat always BGE by
+0.026* and +0.025*.

**What it means.** With the stricter label, ReTriage and the agreement rule are equal (0.571 vs
0.571, Hit@1 0.540 vs 0.539), both above always BGE without a significant difference, at 65% of the
rule's and 44% of always BGE's reranker time. Part of the rule's small lead under the
answer-string label comes from the loose label. The ranking of fixed strategies is the same under
both labels (keep < MiniLM < BGE), and the gap between BGE and MiniLM is larger with the gold-page
label (+0.020 vs +0.012). ReTriage was trained on the answer-string label, so it was not tuned to
this label. Pilot results.

## E20: time and memory of every model on one GPU (29 Nov 2026)

**Goal.** The tables so far mix times from different machines (rerankers on an RTX 2070, CRAG on a
V100, Self-RAG on an A30, ReTriage on a laptop CPU). Measure all models on one GPU, the same 200
PopQA questions, the same way, and record GPU memory (the supervisor's "decision-step memory").

**Setup.** HPC job 203021 (`slurm/latency_bench.sh`, `src/latency_bench.py`, NVIDIA A30 on cn7,
12 min, COMPLETED). One question per batch, 5 warm-up questions, cuda synchronised, peak memory
= `torch.cuda.max_memory_allocated` while scoring (includes the weights). ReTriage timed on the
node's CPU. Result: `results/e20_latency_a30.txt`.

**Result.**

| Model (what it reads per question) | median ms | peak GPU MB | parameters |
|---|---|---|---|
| MiniLM reranker (20 passages) | 22.2 | 240 | 22.7 M |
| BGE base reranker (20 passages) | 123.6 | 1,359 | 278 M |
| bge-reranker-v2-m3 (20 passages) | 408.2 | 2,551 | 568 M |
| CRAG evaluator, T5-large (10 passages) | 1,112.0 | 5,557 | 739 M |
| Genc et al. router, bert-base (question only) | 6.0 | 432 | 109 M |
| Self-RAG critic, 7B bf16 (10 passages) | 454.6 | 16,171 | 6.7 B |
| Self-RAG critic, 7B bf16 (1 passage, the gate) | 35.6 | 13,084 | 6.7 B |
| ReTriage decision step (CPU, numpy) | 0.31 | 0 | 653 |

**What it means.** On the same GPU, ReTriage's decision costs 0.3 ms and no GPU memory; the other
decision steps cost 6 ms and 0.4 GB (Genc), 36 ms and 13 GB (Self-RAG gate) and 1.1 s and 5.6 GB
(CRAG, more than reranking all 20 passages with BGE base). The relative reranker costs are
MiniLM : BGE base : m3 = 1 : 5.6 : 18. These are the times to use in the thesis tables.

## E21: stronger expensive reranker, bge-reranker-v2-m3 (29 Nov 2026)

**Goal.** Check whether the findings hold when the expensive reranker is bge-reranker-v2-m3
(568 M parameters, the model used by Genc et al. and Jacob et al.) instead of BGE base.

**Setup.** Download as a job (203013, `slurm/download_model.sh`), reranking jobs 203014 (PopQA
k = 20, V100 cn3, 20 min) and 203016 (SciFact MS MARCO k = 100, V100 cn4, 18 min); TriviaQA
(203015) still running. MiniLM rescored in the same jobs. New option `--expensive` in
`compare_deciders.py` and `depth_deciders.py` replaces BGE base by another reranker (rows called
"always BGE" then mean always m3). Commands:
`python src/compare_deciders.py --expensive bge-reranker-v2-m3 --data results/m3_popqa_k20_scores.jsonl --csv results/m3_popqa_k20.csv --crag "" --selfrag "" --genc "" --genc-transfer "" --per-query results/pq_e21_m3_popqa.jsonl --tag m3_popqa`
`python src/bootstrap_ci.py results/pq_e21_m3_popqa.jsonl --preset e13 --metrics MRR@10 --tag e21_m3_popqa`
`python src/depth_deciders.py --expensive bge-reranker-v2-m3 --data results/m3_scifact_msmarco_k100_scores.jsonl --csv results/m3_scifact_msmarco_k100.csv --tag m3_scifact_msmarco`
Reranker ms in these tables come from the V100 jobs; use E20 for comparable times.

**Result, PopQA (test, mean of 5 seeds, MRR@10; share of questions whose final order is m3).**

| Method | ALL | WL1 | WL2 | rerank ms (V100) | final order m3 |
|---|---|---|---|---|---|
| keep order | 0.600 | 0.131 | 1.000 | 0 | 0% |
| always MiniLM | 0.640 | 0.282 | 0.944 | 124 | 0% |
| always m3 | 0.672 | 0.327 | 0.967 | 458 | 100% |
| agreement rule (MiniLM, then m3 if they disagree) | 0.672 | 0.313 | 0.978 | 347 | 48% |
| ReTriage (offline) | 0.653 | 0.267 | 0.981 | 214 | 19% |

ReTriage minus rule -0.019 [-0.031, -0.009]*; ReTriage minus always m3 -0.020 [-0.032, -0.008]*;
rule minus always m3 -0.000 [-0.007, +0.006]. On WL2 the rule and ReTriage beat always m3
(+0.011*, +0.014*).

**Result, SciFact (ALL MRR@10 at k = 20 / 50 / 100).** always m3 0.714 / 0.702 / 0.712 (BGE base
was 0.678 / 0.669 / 0.678); agreement rule 0.701 / 0.694 / 0.702; ReTriage 0.674 / 0.658 / 0.676;
oracle 0.755 / 0.755 / 0.766. Pool ceiling unchanged (0.873 / 0.917 / 0.950).

**What it means.**
1. m3 is clearly stronger than BGE base (PopQA +0.020, SciFact about +0.035), but deeper pools
   still do not help it (SciFact flat from k = 20 to 100).
2. The agreement rule matches always m3 on PopQA (0.672 vs 0.672) while calling m3 on 48% of the
   questions: with a stronger expensive reranker the rule's value is larger.
3. ReTriage now falls significantly behind (-0.019): it calls m3 on only 19% of questions. With m3
   costing 18 times MiniLM, the cost term in its reward makes m3 look expensive, and the quality
   gain from m3 is not predictable enough from its signals to pay for it. Pilot results.

## E21 continued: bge-reranker-v2-m3 on TriviaQA (30 Nov 2026)

**Run.** HPC job 203015 (V100 on cn3, 1 h 26 min, COMPLETED): `results/m3_trivia_k20.csv`,
`results/m3_trivia_k20_scores.jsonl`. Table: `python src/compare_deciders.py --expensive bge-reranker-v2-m3 --name TriviaQA --data results/m3_trivia_k20_scores.jsonl --csv results/m3_trivia_k20.csv --titles results/titles_trivia_k20.jsonl --crag "" --selfrag "" --genc "" --genc-transfer "" --per-query <file> --tag m3_trivia`
-> `results/e13_compare_m3_trivia.txt`; intervals `results/ci_e21_m3_trivia.txt` (2,000 draws).

**Result (TriviaQA, ALL MRR@10; reranker ms from the V100 job; share of questions ending in m3's order).**

| Method | MRR@10 | rerank ms (V100) | m3 order |
|---|---|---|---|
| keep order | 0.606 | 0 | 0% |
| always MiniLM | 0.673 | 98 | 0% |
| always m3 | 0.737 | 337 | 100% |
| agreement rule | 0.722 | 315 | 64% |
| ReTriage (offline) | 0.731 | 416 | 66% |

ReTriage minus rule +0.009 [+0.006, +0.012]*; ReTriage minus always m3 -0.006 [-0.008, -0.005]*;
rule minus always m3 -0.016 [-0.019, -0.012]*.

**What it means.** On TriviaQA m3 gives a large gain over MiniLM (+0.064), and here the first time a
learned decider beats the agreement rule significantly (+0.009). But always m3 is better than both
and, in this run, also not more expensive: ReTriage often runs MiniLM and then m3, which costs more
than m3 alone. When the expensive reranker is much better on most questions, "always use it" is
the right policy and no decision step helps. Pilot results.

## E22 (RQ3): fewer passages for the generator, and a smaller generator (30 Nov 2026)

**Goal.** E18 found that with 5 passages the decision step barely changes the answers. Check
whether that depends on how many passages the generator reads (1, 3, 5) and on its size (Qwen2.5
7B vs 3B).

**Setup.** HPC jobs 203017 (Qwen 7B, 1 passage, A30 cn7, 33 min), 203018 (Qwen 7B, 3 passages,
1 h 16 min), 203023 (Qwen2.5-3B-Instruct, 5 passages, 1 h 7 min; model downloaded by job 203022),
all COMPLETED, `slurm/rq3_generate_k20.sh` with `N=1`, `N=3`, `GEN=... MTAG=qwen3b`. Accuracy of
every decision step: `python src/rq3_deciders.py --pq results/pq_e13_<data>.jsonl --rq3 results/rq3_<data>_<variant>.jsonl --tag <data>_<variant>`
-> `results/e18_rq3_<data>_<variant>.txt` (bootstrap 10,000 draws PopQA, 2,000 TriviaQA).

**Result (answer accuracy, test splits, mean of 5 seeds; 5-passage Qwen 7B from E18 for comparison).**

| Setting | keep | always MiniLM | always BGE | rule | ReTriage | CRAG | Self-RAG |
|---|---|---|---|---|---|---|---|
| PopQA, Qwen 7B, 1 passage | 0.514 | 0.531 | 0.560 | 0.568 | 0.566 | 0.543 | 0.517 |
| PopQA, Qwen 7B, 3 passages | 0.556 | 0.553 | 0.570 | 0.570 | 0.569 | 0.569 | 0.560 |
| PopQA, Qwen 7B, 5 passages | 0.560 | 0.550 | 0.558 | 0.559 | 0.556 | 0.561 | 0.560 |
| PopQA, Qwen 3B, 5 passages | 0.516 | 0.529 | 0.519 | 0.526 | 0.524 | 0.533 | 0.517 |
| TriviaQA, Qwen 7B, 1 passage | 0.574 | 0.624 | 0.633 | 0.635 | 0.631 | 0.613 | 0.580 |
| TriviaQA, Qwen 7B, 3 passages | 0.640 | 0.676 | 0.677 | 0.681 | 0.677 | 0.664 | 0.643 |
| TriviaQA, Qwen 7B, 5 passages | 0.664 | 0.689 | 0.690 | 0.692 | 0.689 | 0.679 | 0.667 |
| TriviaQA, Qwen 3B, 5 passages | 0.616 | 0.642 | 0.644 | 0.645 | 0.645 | 0.634 | 0.616 |

ReTriage minus always MiniLM: PopQA 1 passage +0.034 [+0.019, +0.051]*, 3 passages +0.016
[+0.001, +0.031]*; TriviaQA 1 passage +0.008 [+0.002, +0.013]*. ReTriage minus always BGE and
minus the rule: no significant difference in any setting. ReTriage minus keep order: PopQA
1 passage +0.051*, TriviaQA +0.029 to +0.057* in all settings.

**What it means.**
1. The fewer passages the generator reads, the more the order matters: on PopQA reranking adds
   about 5 points with 1 passage, 1 to 2 points with 3, and nothing with 5.
2. With 1 or 3 passages ReTriage gives significantly better answers than always MiniLM and the same
   answers as always BGE and the rule, at 44% of always BGE's and 65% of the rule's reranker time.
   So per-question choice pays off in answers exactly when the generator's context is small.
3. The smaller generator (Qwen 3B) gains less from good ranking on PopQA (no significant
   differences); on TriviaQA the picture is the same as for 7B.
4. The CRAG, Self-RAG and Genc decision steps are below ReTriage in every 1-passage setting.
   Pilot results; one answer-match label.

## E13 online row: ReTriage that keeps learning on the test questions (30 Nov 2026)

**Goal.** Put the active (online) ReTriage into the main comparison table, next to the offline one.

**Setup.** `compare_deciders.py` now adds "ReTriage (online)": it starts from the offline decider of
that seed (lambda chosen on validation) and keeps learning on the test questions as they arrive
(random order per seed), with 5% exploration counted in the result; each question is answered
before the decider learns from it (`online_decider.stream`, which can now return the chosen path).
Same commands as E13 for PopQA and TriviaQA; intervals in `results/ci_e13_popqa.txt`,
`results/ci_e13_trivia.txt`.

**Result (ALL MRR@10, reranker ms).**

| | PopQA | TriviaQA |
|---|---|---|
| agreement rule | 0.660 / 133 | 0.677 / 140 |
| ReTriage (offline) | 0.651 / 87 | 0.673 / 83 |
| ReTriage (online) | 0.640 / 82 | 0.665 / 87 |
| online minus offline | -0.011 [-0.020, -0.003]* | -0.009 [-0.012, -0.005]* |

**What it means.** On test questions from the same data set it was trained on, continued online
learning makes ReTriage slightly worse: exploration (5% random choices) and noisy single-question
updates cost more than they teach. Online learning would only pay off when the questions differ
from the training data (E16), and even there the gain was small. Pilot results.

## E16b: distribution-shift stream at several cost weights (30 Nov 2026)

**Setup.** As E16 (mixed stream TriviaQA -> PopQA -> SciFact -> TriviaQA, no titles, 5 seeds) with
lambda 0, 0.05, 0.1, 0.2 (E16 used 0.02). `python src/shift_stream.py --stream mixed --lam <lambda> --tag mixed_lam<lambda>`
-> `results/e16_shift_mixed_lam<lambda>.txt`.

**Result (whole stream, MRR@10 / reranker ms).**

| lambda | frozen ReTriage | online warm | online cold |
|---|---|---|---|
| 0 | 0.661 / 70 | 0.660 / 140 | 0.655 / 126 |
| 0.02 (E16) | 0.659 / 55 | 0.659 / 108 | 0.656 / 101 |
| 0.05 | 0.655 / 42 | 0.655 / 77 | 0.652 / 77 |
| 0.1 | 0.651 / 29 | 0.653 / 47 | 0.650 / 47 |
| 0.2 | 0.644 / 20 | 0.639 / 24 | 0.638 / 26 |

Fixed: agreement rule 0.669 / 146, always BGE 0.668, always MiniLM 0.662.

**What it means.** At every cost weight the online learner is about as good as the frozen one while
spending more reranker time; the agreement rule stays best on quality and always MiniLM is as good as
ReTriage at lambda 0. Online adaptation does not pay off on this stream at any lambda.

## E23: PopQA results per relation type (30 Nov 2026)

**Setup.** `python src/relation_breakdown.py --tag popqa` -> `results/e23_relations_popqa.txt`.
Joins E13's per-question results with the relation (`prop`) from the gold-page export.
Question-seed pairs of the 5 test splits; relations under 40 questions grouped as "other".

**Result (MRR@10).**

| Relation | n | keep | MiniLM | BGE | rule | ReTriage | BGE minus keep |
|---|---|---|---|---|---|---|---|
| country | 258 | 0.939 | 0.918 | 0.931 | 0.932 | 0.935 | -0.009 |
| sport | 214 | 0.783 | 0.844 | 0.841 | 0.863 | 0.840 | +0.058 |
| author | 202 | 0.386 | 0.473 | 0.468 | 0.476 | 0.472 | +0.082 |
| place of birth | 156 | 0.603 | 0.623 | 0.660 | 0.662 | 0.655 | +0.057 |
| genre | 124 | 0.366 | 0.425 | 0.439 | 0.441 | 0.418 | +0.072 |
| occupation | 119 | 0.703 | 0.722 | 0.773 | 0.783 | 0.762 | +0.070 |
| director | 108 | 0.366 | 0.480 | 0.464 | 0.486 | 0.506 | +0.098 |
| composer | 42 | 0.298 | 0.407 | 0.470 | 0.464 | 0.377 | +0.172 |
| screenwriter | 39 | 0.265 | 0.270 | 0.234 | 0.293 | 0.307 | -0.032 |
| religion | 37 | 0.433 | 0.487 | 0.487 | 0.474 | 0.409 | +0.053 |

**What it means.** The relation type matters a lot: for "country" questions the retriever is
already almost always right (0.939) and reranking slightly hurts; for author, director and
composer questions the retriever is weak and BGE adds 8 to 17 points. ReTriage keeps 53% of country
questions in the retriever order (good) but sends only 12% of composer questions to BGE, where BGE
gains most. The relation (or question template) is a cheap signal that ReTriage does not use yet,
and a candidate for the "new signal" discussed with the supervisor. Small groups are noisy (no
intervals per relation).

## E24: Adaptive Re-Ranking replication on BEIR, fixed strategies, rule and ReTriage (6 Dec 2026)

**Goal.** Rebuild the setup of Adaptive Re-Ranking (Genc et al., ICTIR 2026) and add the agreement
rule and ReTriage, as asked in the supervisor meeting of 4 Dec.
**Setup.** BM25 (bm25s, k1 1.2, b 0.75, Snowball stemmer, title + text) top 50 on BEIR SciFact,
NFCorpus, FiQA; rerankers MiniLM, bge-reranker-v2-m3 (heavy, as in the paper) and BGE base, title +
text, V100, float32, one query at a time. Official train split for learning, official test split for
evaluation. Graded nDCG@10 (linear gains, ideal over all judged documents), MRR@10. Their labels:
util = 0.95 (nDCG@10 + MRR@10)/2 + 0.05 (1 - t / max t of the query). ReTriage: three gates, heavy
reranker = m3, trained on 80% of train, lambda chosen on the other 20% (best validation MRR@10),
5 seeds. Oracle: best option per query by their utility.
**Commands.** `sbatch slurm/bm25_beir.sh` (jobs 207301, 208286), `sbatch slurm/rerank_beir.sh`
(job 207302), then `python src/ar_replication.py --ds scifact nfcorpus fiqa`
(results/e24_ar_replication_beir.txt).
**Result (test, nDCG@10; paper in brackets).**

| | SciFact | NFCorpus | FiQA |
|---|---|---|---|
| BM25 only | 0.682 (.658) | 0.318 (.314) | 0.251 (.238) |
| Always-MiniLM | 0.686 (.676) | 0.349 (.330) | 0.341 (.327) |
| Always-m3 | 0.745 (.720) | 0.341 (.324) | 0.383 (.371) |
| Agreement rule | 0.720, 688 ms | 0.343, 923 ms | 0.370, 1,154 ms |
| ReTriage | 0.714, 625 ms | 0.342, 396 ms | 0.368, 1,319 ms |
| Oracle (utility) | 0.785 (.756) | 0.379 (.370) | 0.414 (.403) |
| Adaptive Re-Ranking router | to run (.697) | to run (.337) | to run (.306) |

**What it means.** The replication works: the fixed strategies are within 0.004 to 0.025 nDCG@10
of the paper, in the same order on every dataset, including NFCorpus where MiniLM beats m3. Label
shares on train (BM25 57 to 75%, m3 9 to 17%) resemble their pooled 59.6 / 28.8 / 11.6%. On this
data no decision step beats the best fixed strategy in quality (Always-m3 on SciFact and FiQA,
Always-MiniLM on NFCorpus); the rule and ReTriage land in between, with ReTriage cheaper than the
rule on SciFact and NFCorpus and dearer on FiQA. The oracle leaves 0.03 to 0.04 nDCG@10 of room.
Times: our V100 float32 times are about 5 times theirs (L40S, FP16), and m3 costs about 13 times
MiniLM here against about 5 times in their table, which makes the heavy reranker relatively more
expensive in our labels and in ReTriage's cost. ReTriage's lambda was chosen for quality (mostly
lambda 0), so it is not yet at the same operating point as their utility labels.
**Next step.** Train their router on the same splits (GPU job), compare all decision steps at equal
cost (cost-quality curve), then MS MARCO (jobs 208287, 208288).

### E24b: their router, MS MARCO, and the comparison at equal cost (7 Dec 2026)

Jobs 208306 (router, 22 min), 208307 (MS MARCO BM25: 8,841,823 passages, 10,000 sampled train and
6,980 dev queries, 2 h 9 min) and 208308 (MS MARCO reranking, 3 h 17 min), all COMPLETED.
`python src/ar_replication.py --ds scifact nfcorpus fiqa msmarco --router "results/ar_router_{ds}.jsonl"`
(results/e24_ar_replication_beir.txt) and `python src/ar_curve.py ...` (results/e24_ar_retriage_curve.txt).

Their router, our run of their recipe (paper in brackets), nDCG@10: SciFact 0.694 (.697),
NFCorpus 0.345 (.337), FiQA 0.291 (.306). The replication of the router works. MS MARCO: fixed
strategies 0.225 / 0.393 / 0.395 (paper .220 / .388 / .390); router not yet run.

At equal or lower reranker time (ReTriage at the lambda closest to the router's time):

| | Router | ReTriage | difference |
|---|---|---|---|
| SciFact | 0.694 at 161 ms | 0.699 at 113 ms (lambda 0.2) | +0.005, cheaper |
| NFCorpus | 0.345 at 240 ms | 0.338 at 179 ms (lambda 0.05) | -0.007 |
| FiQA | 0.291 at 279 ms | 0.343 at 213 ms (lambda 0.1) | +0.052, cheaper |

On NFCorpus and MS MARCO, Always-MiniLM (0.349 at 111 ms; 0.393 at 35 ms) is as good as or better
than every decision step at the lowest cost: there the light reranker is as good as the heavy one,
so a decision has little to gain. No confidence intervals yet; one router per dataset (the paper
may pool all training queries).
Paired bootstrap (`python src/ar_ci.py`, 10,000 draws over test queries; results/e24_ar_ci.txt),
ReTriage at the lambda matching the router's time, minus the router: SciFact +0.004 [-0.011, +0.021]
(not significant), NFCorpus -0.007 [-0.013, -0.002] (router better), FiQA +0.052 [+0.040, +0.065]
(ReTriage better).
**Next.** Router on MS MARCO (GPU job 210319), cost-quality figure.

## E25: transfer to unseen datasets, why the Agreement rule works, and which signals ReTriage needs (8 Dec 2026)

**Goal.** (1) Test the decision steps on four BEIR datasets that no decision step was trained on
(ArguAna, Quora, DBPedia, FEVER), with one ReTriage and one Adaptive Re-Ranking router trained on
the pooled train splits of the four in-domain datasets (SciFact, NFCorpus, FiQA, MS MARCO).
(2) Explain when the Agreement rule works. (3) Ablate ReTriage's signals.

**Setup.** Jobs 210550 (BM25 ArguAna + Quora, 2 min), 210551 (BM25 DBPedia + FEVER, 34 min,
24 GB peak), 210552 (reranking of the four, V100, 5 h 17 min), 210553 (pooled router, 1 h 43 min),
all COMPLETED. Same setup as E24 (BM25 top 50, MiniLM, m3, graded nDCG@10, their utility label).
Pooled train set: 18,899 queries; label shares BM25 59.8%, MiniLM 28.1%, m3 12.1% (paper's pooled
set: 59.6 / 28.8 / 11.6%). Two fixes on the way: the job scripts split the dataset list on ':' with
IFS, which also cut the download URL (fixed, commit e7b30e5); and ArguAna queries are documents of
the corpus, so BM25 put the query itself at rank 1 for 92% of queries. BEIR's evaluation drops such
self-matches (ignore_identical_ids); `bm25_beir.py --drop-self` now does the same for ArguAna and
Quora (commit 5570369). It dropped 1,298 of 1,406 ArguAna queries' self-matches and 0 for Quora.
ArguAna was reranked again (job 211871, COMPLETED) and is included in E25b below.

**Commands.**
`python src/ar_replication.py --train-ds scifact nfcorpus fiqa msmarco --ds <all> --pooled results/ar_router_pooled.jsonl [--scale-free]`
-> results/e25_ar_pooled.txt, results/e25_ar_pooled_scalefree.txt;
`python src/ar_agreement_table.py --ds ...` -> results/e25_agreement_table.txt;
`python src/ar_ablation.py --ds scifact nfcorpus fiqa msmarco` (in-domain) and
`python src/ar_ablation.py --train-ds scifact nfcorpus fiqa msmarco --ds ...` (pooled)
-> results/e25_ablation_indomain.txt, results/e25_ablation_pooled.txt.

**Result 1: pooled training, nDCG@10 (mean reranker ms).** No confidence intervals yet.

| | Always-MiniLM | Always-m3 | Agreement rule | Adaptive Re-Ranking, pooled | ReTriage, pooled |
|---|---|---|---|---|---|
| SciFact | 0.686 (120) | 0.745 (1534) | 0.720 (688) | 0.696 (176) | 0.724 (879) |
| NFCorpus | 0.349 (111) | 0.341 (1510) | 0.343 (923) | 0.330 (110) | 0.338 (825) |
| FiQA | 0.341 (117) | 0.383 (1450) | 0.370 (1154) | 0.341 (876) | 0.365 (1150) |
| MS MARCO | 0.393 (35) | 0.395 (480) | 0.395 (430) | 0.289 (48) | 0.393 (293) |
| Quora (unseen) | 0.832 (18) | 0.883 (130) | 0.879 (61) | 0.832 (52) | 0.869 (91) |
| DBPedia (unseen) | 0.428 (31) | 0.431 (409) | 0.432 (350) | 0.347 (62) | 0.426 (272) |
| FEVER (unseen) | 0.746 (71) | 0.783 (1089) | 0.772 (701) | 0.641 (326) | 0.769 (708) |

Scale-free ReTriage (E17 state) is cheaper and slightly weaker: for example Quora 0.863 at 49 ms,
FEVER 0.763 at 497 ms, SciFact 0.707 at 506 ms.

**Result 2: when does the Agreement rule work?** Gain of m3 over MiniLM (nDCG@10) when MiniLM's top
passage equals BM25's ("agree") and when it does not ("disagree"); the rule calls m3 only in the
second group.

| | agree: share, m3 gain | disagree: share, m3 gain |
|---|---|---|
| SciFact | 63%, +0.039 | 37%, +0.092 |
| NFCorpus | 46%, -0.005 | 54%, -0.011 |
| FiQA | 29%, +0.046 | 71%, +0.041 |
| MS MARCO | 18%, -0.001 | 82%, +0.002 |
| Quora | 67%, +0.007 | 33%, +0.140 |
| DBPedia | 22%, -0.005 | 78%, +0.005 |
| FEVER | 42%, +0.026 | 58%, +0.044 |

**Result 3: signal ablation.** ReTriage with all signals, score signals only, or agreement signals
only (same training and lambda choice). All three are within about 0.01 to 0.02 nDCG@10 of each
other on every dataset, in-domain and pooled; for example FiQA in-domain 0.368 / 0.371 / 0.374,
Quora pooled 0.869 / 0.873 / 0.864. They differ more in how often they call m3 than in quality.

**What it means.**
1. Transfer: the query-only router, trained on the pooled train sets, falls below Always-MiniLM on
   MS MARCO, DBPedia and FEVER and reaches Always-MiniLM's level on Quora; the decision steps
   that read the retrieved list (rule and ReTriage) stay within about 0.01 to 0.02 of Always-m3
   on the unseen datasets. ReTriage does not beat the Agreement rule on unseen data; on Quora the
   rule is both better and cheaper. Preliminary until the paired bootstrap is run.
2. The Agreement rule works where m3's gain is concentrated in the queries where BM25 and MiniLM
   disagree (Quora, SciFact, partly FEVER). It wastes m3 calls where m3 helps nowhere (NFCorpus,
   MS MARCO, DBPedia: Always-MiniLM is best there) and misses gains where m3 also helps when they
   agree (FiQA).
3. The signals are redundant: agreement signals alone are about as good as all signals.
   (Corrected 8 Dec: an earlier version said ReTriage beats the rule in-domain on FiQA. It does not:
   in-domain FiQA ReTriage 0.368 vs rule 0.370 (E24). ReTriage beats the Adaptive Re-Ranking router
   on FiQA (+0.052, E24b). It calls m3 more often than the rule there, 83% vs 71%, without gaining.)

**Next step.** ArguAna after job 211871; paired bootstrap for the pooled table; cost-quality
figure; why the query-only router fails on unseen data (predicted vs best label shares).

### E25b: ArguAna and confidence intervals for the transfer comparison (8 Dec 2026)

**Setup.** ArguAna without self-matches (jobs 211870, 211871). Paired bootstrap over test queries,
10,000 draws, nDCG@10, learned decision steps averaged over 5 seeds:
`python src/ar_ci_pooled.py --train-ds scifact nfcorpus fiqa msmarco --ds <all 8> --pooled results/ar_router_pooled.jsonl`
-> results/e25_ci_pooled.txt; main table again with ArguAna -> results/e25_ar_pooled.txt.

**ArguAna, nDCG@10 (mean reranker ms).** No reranking 0.474, Always-MiniLM 0.428 (138),
Always-m3 0.687 (1568), Agreement rule 0.621 (1105), Adaptive Re-Ranking pooled 0.609 (1068),
ReTriage pooled 0.580 (992). MiniLM is worse than BM25 here; m3 is far better than both.

**Differences in nDCG@10 with 95% intervals (* = interval excludes 0).**

| | Rule minus AR | ReTriage minus AR | ReTriage minus rule | AR minus Always-MiniLM |
|---|---|---|---|---|
| SciFact | +0.024 * | +0.027 * | +0.004 | +0.010 |
| NFCorpus | +0.013 * | +0.008 * | -0.005 | -0.019 * |
| FiQA | +0.029 * | +0.024 * | -0.005 | +0.000 |
| MS MARCO | +0.107 * | +0.104 * | -0.003 * | -0.105 * |
| ArguAna (unseen) | +0.012 * | -0.029 * | -0.041 * | +0.181 * |
| Quora (unseen) | +0.046 * | +0.037 * | -0.009 * | -0.000 |
| DBPedia (unseen) | +0.086 * | +0.080 * | -0.006 * | -0.082 * |
| FEVER (unseen) | +0.131 * | +0.127 * | -0.003 * | -0.105 * |

(AR = Adaptive Re-Ranking router trained on the pooled train splits.)

**What it means.**
1. With pooled training, the Agreement rule is better than the Adaptive Re-Ranking router on all
   eight datasets (all intervals exclude 0), and ReTriage on seven of eight.
2. The router falls significantly below Always-MiniLM on NFCorpus, MS MARCO, DBPedia and FEVER,
   is level with it on SciFact, FiQA and Quora, and is far above it only on ArguAna, where MiniLM
   is worse than BM25 and the router sends 67% of queries to m3.
3. ReTriage is never significantly better than the rule with pooled training; the rule is
   significantly better on five datasets, by 0.003 to 0.009 except on ArguAna (0.041). On ArguAna
   ReTriage, trained on datasets where MiniLM helps, keeps MiniLM's order too often (MiniLM is
   called for 88% of queries, m3 for 56%). This is the clearest limit of the learned decider.
4. Message for the thesis: deciding from the retrieved list transfers better than deciding from
   the query alone, and the training-free rule is the most robust of the decision steps.

**Next step.** Generator timing (E26, job 212041); cost-quality figure; why the query-only router
fails (predicted vs best label shares).

### E25c: figures f23, f24 and the router on MS MARCO in-domain (8 Dec 2026)

`python src/ar_replication.py --ds scifact nfcorpus fiqa msmarco --router "results/ar_router_{ds}.jsonl"`
(results/e24_ar_replication_beir.txt, now with MS MARCO) and `python3 src/make_ar_figures.py`
(figures/f23_ar_tradeoff, figures/f24_ar_transfer, data in figures/data/).
Adaptive Re-Ranking router trained on MS MARCO alone: nDCG@10 0.304 on dev, against 0.363 in the
paper. On SciFact, NFCorpus and FiQA our run matches the paper (within 0.015). Likely cause:
training data. We sample 10,000 MS MARCO train queries; the paper pools 306,544 training queries,
most from MS MARCO. This is a threat to validity for the transfer comparison (our pooled router
saw 18,899 queries) and must be stated next to it. A router trained on far more MS MARCO queries
might transfer better; this was not tested.

## E26: generator time per question, next to the reranker times (8 Dec 2026)

**Goal.** The decision steps save reranking time only. Measure how long the generator takes, so
the share of reranking in a whole RAG query is known (the Amdahl question).
**Setup.** Job 212041 (`slurm/gen_latency.sh`, `src/gen_latency.py`), NVIDIA A30, the same 200
PopQA questions as E20, the RQ3 prompt (top 5 passages, "title: text"), greedy, at most 32 new
tokens, batch 1, bfloat16, 5 warm-up questions, cuda synchronised. Result:
`results/e26_gen_latency_a30.txt`. Retrieval time is not measured (Contriever results are
precomputed in the PopQA file).
**Result.** Qwen2.5-7B-Instruct: median 199.9 ms, mean 218.5 ms, 14.8 GB peak. Qwen2.5-3B-Instruct:
median 168.2 ms, mean 196.4 ms, 6.1 GB. Prompts 701 tokens, answers 4.6 new tokens on average.
With E20 (same GPU and questions, 20 passages): MiniLM 22 ms, BGE base 124 ms, m3 408 ms.
**What it means.** For short-answer RAG, the expensive reranker is the largest step: m3 takes about
twice as long as Qwen2.5-7B writing the answer. Reranker plus generator, median: Always-m3 about
608 ms, Always-BGE about 324 ms, Always-MiniLM about 222 ms per question. Saving expensive reranker
calls therefore saves a large share of the end-to-end time here. With long answers (hundreds of
tokens) generation would dominate instead; this was not measured.
**Next step.** Writing.

### Correction to E25 (8 Dec 2026): the four "unseen" datasets are the paper's own zero-shot sets

Genc et al. (arXiv 2606.25249, Table 3b) already report zero-shot results on FEVER, ArguAna, DBPedia
and Quora, with the router trained on pooled BEIR training splits (306,544 queries, Section 3.3;
the caption marks Quora as an exception, and the text is not consistent on this). E25 is therefore a
replication of their zero-shot setting, not an extension. Their numbers (nDCG@10, BM25 / MiniLM /
m3 / router): FEVER .476 / .724 / .759 / .656; ArguAna .368 / .322 / .421 / .363; DBPedia
.279 / .403 / .407 / .357; Quora .774 / .830 / .879 / .856. Their router is below MiniLM on FEVER and
DBPedia, as in our E25b. New in this thesis: the list-based decision steps (Agreement rule, ReTriage)
on the same zero-shot sets with paired bootstrap intervals, the 2 x 2 agreement table and the signal
ablation. Their ArguAna BM25 (.368) is close to ours before removing self-matches (.352) and far from
ours after (.474), so they may not have removed self-matches; ArguAna numbers are not directly
comparable with theirs. Their limitations section says the router "may not be fully general".

## E27: why the query-only router fails, and does the cost ratio matter? (8 Dec 2026)

**Goal.** Two analyses planned on 7 Dec. (1) Explain the errors of the Adaptive Re-Ranking router
trained on the pooled train sets. (2) Check whether conclusions depend on the cost ratio between
the rerankers: m3 costs 7 to 15 times MiniLM on our V100, about 5 times in the paper.
**Setup.** CPU only, cached results. `python src/ar_router_errors.py --pooled results/ar_router_pooled.jsonl --ds <all 8>`
-> results/e27_router_errors.txt; `python src/ar_cost_ratio.py` -> results/e27_cost_ratio.txt.
Best option per query = the paper's utility label (ties to the cheaper option).

**Result 1: router errors.** Router accuracy against the best option: SciFact 67%, NFCorpus 58%,
MS MARCO 50%, ArguAna 38%, Quora 38%, FEVER 36%, FiQA 33%, DBPedia 32%. Share of queries sent to
m3 when m3 is the best option vs when it is not: SciFact 18 vs 10%, NFCorpus 10 vs 6%, FiQA 61 vs
58%, MS MARCO 9 vs 8%, ArguAna 67 vs 67%, Quora 32 vs 35%, DBPedia 16 vs 13%, FEVER 28 vs 27%. The
router's rate of choosing m3 changes a lot between datasets (6 to 67% of queries) but hardly
between queries of one dataset that need m3 and queries that do not. nDCG@10 lost against the best
option comes mostly from choosing too cheap (BM25 when reranking was best): MS MARCO 0.144, FEVER
0.153, DBPedia 0.103, against at most 0.062 from choosing too expensive.

**Result 2: cost ratio.** (a) Utility labels on the pooled train set: measured times 59.8 / 28.1 /
12.1% (BM25 / MiniLM / m3); with m3 scaled to 5 x MiniLM 60.1 / 27.4 / 12.5%; to 20 x 59.7 / 28.2 /
12.1%. With lambda = 0.05 the labels hardly depend on the ratio, so the router comparison does not
either. (b) Reranker cost in m3-call units at the measured ratio and at r = 5 (nDCG@10 does not
change): the Agreement rule rises from 0.45 to 0.57 (SciFact), 0.89 to 1.02 (MS MARCO), 0.86 to
0.98 (DBPedia); ReTriage from 0.57 to 0.67, 0.61 to 0.74, 0.67 to 0.79. Always-MiniLM rises from
about 0.08 to 0.20. ReTriage was trained with the measured times and is not re-trained at r = 5.

**What it means.**
1. The query-only router learns how often a dataset needs each reranker, not which queries need it.
   That explains its zero-shot results: its m3 rate follows the phrasing of a dataset's queries, and
   where it guesses too low (MS MARCO, DBPedia, FEVER) it falls below Always-MiniLM.
2. The quality conclusions do not depend on the cost ratio, and the router's labels barely do.
3. The cost advantage of the cascades (rule, ReTriage) shrinks when the heavy reranker is
   relatively cheaper, because they always run MiniLM first: at r = 5 the rule costs as much as
   Always-m3 on MS MARCO and DBPedia. ReTriage is cheaper than the rule there because it can stop
   after MiniLM. The cascade design pays off most when the heavy reranker is much more expensive
   than the light one, as with our 13 x.
**Next step.** Results chapter.

## E28: what ReTriage learned, paths per question (8 Dec 2026)

**Goal.** Show the policy itself (review feedback): which rerankers ReTriage runs and which order it
keeps. **Setup.** CPU, from the per-question files of E13 (`results/pq_e13_<data>.jsonl`): a question
whose reranker time is 0 ran no reranker; equal to Always-MiniLM's time on the same question and
seed: MiniLM only; more: MiniLM and BGE. The final order is the `path` field. Five test splits pooled.
**Result (share of test questions).** PopQA, ReTriage: no reranker 25.1%; MiniLM only, keep MiniLM
32.6%, back to retriever 13.5%; MiniLM and BGE, keep BGE 16.1%, back to MiniLM 7.4%, back to retriever
5.3%. Rule: MiniLM order 52.3%, BGE 47.7%. TriviaQA, ReTriage: 3.4 / 51.2 / 14.3 / 20.1 / 6.5 / 4.5%;
rule 35.7 / 64.3%. **Meaning.** ReTriage uses all its options, including stopping early and falling
back; it calls BGE for 29% of PopQA questions against the rule's 48%. Table 6.x in the thesis.

## E29: question type as a signal for ReTriage (8 Dec 2026)

**Goal.** Figure 6.4 (E23) shows that reranking helps some PopQA question types far more than others,
while ReTriage does not see the type. Does adding it help? **Setup.** CPU, saved scores.
`python src/qtype_e29.py` -> results/e29_qtype_popqa.txt. ReTriage trained exactly as in the main
comparison (titles, fallback, 60/20/20 stratified splits, five seeds, lambda chosen by validation
MRR@10), once as is and once with the relation (raw PopQA `prop`) as a one-hot vector in every gate's
state; 11 relations with at least 30 questions, the rest "other". Same test splits.
**Result.** ReTriage MRR@10 0.651, Hit@10 0.741, 86.8 ms, 29% of questions end in BGE's order
(reproduces E13). With question type: 0.654, 0.749, 69.6 ms, 22%. MRR@10 difference +0.003
[-0.005, +0.011] over 925 unique test questions (not significant).
**Meaning.** The question type does not raise quality significantly, but ReTriage reaches the same
quality with about 20% less reranker time and fewer BGE calls (the time difference was not tested for
significance; the chosen lambdas differ). The type is PopQA metadata; most collections have no such
field, so this is a check of the idea, not a general signal. Still below the Agreement rule (0.660).

## E30: retrieval and long-answer time, and the BGE breaks for checking by hand (8 Dec 2026)

**Goal.** Close the "not measured" limitation of E26 (retrieval time, long answers) and export the 62
BGE breaks of RQ1 (k = 20) with their passages for a hand check. **Setup.** Job 212159
(`slurm/e30_timing.sh`), node cn18, NVIDIA A30, CPU Intel Xeon Gold 6342 @ 2.80 GHz, COMPLETED in
30 min. `src/rq1_breaks_k20.py` -> results/rq1_bge_breaks_k20.md; `src/retrieval_latency.py`
(bm25s, settings of bm25_beir.py, top 50, one query at a time, 200 queries after 5 warm-up) ->
results/e30_retrieval_latency.txt; `src/gen_latency.py --long --max-new-tokens 256` (RQ3 prompt with
the instruction to write a detailed answer of about 150 words, same 200 PopQA questions, greedy,
batch 1, bfloat16) -> results/e30_gen_long_a30.txt.
**Result.** Breaks: 62, automatic classes 25 / 6 / 25 / 6 (as Figure 6.3). BM25 median ms per query:
FiQA (57,638 docs) 0.6, Quora (522,931 docs) 3.2 (mean 5.9). Long answers: Qwen2.5-7B median 2,795 ms,
113.2 new tokens on average; Qwen2.5-3B 3,430 ms, 141.6 tokens (writes longer, so slower).
**Meaning.** Retrieval is negligible next to reranking. With short answers m3 (408 ms) is the largest
step (E26); with long answers generation dominates: reranker plus 7B generator 2,817 ms for MiniLM,
2,919 for BGE base, 3,203 for m3, so m3 is about 13% of a query and Always-m3 only about 14% slower
than Always-MiniLM. Saving reranker calls matters most in short-answer RAG.
**Next step.** Orusha reads the 62 breaks and fills in the class by reading; then update RQ1.

## E31: the pooled router with 50,000 MS MARCO training queries (9 Dec 2026)

**Goal.** Test whether the query-only router (Adaptive Re-Ranking, pooled) was weak in E25 only
because it saw 10,000 sampled MS MARCO training queries, against the paper's larger pooled set.

**Setup.** Jobs 212263 (BM25 on 50,000 sampled MS MARCO train queries, cores, 3 h 39 min),
212264_[0-4] (MiniLM and m3 reranking in 5 parts, V100, about 1 h 35 min each), 212955 (merge and
pooled router, V100, 2 h 36 min), all COMPLETED. A first router job (212265) stopped at its
consistency check: the HPC copy of the Quora test grades file had been rewritten by the
self-match rerun (E25b) without the Quora reranking; the committed copy was restored and the
router run again. Pooled train set now 58,899 queries (SciFact, NFCorpus, FiQA, 50,000 MS MARCO);
label shares BM25 59.7%, MiniLM 29.3%, m3 11.0%. Router validation accuracy per seed 0.43 to 0.51
(three balanced classes). ReTriage was learned again on the same 58,899 queries. The scores file
is stored gzipped (`_scores.jsonl.gz`, over GitHub's 100 MB limit); unpack with `gunzip -k`.

**Commands.**
`python src/ar_replication.py --train-ds scifact nfcorpus fiqa msmarco50k --ds <all 8> --pooled results/ar_router_pooled50k.jsonl`
-> results/e31_ar_pooled50k.txt;
`python src/ar_ci_pooled.py --train-ds scifact nfcorpus fiqa msmarco50k --ds <all 8> --pooled results/ar_router_pooled50k.jsonl --dump results/e31_pooled50k_perquery.json`
-> results/e31_ci_pooled50k.txt.

**Result: nDCG@10, 10,000 (E25) vs 50,000 MS MARCO training queries (mean reranker ms for the 50k run).**

| | Always-MiniLM | Agreement rule | Adaptive Re-Ranking 10k | Adaptive Re-Ranking 50k | ReTriage 10k | ReTriage 50k |
|---|---|---|---|---|---|---|
| SciFact | 0.686 | 0.720 | 0.696 | 0.690 (117) | 0.724 | 0.717 (676) |
| NFCorpus | 0.349 | 0.343 | 0.330 | 0.329 (266) | 0.338 | 0.342 (767) |
| FiQA | 0.341 | 0.370 | 0.341 | 0.353 (1005) | 0.365 | 0.360 (912) |
| MS MARCO | 0.393 | 0.395 | 0.289 | 0.319 (83) | 0.393 | 0.394 (211) |
| ArguAna | 0.428 | 0.621 | 0.609 | 0.542 (589) | 0.580 | 0.503 (687) |
| Quora | 0.832 | 0.879 | 0.832 | 0.837 (59) | 0.869 | 0.862 (62) |
| DBPedia | 0.428 | 0.432 | 0.347 | 0.393 (89) | 0.426 | 0.428 (206) |
| FEVER | 0.746 | 0.772 | 0.641 | 0.675 (195) | 0.769 | 0.762 (495) |

Paired bootstrap (10,000 draws, 5 seeds averaged): the Agreement rule is above the 50k router on
all eight datasets (intervals exclude 0; smallest gap NFCorpus +0.014, SciFact +0.030). ReTriage
(50k pool) is above the 50k router on six (SciFact, NFCorpus, MS MARCO, Quora, DBPedia, FEVER),
level on FiQA (+0.007 [-0.000, +0.015]) and below on ArguAna (-0.039). The 50k router is still
below Always-MiniLM on NFCorpus, MS MARCO, DBPedia and FEVER. ReTriage (50k pool) is below the rule
on FiQA, ArguAna, Quora and FEVER and level on the other four.

**What it means.**
1. Five times more MS MARCO training data helps the query-only router where it was weakest
   (MS MARCO +0.030, DBPedia +0.046, FEVER +0.034) but closes less than a third of its gap to
   Always-MiniLM on MS MARCO, and it loses 0.067 on ArguAna. The main E25 conclusion holds: the
   training-free Agreement rule is better on all eight datasets.
2. The extra data is 85% MS MARCO, where m3 rarely helps. Both learned steps move towards that
   prior: ReTriage calls m3 less (for example FEVER 708 -> 495 ms, ArguAna 992 -> 687 ms) and
   loses a little quality on the datasets where m3 helps. A bigger pool is not automatically a
   better pool; its mix matters.
3. The paper's pooled set (306,544 queries) is still about five times larger; this run reduces but
   does not remove the training-size caveat.

**In the thesis (9 Dec 2026).** Robustness check next to E25, not a replacement: Section 6.3.5
"Effect of training-set size on the router", Figure 6.11 (f25_ar_trainsize, `python3
src/make_ar_figures.py f25`, data in figures/data/f25_ar_trainsize.csv), Table 6.5; pointers in 6.3.1
to 6.3.3, Chapter 4, limitations, future work, abstract, introduction and conclusion. Per-query router
analysis for the 50k router: results/e31_router_errors.txt (`python src/ar_router_errors.py --pooled
results/ar_router_pooled50k.jsonl --ds <all 8>`).

## E32: the 62 BGE breaks read by hand (8 Dec 2026)

**Goal.** Check the automatic classification of RQ1 (Figure 6.3) by reading every BGE break at
k = 20. **Setup.** results/rq1_bge_breaks_k20.md (from E30); each case read by Orusha and classified
as A label artefact, B same page other paragraph, C similar-name page, D unrelated page; three cases
(20, 41, 61) re-checked after a first pass. Labels and notes: results/rq1_bge_breaks_k20_hand.csv.
**Result.** By hand: A 22 (35%), B 6, C 30, D 4. Of the 40 real breaks, 30 (75%) are same-name or
similar-name confusion. Automatic rule: A 25 (40%), B 6, C 25, D 6; agreement 56 of 62. The rule errs
where titles mislead: 3 retriever passages about the right entity under another title counted as
artefacts (20, 41, 61), 3 same-name confusions behind a different title counted as unrelated
(21, 30, 56). PopQA has two duplicated questions (31/32, 33/34). Earlier hand reading at k = 10:
20 of 51 (39%) artefacts.
**Meaning.** The RQ1 finding holds when read by hand: about a third of measured breaks are label
artefacts, and most real ones are entity confusion. Thesis text now reports the hand-checked numbers.
