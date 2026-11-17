#!/bin/bash
# E2c: same as E1 + E2, but the rerankers see "<title>. <text>". Labels still use the text only.
# Submit from the repo root (~/rag-native-signals-thesis):  sbatch slurm/rerank_e2d_title_word.sh
#SBATCH --job-name=e2d_title_word
#SBATCH --gpus=1
#SBATCH --mem=16G
#SBATCH --time=02:00:00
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
  --data data/selfrag/popqa_longtail.jsonl \
  --models models/bge-reranker-base models/ms-marco-MiniLM-L-6-v2 \
  --k 10 \
  --out results/rerank_per_query_title_word.csv --match word \
  --with-title

echo "Finished at $(date)"
