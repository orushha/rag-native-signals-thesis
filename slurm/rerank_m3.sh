#!/bin/bash
# E8: stronger expensive reranker, BAAI/bge-reranker-v2-m3 (the model used by Genc et al. 2026 and
# "Drowning in Documents"). Scores MiniLM + bge-reranker-v2-m3 on all candidates, title + text.
# Download once on the login node (env310):
#   python -c "from huggingface_hub import snapshot_download; snapshot_download('BAAI/bge-reranker-v2-m3', local_dir='models/bge-reranker-v2-m3')"
# Submit (one job per dataset), from the repo root:
#   DATA=data/selfrag/popqa_longtail.jsonl K=20 MATCH=substring OUT=results/m3_popqa_k20.csv sbatch slurm/rerank_m3.sh
#   DATA=data/selfrag/triviaqa_test.jsonl  K=20 MATCH=substring OUT=results/m3_trivia_k20.csv sbatch --time=08:00:00 slurm/rerank_m3.sh
#   DATA=data/beir/scifact_msmarco_top100.jsonl K=100 MATCH=qrels OUT=results/m3_scifact_k100.csv sbatch slurm/rerank_m3.sh
#SBATCH --job-name=e8_m3
#SBATCH --gpus=1
#SBATCH --mem=24G
#SBATCH --time=04:00:00
#SBATCH --output=logs/%x_%j.out

set -euo pipefail
cd ~/rag-native-signals-thesis
mkdir -p logs results
source env/bin/activate
export TRANSFORMERS_OFFLINE=1
export HF_HUB_OFFLINE=1

echo "Job $SLURM_JOB_ID on $(hostname) at $(date) | DATA=$DATA K=$K MATCH=$MATCH OUT=$OUT"
echo "Git commit: $(git rev-parse --short HEAD 2>/dev/null || echo 'not a git repo')"
nvidia-smi --query-gpu=name,memory.total --format=csv || true

python3 src/rerank_eval.py \
  --data "$DATA" \
  --models models/bge-reranker-v2-m3 models/ms-marco-MiniLM-L-6-v2 \
  --k "$K" --match "$MATCH" --with-title --batch 8 \
  --out "$OUT"

python3 src/depth_analysis.py "$OUT"

echo "Finished at $(date)"
