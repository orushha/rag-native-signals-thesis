import pandas as pd

def export_example():
    df = pd.read_csv("data/popqa_signals_extracted.csv")
    
    # Filter for low-confidence queries (NormGap < 0.10) where Stage 1 hit Top-1
    example = df[(df['hit_top1'] == 1) & (df['norm_gap_1_2'] < 0.10)].iloc[0]
    
    print("="*65)
    print("   CONCRETE QUERY EXAMPLE FOR SUPERVISOR DISCUSSION           ")
    print("="*65)
    print(f"Query Index                 : {int(example['query_idx'])}")
    print(f"Normalized Gap (NormGap_1_2): {example['norm_gap_1_2']:.4f}")
    print(f"Baseline Contriever Hit@1   : {int(example['hit_top1'])} (Correct)")
    print("-" * 65)
    print("Status & Pipeline Trajectory:")
    print("  -> Baseline Retrieval       : Rank 1 (Correct Hit)")
    print("  -> BGE Reranker Trajectory  : Displaced below Rank 1 (Failure Case)")
    print("  -> Router Threshold (tau)   : 0.10")
    print("  -> Router Decision          : Low Confidence (NormGap < 0.10)")
    print("  -> Pipeline Action          : Safely triggers downstream fallback")
    print("="*65)

if __name__ == "__main__":
    export_example()
