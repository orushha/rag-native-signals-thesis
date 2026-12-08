#!/bin/bash
#SBATCH --job-name=m50k_bm25
#SBATCH --output=logs/%x_%j.out
#SBATCH --partition=cores
#SBATCH --cpus-per-task=4
#SBATCH --mem=40G
#SBATCH --time=05:00:00
# E31 step 1 (CPU): BM25 top 50 for 50,000 MS MARCO train queries (5 x the 10,000 of E24),
# split into 5 parts of 10,000 for reranking in parallel.
set -euo pipefail
cd ~/rag-native-signals-thesis
mkdir -p logs results /home/orth/tmp
export TMPDIR=/home/orth/tmp TMP_DIR=/home/orth/tmp TMP=/home/orth/tmp TEMP=/home/orth/tmp
F=data/beir/msmarco50k_bm25_top50_train.jsonl
env310/bin/python src/bm25_beir.py --beir-dir data/beir/msmarco --split train --k 50 --max-queries 50000 \
  --out $F --grades-out results/ar_msmarco50k_bm25_k50_train_grades.jsonl
split -n l/5 -d --additional-suffix=.jsonl $F data/beir/msmarco50k_part
wc -l data/beir/msmarco50k_part*.jsonl
