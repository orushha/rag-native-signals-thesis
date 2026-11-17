#!/bin/bash
# E7 part 2: Contriever-MS MARCO vectors of question + top-3 passages, then routers and
# cascades that see them (LR and MLP). Runs in env310. Submit from the repo root:
#   sbatch slurm/e7b_vectors.sh
# Needs results/scifact_msmarco_rerank_per_query_k100.csv (job e6_scifact with the default retriever).
#SBATCH --job-name=e7b_vectors
#SBATCH --gpus=1
#SBATCH --mem=24G
#SBATCH --time=03:00:00
#SBATCH --output=logs/%x_%j.out

set -euo pipefail
cd ~/rag-native-signals-thesis
mkdir -p logs results data/emb
module load Miniconda3
source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate ./env310
export TRANSFORMERS_OFFLINE=1
export HF_HUB_OFFLINE=1

echo "Job $SLURM_JOB_ID on $(hostname) at $(date)"
echo "Git commit: $(git rev-parse --short HEAD 2>/dev/null || echo 'not a git repo')"
python -c "import torch, transformers, sklearn; print('torch', torch.__version__, '| transformers', transformers.__version__, '| sklearn', sklearn.__version__)"
nvidia-smi --query-gpu=name,memory.total --format=csv || true

M=models/contriever-msmarco
python src/embed_router_inputs.py --data data/selfrag/popqa_longtail.jsonl --model $M --n 3 --out data/emb/emb_popqa.npz
python src/embed_router_inputs.py --data data/selfrag/triviaqa_test.jsonl --model $M --n 3 --out data/emb/emb_trivia.npz
python src/embed_router_inputs.py --data data/beir/scifact_msmarco_top100.jsonl --model $M --n 3 --out data/emb/emb_scifact.npz

python src/slice_k.py results/scifact_msmarco_rerank_per_query_k100.csv 10 results/scifact_msmarco_rerank_per_query_k10.csv

python src/mlp_vectors_e7b.py results/rerank_per_query_title.csv data/emb/emb_popqa.npz --tag popqa_title
python src/mlp_vectors_e7b.py results/trivia_rerank_per_query_title.csv data/emb/emb_trivia.npz --tag trivia_title
python src/mlp_vectors_e7b.py results/scifact_msmarco_rerank_per_query_k10.csv data/emb/emb_scifact.npz --tag scifact_msmarco_k10

echo "Finished at $(date)"
