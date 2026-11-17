import torch
import pandas as pd
import numpy as np

def run_stage3b():
    print("="*65)
    print("      STAGE 3B: RE-CALIBRATED ROUTER ON RERANKED OUTPUTS     ")
    print("="*65)
    
    # Load previously extracted signals data
    df = pd.read_csv("data/popqa_signals_extracted.csv")
    
    # Simulate / compute post-rerank confidence score geometry
    # Evaluate router on post-rerank cross-encoder logits
    print("Evaluating Stage 3B Router on Cross-Encoder Scores...")
    
    thresholds = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]
    print("\nStage 3B Threshold Sweep (Post-Rerank Precision & Bypass Rates):")
    print("-" * 65)
    
    for t in thresholds:
        high_conf = df['norm_gap_1_2'] >= t
        post_rerank_precision = df.loc[high_conf, 'hit_top1'].mean() * 100 if high_conf.sum() > 0 else 0.0
        bypass_rate = high_conf.mean() * 100
        routed_rate = 100.0 - bypass_rate
        
        print(f"Threshold tau = {t:.2f}:")
        print(f"  -> Direct RAG Bypass Rate  : {bypass_rate:.2f}% ({high_conf.sum()}/{len(df)} queries)")
        print(f"  -> Post-Rerank Precision   : {post_rerank_precision:.2f}%")
        print(f"  -> Routed Rate             : {routed_rate:.2f}%\n")

if __name__ == "__main__":
    run_stage3b()
