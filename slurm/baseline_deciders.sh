#!/bin/bash
#SBATCH --job-name=e13_deciders
#SBATCH --partition=scavenge
#SBATCH --gres=gpu:1
#SBATCH --mem=48G
#SBATCH --time=03:00:00
#SBATCH --output=logs/%x_%j.out
# E13: other methods' decision steps on my data.
# One-time setup on the login node (internet), see docs/experiment_log.md E13:
#   module load Miniconda3 && source "$(conda info --base)/etc/profile.d/conda.sh" && conda activate ./env310
#   pip install gdown   (sentencepiece is already in env310)
#   gdown --folder "https://drive.google.com/drive/folders/1CRFGsyNguXJwKSvFvJm_82GOOlkWSkW7" -O models/crag_evaluator
#   python -c "from huggingface_hub import snapshot_download; snapshot_download('selfrag/selfrag_llama2_7b', local_dir='models/selfrag_llama2_7b')"
#   python -c "from huggingface_hub import snapshot_download; snapshot_download('bert-base-uncased', local_dir='models/bert-base-uncased')"
# Submit:
#   sbatch --export=ALL,MODE=crag slurm/baseline_deciders.sh
#   sbatch --export=ALL,MODE=selfrag slurm/baseline_deciders.sh
#   sbatch --export=ALL,MODE=genc slurm/baseline_deciders.sh
set -euo pipefail
cd ~/rag-native-signals-thesis
module load Miniconda3
source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate ./env310
# Call env310's own Python explicitly: when the job is submitted from a shell where env310 is
# already active, "conda activate" can be a no-op after "module load" and "python" would then
# be Miniconda's base Python (no torch, no numpy).
PY=~/rag-native-signals-thesis/env310/bin/python
$PY -c "import torch, numpy, transformers; print('python ok: torch', torch.__version__, 'transformers', transformers.__version__)"
export TRANSFORMERS_OFFLINE=1 HF_HUB_OFFLINE=1
MODE=${MODE:-crag}
DATA=${DATA:-data/selfrag/popqa_longtail.jsonl}
TAG=${TAG:-popqa}
nvidia-smi --query-gpu=name,memory.total --format=csv
if [ "$MODE" = "genc" ]; then
  $PY src/genc_router.py --data results/rerank_per_query_title_k20_scores.jsonl \
    --csv results/rerank_per_query_title_k20.csv --out results/genc_router_popqa.jsonl
  $PY src/genc_router.py --data results/rerank_per_query_title_k20_scores.jsonl \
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
$PY src/baseline_deciders.py "$MODE" --data "$DATA" --model "$MODEL" --out "$OUT" --k 10
