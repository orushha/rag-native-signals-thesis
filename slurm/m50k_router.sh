#!/bin/bash
#SBATCH --job-name=m50k_router
#SBATCH --output=logs/%x_%j.out
#SBATCH --partition=acltr
#SBATCH --gres=gpu:v100:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=16:00:00
# E31 step 3 (GPU): merge the 5 parts, then train the pooled router with 50,000 MS MARCO queries
# instead of 10,000 (as router_pooled.sh otherwise) and predict all eight test sets.
set -euo pipefail
cd ~/rag-native-signals-thesis
mkdir -p logs results /home/orth/tmp
export TMPDIR=/home/orth/tmp TMP_DIR=/home/orth/tmp TMP=/home/orth/tmp TEMP=/home/orth/tmp
export TRANSFORMERS_OFFLINE=1 HF_HUB_OFFLINE=1
nvidia-smi --query-gpu=name,memory.total --format=csv
env310/bin/python src/merge_parts.py --parts results/ar_msmarco50k_part0{0..4}_bm25_k50_train.csv \
  --out results/ar_msmarco50k_bm25_k50_train.csv
env310/bin/python src/ar_router.py --train-ds scifact nfcorpus fiqa msmarco50k \
  --test-ds scifact nfcorpus fiqa msmarco arguana quora dbpedia-entity fever --out results/ar_router_pooled50k.jsonl
