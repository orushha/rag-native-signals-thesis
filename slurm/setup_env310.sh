#!/bin/bash
#SBATCH --job-name=setup_env310
#SBATCH --partition=scavenge
#SBATCH --cpus-per-task=2
#SBATCH --mem=16G
#SBATCH --time=02:00:00
#SBATCH --output=logs/%x_%j.out
# One-time setup of a Python 3.10 environment for the MLP routers and the RQ3 generator.
# HPC rule (admin, Nov 2026): installs must run as a JOB, never on the login node:  sbatch slurm/setup_env310.sh
# (The existing env310 was created on the login node before this rule was known; rebuild it this way if needed.)
set -euo pipefail
cd ~/rag-native-signals-thesis
mkdir -p /home/orth/tmp logs
export TMPDIR=/home/orth/tmp TMP_DIR=/home/orth/tmp TMP=/home/orth/tmp TEMP=/home/orth/tmp
deactivate 2>/dev/null || true
module load Miniconda3
conda create -y -p ./env310 --override-channels -c conda-forge python=3.10
source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate ./env310
pip install --upgrade pip
pip install torch --index-url https://download.pytorch.org/whl/cu121
pip install "transformers>=4.44,<4.50" accelerate scikit-learn pandas sentencepiece
python -c "import torch, transformers, sklearn; print('torch', torch.__version__, 'cuda build', torch.version.cuda, '| transformers', transformers.__version__, '| sklearn', sklearn.__version__)"
echo "Done. Activate later with: module load Miniconda3 && source \$(conda info --base)/etc/profile.d/conda.sh && conda activate ~/rag-native-signals-thesis/env310"
