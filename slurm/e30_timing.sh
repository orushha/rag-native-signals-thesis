#!/bin/bash
#SBATCH --job-name=e30_timing
#SBATCH --output=logs/%x_%j.out
#SBATCH --partition=acltr
#SBATCH --gres=gpu:a30:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=02:00:00
# E30: (1) export the 62 BGE breaks for checking by hand (CPU, seconds),
# (2) BM25 retrieval time per query on FiQA and Quora (CPU), (3) long-answer generation time (A30).
set -euo pipefail
cd ~/rag-native-signals-thesis
mkdir -p logs results /home/orth/tmp
export TMPDIR=/home/orth/tmp TMP_DIR=/home/orth/tmp TMP=/home/orth/tmp TEMP=/home/orth/tmp
export TRANSFORMERS_OFFLINE=1 HF_HUB_OFFLINE=1
PY=env310/bin/python
echo "START $(date) on $(hostname), commit $(git rev-parse --short HEAD)"
nvidia-smi --query-gpu=name,memory.total --format=csv
lscpu | grep -E "Model name|^CPU\(s\)" || true   # CPU model, for the CPU timings
$PY src/rq1_breaks_k20.py --data data/selfrag/popqa_longtail.jsonl --out results/rq1_bge_breaks_k20.md
$PY src/retrieval_latency.py --dsets fiqa quora --out results/e30_retrieval_latency.txt
$PY src/gen_latency.py --models models/Qwen2.5-7B-Instruct models/Qwen2.5-3B-Instruct --n 200 \
  --long --max-new-tokens 256 --out results/e30_gen_long_a30.txt
echo "FINISH $(date)"
