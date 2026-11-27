#!/bin/bash
#SBATCH --job-name=install_protobuf
#SBATCH --output=logs/%x_%j.out
#SBATCH --error=logs/%x_%j.err
#SBATCH --partition=cores
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G
#SBATCH --time=00:15:00
# Installs the protobuf package into env310 (needed by the Self-RAG tokenizer).
# HPC rule: installs run as a job, never on the login node.
# Partition "cores": CPU only, no GPU needed for an install. No node is named, SLURM picks a free one.
# Submit from the project folder:  cd ~/rag-native-signals-thesis && sbatch slurm/install_protobuf.sh

set -e   # stop at the first error
set -x   # print every command in the log

echo "START: $(date) on $(hostname)"
cd ~/rag-native-signals-thesis

# My own temp and cache folders (from the HPC intro), so nothing goes to the shared /tmp
mkdir -p /home/orth/tmp /home/orth/tmp/pip_cache
export TMPDIR=/home/orth/tmp
export TMP_DIR=/home/orth/tmp
export TMP=/home/orth/tmp
export TEMP=/home/orth/tmp
export PIP_CACHE_DIR=/home/orth/tmp/pip_cache

# Use env310's own Python directly, so the right environment is used whatever is active
PY=/home/orth/rag-native-signals-thesis/env310/bin/python

$PY -m pip install protobuf

# Check that it is installed
$PY -c "import google.protobuf; print('protobuf', google.protobuf.__version__)"

echo "FINISH: $(date)"
