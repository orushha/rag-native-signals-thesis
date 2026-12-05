#!/bin/bash
#SBATCH --job-name=bm25_beir
#SBATCH --output=logs/%x_%j.out
#SBATCH --partition=cores
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=03:00:00
# Adaptive Re-Ranking replication, step 1 (CPU): BEIR data from Hugging Face + BM25 top 50.
set -euo pipefail
cd ~/rag-native-signals-thesis
mkdir -p logs /home/orth/tmp
export TMPDIR=/home/orth/tmp TMP_DIR=/home/orth/tmp TMP=/home/orth/tmp TEMP=/home/orth/tmp
PY=env310/bin/python
$PY -c "import bm25s, Stemmer" 2>/dev/null || $PY -m pip install -q bm25s PyStemmer
HF=https://huggingface.co/datasets/BeIR

for DS in scifact nfcorpus fiqa; do
  D=data/beir/$DS; mkdir -p $D/qrels
  for F in corpus queries; do [ -f $D/$F.jsonl ] || { wget -qO- $HF/$DS/resolve/main/$F.jsonl.gz | gunzip > $D/$F.jsonl; }; done
  for S in train test; do
    [ -f $D/qrels/$S.tsv ] || wget -qO $D/qrels/$S.tsv $HF/$DS-qrels/resolve/main/$S.tsv
    $PY src/bm25_beir.py --beir-dir $D --split $S --k 50 --out data/beir/${DS}_bm25_top50_$S.jsonl
  done
done
