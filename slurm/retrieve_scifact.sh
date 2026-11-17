#!/bin/bash
# E6: SciFact. Contriever top-100 retrieval, then MiniLM and BGE score all 100 pairs per claim.
# Labels = BEIR human relevance judgments (qrels). Submit from the repo root:
#   sbatch slurm/retrieve_scifact.sh                                   (Contriever-MS MARCO, as Self-RAG)
#   RETRIEVER=contriever TAG=scifact sbatch slurm/retrieve_scifact.sh  (unsupervised Contriever, job 182601)
#SBATCH --job-name=e6_scifact
#SBATCH --gpus=1
#SBATCH --mem=16G
#SBATCH --time=02:00:00
#SBATCH --output=logs/%x_%j.out

set -euo pipefail
cd ~/rag-native-signals-thesis
mkdir -p logs results data/beir
source env/bin/activate
export TRANSFORMERS_OFFLINE=1
export HF_HUB_OFFLINE=1

RETRIEVER=${RETRIEVER:-contriever-msmarco}
TAG=${TAG:-scifact_msmarco}
echo "Retriever: models/$RETRIEVER | output tag: $TAG"
echo "Job $SLURM_JOB_ID on $(hostname) at $(date)"
echo "Git commit: $(git rev-parse --short HEAD 2>/dev/null || echo 'not a git repo')"
nvidia-smi --query-gpu=name,memory.total --format=csv || true

python3 src/beir_retrieve.py \
  --beir-dir data/beir/scifact \
  --model models/$RETRIEVER \
  --k 100 \
  --out data/beir/${TAG}_top100.jsonl

python3 src/rerank_eval.py \
  --data data/beir/${TAG}_top100.jsonl \
  --models models/bge-reranker-base models/ms-marco-MiniLM-L-6-v2 \
  --k 100 \
  --match qrels \
  --with-title \
  --out results/${TAG}_rerank_per_query_k100.csv

python3 src/depth_analysis.py results/${TAG}_rerank_per_query_k100.csv 1 3 5 10 20 50 100

echo "Finished at $(date)"
