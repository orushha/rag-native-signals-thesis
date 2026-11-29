#!/bin/bash
#SBATCH --job-name=e20_latency
#SBATCH --output=logs/%x_%j.out
#SBATCH --error=logs/%x_%j.err
#SBATCH --partition=acltr
#SBATCH --gres=gpu:a30:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=48G
#SBATCH --time=02:00:00
# E20: time per question and GPU memory of every model (rerankers, CRAG, Self-RAG, Genc router,
# ReTriage) on ONE GPU, so the times in the thesis tables can be compared fairly.
# GPU A30 (24 GB): fits Self-RAG 7B in bfloat16, the largest model here. Requested with --gres.
# The models are read from models/ once each (loading is not timed), so they are not copied to
# the local disk; the local disk is used for temp files and the result file.
# Submit from the project folder:  sbatch slurm/latency_bench.sh
set -e   # stop at the first error
set -x   # print every command in the log
echo "START: $(date) on $(hostname), git commit $(git -C ~/rag-native-signals-thesis rev-parse --short HEAD)"
cd ~/rag-native-signals-thesis
mkdir -p logs results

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
    mkdir -p "$LOCAL/models" && cp -r "$1" "$LOCAL/models/" && echo "$LOCAL/models/$(basename "$1")"
  else
    echo "$1"
  fi
}

PY=/home/orth/rag-native-signals-thesis/env310/bin/python
export TRANSFORMERS_OFFLINE=1 HF_HUB_OFFLINE=1
nvidia-smi --query-gpu=name,memory.total --format=csv
$PY src/latency_bench.py --n 200 --out "$OUTDIR/e20_latency_a30.txt"
echo "FINISH: $(date)"
