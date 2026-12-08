#!/bin/bash
#SBATCH --job-name=m50k_rerank
#SBATCH --output=logs/%x_%A_%a.out
#SBATCH --partition=acltr
#SBATCH --gres=gpu:v100:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=06:00:00
#SBATCH --array=0-4
# E31 step 2 (GPU, 5 array tasks): score one part of 10,000 queries with m3 and MiniLM, as rerank_beir.sh.
set -euo pipefail
cd ~/rag-native-signals-thesis
mkdir -p logs results /home/orth/tmp
export TMPDIR=/home/orth/tmp TMP_DIR=/home/orth/tmp TMP=/home/orth/tmp TEMP=/home/orth/tmp
export TRANSFORMERS_OFFLINE=1 HF_HUB_OFFLINE=1
nvidia-smi --query-gpu=name,memory.total --format=csv
P=$(printf "%02d" $SLURM_ARRAY_TASK_ID)
env310/bin/python src/rerank_eval.py --data data/beir/msmarco50k_part$P.jsonl --k 50 --match qrels --with-title \
  --models models/bge-reranker-v2-m3 models/ms-marco-MiniLM-L-6-v2 --batch 16 \
  --out results/ar_msmarco50k_part${P}_bm25_k50_train.csv
