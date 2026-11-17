#!/bin/bash
# RQ3: generator answers from the top-5 passages of each strategy (keep, MiniLM, BGE, cascade),
# on PopQA and TriviaQA (SciFact has no answer strings, so it is not used for RQ3).
# Needs the generator downloaded first (login node, env310):
#   python -c "from huggingface_hub import snapshot_download; snapshot_download('Qwen/Qwen2.5-7B-Instruct', local_dir='models/Qwen2.5-7B-Instruct')"
# Submit from the repo root:  sbatch slurm/rq3_generate.sh
#SBATCH --job-name=rq3_gen
#SBATCH --partition=acltr
#SBATCH --gres=gpu:a100_40gb:1
#SBATCH --mem=48G
#SBATCH --time=06:00:00
#SBATCH --output=logs/%x_%j.out

set -euo pipefail
cd ~/rag-native-signals-thesis
mkdir -p logs results
module load Miniconda3
source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate ./env310
export TRANSFORMERS_OFFLINE=1
export HF_HUB_OFFLINE=1

echo "Job $SLURM_JOB_ID on $(hostname) at $(date)"
echo "Git commit: $(git rev-parse --short HEAD 2>/dev/null || echo 'not a git repo')"
nvidia-smi --query-gpu=name,memory.total --format=csv || true

GEN=${GEN:-models/Qwen2.5-7B-Instruct}
TAG=${TAG:-qwen7b}
DTYPE=${DTYPE:-bfloat16}   # use DTYPE=float16 on V100 or RTX 8000

ONLY=${ONLY:-both}         # popqa, trivia or both
if [ "$ONLY" != "trivia" ]; then
python src/generate_rq3.py --data data/selfrag/popqa_longtail.jsonl \
  --scores results/rerank_per_query_title_scores.jsonl \
  --model $GEN --dtype $DTYPE --n 5 --k 10 --out results/rq3_popqa_${TAG}.jsonl
fi
if [ "$ONLY" != "popqa" ]; then
python src/generate_rq3.py --data data/selfrag/triviaqa_test.jsonl \
  --scores results/trivia_rerank_per_query_title_scores.jsonl \
  --model $GEN --dtype $DTYPE --n 5 --k 10 --out results/rq3_trivia_${TAG}.jsonl
fi

echo "Finished at $(date)"
