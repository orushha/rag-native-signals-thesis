#!/bin/bash
#SBATCH --job-name=e8_m3
#SBATCH --output=logs/%x_%j.out
#SBATCH --error=logs/%x_%j.err
#SBATCH --partition=acltr
#SBATCH --gres=gpu:v100:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=08:00:00
# E8: stronger expensive reranker, BAAI/bge-reranker-v2-m3 (about 568M parameters; used by
# Genc et al. and by Jacob et al.). Scores every candidate with MiniLM and bge-reranker-v2-m3,
# title + text, and writes per-question CSV + per-passage scores (_scores.jsonl).
# GPU V100 (32 GB): enough for a 568M cross-encoder in float32. Requested with --gres.
# The model must be downloaded first, as a job: slurm/download_model.sh (see there).
# Submit from the project folder, one job per dataset (DEP = the download job's id, so this job
# waits until the download has finished):
#   sbatch --dependency=afterok:$DEP --export=ALL,DATA=data/selfrag/popqa_longtail.jsonl,K=20,MATCH=substring,OUT=m3_popqa_k20.csv slurm/rerank_m3.sh
#   sbatch --dependency=afterok:$DEP --export=ALL,DATA=data/selfrag/triviaqa_test.jsonl,K=20,MATCH=substring,OUT=m3_trivia_k20.csv slurm/rerank_m3.sh
#   sbatch --dependency=afterok:$DEP --export=ALL,DATA=data/beir/scifact_msmarco_top100.jsonl,K=100,MATCH=qrels,OUT=m3_scifact_msmarco_k100.csv slurm/rerank_m3.sh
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

# Use env310's own Python directly, whatever environment is active in the submitting shell
PY=/home/orth/rag-native-signals-thesis/env310/bin/python
export TRANSFORMERS_OFFLINE=1 HF_HUB_OFFLINE=1
nvidia-smi --query-gpu=name,memory.total --format=csv
echo "DATA=$DATA K=$K MATCH=$MATCH OUT=$OUT"
M3=$(stage_model models/bge-reranker-v2-m3)
MINI=$(stage_model models/ms-marco-MiniLM-L-6-v2)
$PY src/rerank_eval.py --data "$DATA" --models "$M3" "$MINI" \
  --k "$K" --match "$MATCH" --with-title --batch 16 --out "$OUTDIR/$OUT"
echo "FINISH: $(date)"
