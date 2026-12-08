#!/bin/bash
#SBATCH --job-name=gen_latency
#SBATCH --output=logs/%x_%j.out
#SBATCH --partition=acltr
#SBATCH --gres=gpu:a30:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=01:00:00
# E26: generator time per question (Qwen2.5 7B and 3B) on an A30, as E20 for the rerankers.
set -euo pipefail
cd ~/rag-native-signals-thesis
mkdir -p logs results /home/orth/tmp
export TMPDIR=/home/orth/tmp TMP_DIR=/home/orth/tmp TMP=/home/orth/tmp TEMP=/home/orth/tmp
export TRANSFORMERS_OFFLINE=1 HF_HUB_OFFLINE=1
echo "START $(date) on $(hostname), commit $(git rev-parse --short HEAD)"
nvidia-smi --query-gpu=name,memory.total --format=csv
env310/bin/python src/gen_latency.py --models models/Qwen2.5-7B-Instruct models/Qwen2.5-3B-Instruct --n 200
echo "FINISH $(date)"
