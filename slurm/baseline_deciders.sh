#!/bin/bash
#SBATCH --job-name=e13_deciders
#SBATCH --partition=scavenge
#SBATCH --gres=gpu:h100:1
#SBATCH --mem=48G
#SBATCH --time=03:00:00
#SBATCH --output=logs/%x_%j.out
# E13: other methods' decision steps on my data.
# One-time setup on the login node (internet), see docs/experiment_log.md E13:
#   source env310/bin/activate
#   pip install sentencepiece gdown
#   gdown --folder "https://drive.google.com/drive/folders/1CRFGsyNguXJwKSvFvJm_82GOOlkWSkW7" -O models/crag_evaluator
#   huggingface-cli download selfrag/selfrag_llama2_7b --local-dir models/selfrag_llama2_7b
#   huggingface-cli download bert-base-uncased --local-dir models/bert-base-uncased
# Submit:
#   sbatch --export=ALL,MODE=crag slurm/baseline_deciders.sh
#   sbatch --export=ALL,MODE=selfrag slurm/baseline_deciders.sh
#   sbatch --export=ALL,MODE=genc slurm/baseline_deciders.sh
set -euo pipefail
cd ~/rag-native-signals-thesis
source env310/bin/activate
export TRANSFORMERS_OFFLINE=1 HF_HUB_OFFLINE=1
MODE=${MODE:-crag}
DATA=${DATA:-data/selfrag/popqa_longtail.jsonl}
TAG=${TAG:-popqa}
nvidia-smi --query-gpu=name,memory.total --format=csv
if [ "$MODE" = "genc" ]; then
  python src/genc_router.py --data results/rerank_per_query_title_k20_scores.jsonl \
    --csv results/rerank_per_query_title_k20.csv --out results/genc_router_popqa.jsonl
  python src/genc_router.py --data results/rerank_per_query_title_k20_scores.jsonl \
    --csv results/rerank_per_query_title_k20.csv \
    --train-data results/trivia_rerank_per_query_title_k20_scores.jsonl \
    --train-csv results/trivia_rerank_per_query_title_k20.csv --out results/genc_router_popqa_from_trivia.jsonl
  exit 0
fi
if [ "$MODE" = "crag" ]; then
  MODEL=${MODEL:-models/crag_evaluator}
  OUT=results/crag_scores_${TAG}.jsonl
else
  MODEL=${MODEL:-models/selfrag_llama2_7b}
  OUT=results/selfrag_isrel_${TAG}.jsonl
fi
python src/baseline_deciders.py "$MODE" --data "$DATA" --model "$MODEL" --out "$OUT" --k 10
