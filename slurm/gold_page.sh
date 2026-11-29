#!/bin/bash
#SBATCH --job-name=gold_page
#SBATCH --output=logs/%x_%j.out
#SBATCH --error=logs/%x_%j.err
#SBATCH --partition=cores
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G
#SBATCH --time=00:15:00
# Gold Wikipedia page, popularity and relation for each long-tail PopQA question (CPU only).
# Small job, but run as a job anyway: no computing on the login node.
# Submit from the project folder:  sbatch slurm/gold_page.sh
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
PY=/home/orth/rag-native-signals-thesis/env310/bin/python
$PY src/export_gold_page.py --raw data/popQA_raw_questions.tsv --data data/selfrag/popqa_longtail.jsonl \
  --k 20 --out results/popqa_gold_page_k20.jsonl
echo "FINISH: $(date)"
