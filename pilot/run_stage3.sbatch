#!/bin/bash
#SBATCH --job-name=stage3_routing
#SBATCH --output=stage3_%j.log
#SBATCH --error=stage3_%j.err
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --gres=gpu:1
#SBATCH --time=00:15:00

source env/bin/activate
python src/evaluate_adaptive_routing.py
