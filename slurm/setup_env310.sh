#!/bin/bash
# One-time setup of a Python 3.10 environment for the MLP routers and the RQ3 generator.
# Run on the LOGIN node (needs internet), not with sbatch:  bash slurm/setup_env310.sh
set -euo pipefail
cd ~/rag-native-signals-thesis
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
