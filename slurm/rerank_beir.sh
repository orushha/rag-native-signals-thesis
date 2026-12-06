#!/bin/bash
#SBATCH --job-name=rerank_beir
#SBATCH --output=logs/%x_%j.out
#SBATCH --partition=acltr
#SBATCH --gres=gpu:v100:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=12:00:00
# Adaptive Re-Ranking replication, step 2 (GPU): score the BM25 top 50 with m3, MiniLM and BGE base.
# Writes per-query CSVs and per-passage scores (_scores.jsonl) to results/. Run after bm25_beir.sh.
set -euo pipefail
IFS=$' \t\n:'   # dataset and split lists are separated by ":"
cd ~/rag-native-signals-thesis
mkdir -p logs results /home/orth/tmp
export TMPDIR=/home/orth/tmp TMP_DIR=/home/orth/tmp TMP=/home/orth/tmp TEMP=/home/orth/tmp
export TRANSFORMERS_OFFLINE=1 HF_HUB_OFFLINE=1
PY=env310/bin/python
nvidia-smi --query-gpu=name,memory.total --format=csv

for DS in ${DSETS:-scifact:nfcorpus:fiqa}; do   # lists use ':' (e.g. DSETS=msmarco, SPLITS=train:dev)
  for S in ${SPLITS:-train:test}; do
    $PY src/rerank_eval.py --data data/beir/${DS}_bm25_top50_$S.jsonl --k 50 --match qrels --with-title \
      --models models/bge-reranker-v2-m3 models/ms-marco-MiniLM-L-6-v2 models/bge-reranker-base \
      --batch 16 --out results/ar_${DS}_bm25_k50_$S.csv
  done
done
