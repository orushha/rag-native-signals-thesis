#!/bin/bash
# E2c: same as E1 + E2, but the rerankers see "<title>. <text>". Labels still use the text only.
# Submit from the repo root (~/rag-native-signals-thesis):  sbatch slurm/rerank_e5b_trivia_k20.sh
#SBATCH --job-name=e5b_trivia_k20
#SBATCH --gpus=1
#SBATCH --mem=16G
#SBATCH --time=06:00:00
#SBATCH --output=logs/%x_%j.out

set -euo pipefail
cd ~/rag-native-signals-thesis
mkdir -p logs results

source env/bin/activate
export TRANSFORMERS_OFFLINE=1
export HF_HUB_OFFLINE=1

echo "Job $SLURM_JOB_ID on $(hostname) at $(date)"
echo "Git commit: $(git rev-parse --short HEAD 2>/dev/null || echo 'not a git repo')"
nvidia-smi --query-gpu=name,memory.total --format=csv || true

python3 src/rerank_eval.py \
  --data data/selfrag/triviaqa_test.jsonl \
  --models models/bge-reranker-base models/ms-marco-MiniLM-L-6-v2 \
  --k 20 \
  --out results/trivia_rerank_per_query_title_k20.csv \
  --with-title

echo "Finished at $(date)"
