#!/bin/bash
#SBATCH --job-name=e13_deciders
#SBATCH --output=logs/%x_%j.out
#SBATCH --error=logs/%x_%j.err
#SBATCH --partition=acltr
#SBATCH --gres=gpu:a30:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=48G
#SBATCH --time=08:00:00
# E13: other methods' decision steps on my data (CRAG, Self-RAG, Genc et al. router).
# Partition acltr: normal-priority GPU queue (HPC intro: use it instead of scavenge when in a hurry).
# GPU A30 (24 GB): enough for Self-RAG 7B and supports bfloat16. A GPU must be requested with
# --gres; a node name alone gives none. Check GPU names with: sinfo -o "%N %G"
# No node is named: SLURM picks a free one with the requested GPU.
# Models must already be in models/ (downloads are done as jobs, not on the login node).
# Submit from the project folder:
#   PopQA:    sbatch --export=ALL,MODE=selfrag slurm/baseline_deciders.sh   (MODE=crag or genc)
#   TriviaQA (11,313 questions, about 8 times PopQA; PopQA took 16 to 24 min, so a few hours):
#   sbatch --export=ALL,MODE=selfrag,DATA=data/selfrag/triviaqa_test.jsonl,TAG=trivia slurm/baseline_deciders.sh
#   sbatch --gres=gpu:1 --export=ALL,MODE=crag,DATA=data/selfrag/triviaqa_test.jsonl,TAG=trivia slurm/baseline_deciders.sh
#   sbatch --gres=gpu:1 --export=ALL,MODE=genc_trivia slurm/baseline_deciders.sh
#   (--gres=gpu:1 on the command line replaces the A30 request: CRAG and Genc need no bfloat16)
set -e   # stop at the first error
set -x   # print every command in the log
echo "START: $(date) on $(hostname), git commit $(git -C ~/rag-native-signals-thesis rev-parse --short HEAD)"
cd ~/rag-native-signals-thesis
mkdir -p logs

# My own temp folders (HPC intro), so nothing goes to the shared /tmp
mkdir -p /home/orth/tmp
export TMPDIR=/home/orth/tmp
export TMP_DIR=/home/orth/tmp
export TMP=/home/orth/tmp
export TEMP=/home/orth/tmp

# Fast local disk on the node (HPC intro: /scratch on the cn and dgx nodes, /temp on asus1-2).
# The model is copied there so it is read from local disk, not over the network from home.
# Results are written there too and copied back to results/ when the job ends, also if it fails.
# Everything in it is deleted at the end (clean up after yourself). If there is no such disk,
# the job works from the home folder instead, as the earlier jobs did.
LOCAL=""
for d in /scratch /temp; do
  if [ -d "$d" ] && [ -w "$d" ]; then LOCAL="$d/orth_${SLURM_JOB_ID}"; break; fi
done
HOME_RESULTS=/home/orth/rag-native-signals-thesis/results
if [ -n "$LOCAL" ]; then
  mkdir -p "$LOCAL/tmp" "$LOCAL/results"
  export TMPDIR="$LOCAL/tmp" TMP_DIR="$LOCAL/tmp" TMP="$LOCAL/tmp" TEMP="$LOCAL/tmp"
  cleanup() {
    cp -v "$LOCAL"/results/* "$HOME_RESULTS"/ 2>/dev/null || true
    rm -rf "$LOCAL"
    echo "cleaned up $LOCAL"
  }
  trap cleanup EXIT
  trap "cleanup; exit 1" INT TERM   # cancelled or out of time: still copy back and clean up
  OUTDIR="$LOCAL/results"
  echo "working on local disk $LOCAL"
  df -h "$LOCAL"
else
  OUTDIR="$HOME_RESULTS"
  echo "no local disk found, working from the home folder"
fi
stage_model() {   # copy a model folder to the local disk and print its new path
  if [ -n "$LOCAL" ]; then
    cp -r "$1" "$LOCAL/model" && echo "$LOCAL/model"
  else
    echo "$1"
  fi
}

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
    --csv results/rerank_per_query_title_k20.csv --out "$OUTDIR/genc_router_popqa.jsonl"
  $PY src/genc_router.py --data results/rerank_per_query_title_k20_scores.jsonl \
    --csv results/rerank_per_query_title_k20.csv \
    --train-data results/trivia_rerank_per_query_title_k20_scores.jsonl \
    --train-csv results/trivia_rerank_per_query_title_k20.csv --out "$OUTDIR/genc_router_popqa_from_trivia.jsonl"
  echo "FINISH: $(date)"
  exit 0
fi
if [ "$MODE" = "genc_trivia" ]; then
  # Genc et al. router with TriviaQA as the test set: trained on TriviaQA, and trained on PopQA (transfer)
  $PY src/genc_router.py --data results/trivia_rerank_per_query_title_k20_scores.jsonl \
    --csv results/trivia_rerank_per_query_title_k20.csv --out "$OUTDIR/genc_router_trivia.jsonl"
  $PY src/genc_router.py --data results/trivia_rerank_per_query_title_k20_scores.jsonl \
    --csv results/trivia_rerank_per_query_title_k20.csv \
    --train-data results/rerank_per_query_title_k20_scores.jsonl \
    --train-csv results/rerank_per_query_title_k20.csv --out "$OUTDIR/genc_router_trivia_from_popqa.jsonl"
  echo "FINISH: $(date)"
  exit 0
fi
if [ "$MODE" = "crag" ]; then
  MODEL=${MODEL:-models/crag_evaluator}
  OUT=crag_scores_${TAG}.jsonl
else
  MODEL=${MODEL:-models/selfrag_llama2_7b}
  OUT=selfrag_isrel_${TAG}.jsonl
fi
MODEL=$(stage_model "$MODEL")
$PY src/baseline_deciders.py "$MODE" --data "$DATA" --model "$MODEL" --out "$OUTDIR/$OUT" --k 10
echo "FINISH: $(date)"
