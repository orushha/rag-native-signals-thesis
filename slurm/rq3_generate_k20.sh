#!/bin/bash
#SBATCH --job-name=rq3_k20
#SBATCH --output=logs/%x_%j.out
#SBATCH --error=logs/%x_%j.err
#SBATCH --partition=acltr
#SBATCH --gres=gpu:a30:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=48G
#SBATCH --time=12:00:00
# RQ3 at depth k = 20: Qwen2.5-7B answers from the top-5 passages of keep order, MiniLM and BGE,
# where the rerankers saw 20 candidates (the setting of the decision steps in E10 to E14).
# The earlier RQ3 run (rq3_generate.sh) used k = 10, which does not match ReTriage's orders.
# ReTriage and the agreement rule always pick one of these orders, so their answers are looked
# up from this file afterwards on a CPU (no new generation per decider).
# GPU A30 (24 GB): fits Qwen 7B in bfloat16. A GPU must be requested with --gres.
# No node is named: SLURM picks a free one with the requested GPU.
# The model must already be in models/Qwen2.5-7B-Instruct (it is, from the first RQ3 run).
# Submit from the project folder:
#   sbatch slurm/rq3_generate_k20.sh                    (PopQA, then TriviaQA)
#   sbatch --export=ALL,ONLY=popqa slurm/rq3_generate_k20.sh
# Fewer passages for the generator (N = 1 or 3; default 5). Output names get _n1 / _n3:
#   sbatch --export=ALL,N=1 slurm/rq3_generate_k20.sh
# Another generator (download it first with slurm/download_model.sh); MTAG goes into the file name:
#   sbatch --export=ALL,GEN=models/Qwen2.5-3B-Instruct,MTAG=qwen3b slurm/rq3_generate_k20.sh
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
    mkdir -p "$LOCAL/models" && cp -r "$1" "$LOCAL/models/" && echo "$LOCAL/models/$(basename "$1")"
  else
    echo "$1"
  fi
}

# Use env310's own Python directly, whatever environment is active in the submitting shell
PY=/home/orth/rag-native-signals-thesis/env310/bin/python
export TRANSFORMERS_OFFLINE=1 HF_HUB_OFFLINE=1
nvidia-smi --query-gpu=name,memory.total --format=csv

GEN=$(stage_model "${GEN:-models/Qwen2.5-7B-Instruct}")
ONLY=${ONLY:-both}   # popqa, trivia or both
N=${N:-5}            # passages the generator reads
MTAG=${MTAG:-qwen7b} # generator name in the output file
SUF=""; if [ "$N" != "5" ]; then SUF="_n${N}"; fi
if [ "$ONLY" != "trivia" ]; then
  $PY src/generate_rq3.py --data data/selfrag/popqa_longtail.jsonl \
    --scores results/rerank_per_query_title_k20_scores.jsonl \
    --model "$GEN" --dtype bfloat16 --n "$N" --k 20 --out "$OUTDIR/rq3_popqa_${MTAG}_k20${SUF}.jsonl"
fi
if [ "$ONLY" != "popqa" ]; then
  $PY src/generate_rq3.py --data data/selfrag/triviaqa_test.jsonl \
    --scores results/trivia_rerank_per_query_title_k20_scores.jsonl \
    --model "$GEN" --dtype bfloat16 --n "$N" --k 20 --out "$OUTDIR/rq3_trivia_${MTAG}_k20${SUF}.jsonl"
fi
echo "FINISH: $(date)"
