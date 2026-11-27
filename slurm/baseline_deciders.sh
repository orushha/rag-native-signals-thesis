#!/bin/bash
#SBATCH --job-name=e13_deciders
#SBATCH --output=logs/%x_%j.out
#SBATCH --error=logs/%x_%j.err
#SBATCH --partition=acltr
#SBATCH --gres=gpu:a30:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=48G
#SBATCH --time=03:00:00
# E13: other methods' decision steps on my data (CRAG, Self-RAG, Genc et al. router).
# Partition acltr: normal-priority GPU queue (HPC intro: use it instead of scavenge when in a hurry).
# GPU A30 (24 GB, on cn7 and cn18): enough for Self-RAG 7B and supports bfloat16. A GPU must be
# requested with --gres; a node name alone gives none. Check GPU names with: sinfo -o "%N %G"
# Models must already be in models/ (downloads are done as jobs, not on the login node).
# Submit from the project folder:
#   sbatch --export=ALL,MODE=selfrag slurm/baseline_deciders.sh
#   (MODE=crag or MODE=genc for the other two)
set -e   # stop at the first error
set -x   # print every command in the log
echo "START: $(date) on $(hostname)"
cd ~/rag-native-signals-thesis

# My own temp folders (HPC intro), so nothing goes to the shared /tmp
mkdir -p /home/orth/tmp logs
export TMPDIR=/home/orth/tmp
export TMP_DIR=/home/orth/tmp
export TMP=/home/orth/tmp
export TEMP=/home/orth/tmp

# Use env310's own Python directly, whatever environment is active in the submitting shell
PY=/home/orth/rag-native-signals-thesis/env310/bin/python
$PY -c "import torch, numpy, transformers; print('python ok: torch', torch.__version__, 'transformers', transformers.__version__)"
export TRANSFORMERS_OFFLINE=1 HF_HUB_OFFLINE=1
nvidia-smi --query-gpu=name,memory.total --format=csv
MODE=${MODE:-crag}
DATA=${DATA:-data/selfrag/popqa_longtail.jsonl}
TAG=${TAG:-popqa}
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
