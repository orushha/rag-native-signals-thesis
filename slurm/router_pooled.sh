#!/bin/bash
#SBATCH --job-name=router_pooled
#SBATCH --output=logs/%x_%j.out
#SBATCH --partition=acltr
#SBATCH --gres=gpu:v100:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=08:00:00
# Adaptive Re-Ranking replication: ONE router trained on the pooled train splits of the four in-domain
# datasets (as the paper's 306k pooled training queries suggest), predicting all eight test sets.
set -euo pipefail
cd ~/rag-native-signals-thesis
mkdir -p logs results /home/orth/tmp
export TMPDIR=/home/orth/tmp TMP_DIR=/home/orth/tmp TMP=/home/orth/tmp TEMP=/home/orth/tmp
export TRANSFORMERS_OFFLINE=1 HF_HUB_OFFLINE=1
nvidia-smi --query-gpu=name,memory.total --format=csv

env310/bin/python src/ar_router.py --train-ds scifact nfcorpus fiqa msmarco \
  --test-ds scifact nfcorpus fiqa msmarco arguana quora dbpedia-entity fever --out results/ar_router_pooled.jsonl
