#!/bin/bash
#SBATCH --job-name=rerank_stage2
#SBATCH --output=rerank_%j.log
#SBATCH --error=rerank_%j.err
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --gres=gpu:1
#SBATCH --time=00:30:00

source env/bin/activate
python src/evaluate_reranker.py
