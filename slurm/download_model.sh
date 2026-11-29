#!/bin/bash
#SBATCH --job-name=download_model
#SBATCH --output=logs/%x_%j.out
#SBATCH --error=logs/%x_%j.err
#SBATCH --partition=cores
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
#SBATCH --time=01:00:00
# Downloads a model from Hugging Face into models/<name>. HPC rule: downloads run as a job,
# never on the login node. Partition "cores": CPU only, no GPU needed for a download.
# Submit from the project folder:
#   sbatch --export=ALL,REPO=BAAI/bge-reranker-v2-m3,NAME=bge-reranker-v2-m3 slurm/download_model.sh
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
# Hugging Face cache in my own temp folder, not in the home folder's default .cache
export HF_HOME=/home/orth/tmp/hf_home
PY=/home/orth/rag-native-signals-thesis/env310/bin/python
mkdir -p models
$PY -c "from huggingface_hub import snapshot_download; snapshot_download('${REPO}', local_dir='models/${NAME}')"
ls -la "models/${NAME}"
du -sh "models/${NAME}"
echo "FINISH: $(date)"
