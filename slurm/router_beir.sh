#!/bin/bash
#SBATCH --job-name=router_beir
#SBATCH --output=logs/%x_%j.out
#SBATCH --partition=acltr
#SBATCH --gres=gpu:v100:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=04:00:00
# Adaptive Re-Ranking replication, step 4 (GPU): train their BERT router (their recipe), 5 seeds,
# on the same splits as ReTriage; predictions for the test split go to results/ar_router_<ds>.jsonl.
set -euo pipefail
IFS=$' \t\n:'   # dataset and split lists are separated by ":"
cd ~/rag-native-signals-thesis
mkdir -p logs results /home/orth/tmp
export TMPDIR=/home/orth/tmp TMP_DIR=/home/orth/tmp TMP=/home/orth/tmp TEMP=/home/orth/tmp
export TRANSFORMERS_OFFLINE=1 HF_HUB_OFFLINE=1
PY=env310/bin/python
nvidia-smi --query-gpu=name,memory.total --format=csv

for DS in ${DSETS:-scifact:nfcorpus:fiqa}; do
  $PY src/ar_router.py --ds $DS --out results/ar_router_$DS.jsonl
done
