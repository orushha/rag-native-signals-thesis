#!/bin/bash
#SBATCH --job-name=rq3_k20
#SBATCH --output=logs/%x_%j.out
#SBATCH --error=logs/%x_%j.err
#SBATCH --partition=acltr
#SBATCH --gres=gpu:a30:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=48G
#SBATCH --time=12:00:00
# RQ3 at depth k = 20: Qwen2.5-7B answers from the top-5 passages of keep order, MiniLM and BGE,
# where the rerankers saw 20 candidates (the setting of the decision steps in E10 to E14).
# The earlier RQ3 run (rq3_generate.sh) used k = 10, which does not match ReTriage's orders.
# ReTriage and the agreement rule always pick one of these three orders, so their answers are
# looked up from this file afterwards on a CPU (no new generation needed per decider).
# GPU A30 (24 GB): fits Qwen 7B in bfloat16. A GPU must be requested with --gres.
# The model must already be in models/Qwen2.5-7B-Instruct (it is, from the first RQ3 run).
# Submit from the project folder:
#   sbatch slurm/rq3_generate_k20.sh                    (PopQA, then TriviaQA)
#   sbatch --export=ALL,ONLY=popqa slurm/rq3_generate_k20.sh
set -e   # stop at the first error
set -x   # print every command in the log
echo "START: $(date) on $(hostname), git commit $(git -C ~/rag-native-signals-thesis rev-parse --short HEAD)"
cd ~/rag-native-signals-thesis

# My own temp folders (HPC intro), so nothing goes to the shared /tmp
mkdir -p /home/orth/tmp logs results
export TMPDIR=/home/orth/tmp
export TMP_DIR=/home/orth/tmp
export TMP=/home/orth/tmp
export TEMP=/home/orth/tmp

# Use env310's own Python directly, whatever environment is active in the submitting shell
PY=/home/orth/rag-native-signals-thesis/env310/bin/python
export TRANSFORMERS_OFFLINE=1 HF_HUB_OFFLINE=1
nvidia-smi --query-gpu=name,memory.total --format=csv

GEN=${GEN:-models/Qwen2.5-7B-Instruct}
ONLY=${ONLY:-both}   # popqa, trivia or both
if [ "$ONLY" != "trivia" ]; then
  $PY src/generate_rq3.py --data data/selfrag/popqa_longtail.jsonl \
    --scores results/rerank_per_query_title_k20_scores.jsonl \
    --model "$GEN" --dtype bfloat16 --n 5 --k 20 --out results/rq3_popqa_qwen7b_k20.jsonl
fi
if [ "$ONLY" != "popqa" ]; then
  $PY src/generate_rq3.py --data data/selfrag/triviaqa_test.jsonl \
    --scores results/trivia_rerank_per_query_title_k20_scores.jsonl \
    --model "$GEN" --dtype bfloat16 --n 5 --k 20 --out results/rq3_trivia_qwen7b_k20.jsonl
fi
echo "FINISH: $(date)"
