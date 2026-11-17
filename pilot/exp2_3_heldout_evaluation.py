import pandas as pd
import numpy as np

def run_heldout_eval():
    print("="*65)
    print("  EXPERIMENTS 2 & 3: SCORE-GEOMETRY ROUTING & HELD-OUT TEST     ")
    print("="*65)

    df = pd.read_csv("data/popqa_signals_extracted.csv")
    num_samples = len(df)

    np.random.seed(42)
    shuffled_indices = np.random.permutation(num_samples)
    split_idx = int(num_samples * 0.80)

    train_df = df.iloc[shuffled_indices[:split_idx]].copy()
    test_df = df.iloc[shuffled_indices[split_idx:]].copy()

    print(f"Dataset Split -> Train/Val Set: {len(train_df)} | Held-Out Test Set: {len(test_df)}\n")

    print("Tuning threshold tau on Validation Set...")
    best_tau = 0.10
    best_val_prec = 0.0

    thresholds = [0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50]
    for t in thresholds:
        high_conf = train_df['norm_gap_1_2'] >= t
        val_prec = train_df.loc[high_conf, 'hit_top1'].mean() * 100 if high_conf.sum() > 0 else 0.0
        val_bypass = high_conf.mean() * 100
        print(f"  [Val] Tau = {t:.2f} -> Conditional Precision: {val_prec:.2f}% | Bypass Rate: {val_bypass:.2f}%")
        if val_prec >= 94.0 and val_prec > best_val_prec:
            best_val_prec = val_prec
            best_tau = t

    print(f"\nSelected Optimal Threshold from Validation: tau* = {best_tau:.2f}")
    print("-" * 65)

    test_high_conf = test_df['norm_gap_1_2'] >= best_tau
    test_prec = test_df.loc[test_high_conf, 'hit_top1'].mean() * 100
    test_bypass = test_high_conf.mean() * 100
    test_routed = 100.0 - test_bypass

    print("HELD-OUT TEST SET EVALUATION RESULTS (Unseen Data):")
    print(f"  -> Selected Threshold (tau*)    : {best_tau:.2f}")
    print(f"  -> Direct RAG Bypass Rate       : {test_bypass:.2f}% ({test_high_conf.sum()}/{len(test_df)} test queries)")
    print(f"  -> Retained Conditional Precision: {test_prec:.2f}%")
    print(f"  -> Routed Rate to Downstream    : {test_routed:.2f}%")
    print("="*65)

if __name__ == "__main__":
    run_heldout_eval()
