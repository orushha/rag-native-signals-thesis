"""
Script: train_adaptive_threshold.py
Purpose: Formulate an adaptive decision rule to decide when a RAG system should 
         TRUST retrieved context vs. TRIGGER A FALLBACK (e.g., re-querying or web search).
Method: Trains interpretable Logistic Regression models comparing single-point signals 
        (Top-1 score) against distributional signals (Margin Gap) on PopQA 1k hard dataset.
"""

import os
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, roc_auc_score, precision_recall_curve, auc

def load_dataset(csv_path="data/hard_popqa_signals_1k.csv"):
    """Loads the 1,000-query hard distractor dataset extracted from Contriever."""
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Dataset {csv_path} not found. Ensure previous script executed.")
    
    df = pd.read_csv(csv_path)
    print(f"Loaded {len(df)} query signal records from {csv_path}.")
    return df

def evaluate_model(model_name, y_true, y_probs):
    """Computes key metrics (ROC-AUC and PR-AUC) for a given confidence model."""
    roc_auc = roc_auc_score(y_true, y_probs)
    precision, recall, _ = precision_recall_curve(y_true, y_probs)
    pr_auc = auc(recall, precision)
    
    print(f"[{model_name}] ROC-AUC: {roc_auc:.4f} | PR-AUC: {pr_auc:.4f}")
    return {"model": model_name, "roc_auc": round(roc_auc, 4), "pr_auc": round(pr_auc, 4)}

def main():
    print("=== Training Adaptive Routing Decision Rules for RAG Fallbacks ===")
    
    # 1. Load signal dataset
    df = load_dataset()
    
    # Define features and binary target (1 = True Hit, 0 = Failed Hit)
    X_top1 = df[["top_1_score"]].values
    X_gap = df[["gap_1_2"]].values
    X_combined = df[["top_1_score", "gap_1_2", "gap_1_5", "score_std"]].values
    y = df["hit_top1"].astype(int).values

    # 2. Train-Test Split (80% Train, 20% Holdout Test) for honest evaluation
    indices = np.arange(len(df))
    X_tr_idx, X_te_idx, y_train, y_test = train_test_split(
        indices, y, test_size=0.20, random_state=42, stratify=y
    )
    
    print(f"Dataset split: {len(y_train)} Train samples | {len(y_test)} Test samples.")
    print(f"Test Class Balance -> Hits: {sum(y_test == 1)} | Failures: {sum(y_test == 0)}\n")

    # 3. Model 1: Baseline Top-1 Similarity Score Model
    clf_top1 = LogisticRegression()
    clf_top1.fit(X_top1[X_tr_idx], y_train)
    probs_top1 = clf_top1.predict_proba(X_top1[X_te_idx])[:, 1]

    # 4. Model 2: Margin Gap Signal Model (\Delta_{1 \to 2})
    clf_gap = LogisticRegression()
    clf_gap.fit(X_gap[X_tr_idx], y_train)
    probs_gap = clf_gap.predict_proba(X_gap[X_te_idx])[:, 1]

    # 5. Model 3: Multi-Signal Model (All Native Signals)
    clf_combined = LogisticRegression()
    clf_combined.fit(X_combined[X_tr_idx], y_train)
    probs_combined = clf_combined.predict_proba(X_combined[X_te_idx])[:, 1]

    # 6. Evaluate all decision models on the unseen holdout test set
    print("=== Holdout Test Set Performance Comparison ===")
    res1 = evaluate_model("Baseline (Top-1 Score Only)", y_test, probs_top1)
    res2 = evaluate_model("Proposed (Margin Gap Delta_1->2 Only)", y_test, probs_gap)
    res3 = evaluate_model("Combined (All Retrieval Signals)", y_test, probs_combined)

    # 7. Formulate explicit decision boundary for RAG Fallback
    print("\n=== Adaptive Routing Decision Rule Parameters ===")
    # Extract decision threshold where Margin Gap gives optimal F1
    precisions, recalls, thresholds = precision_recall_curve(y_train, clf_gap.predict_proba(X_gap[X_tr_idx])[:, 1])
    f1_scores = 2 * (precisions * recalls) / (precisions + recalls + 1e-10)
    best_idx = np.argmax(f1_scores)
    best_threshold_prob = thresholds[best_idx] if best_idx < len(thresholds) else 0.5

    print(f"Optimal Probability Confidence Threshold: {best_threshold_prob:.4f}")
    
    # Save results summary
    results_df = pd.DataFrame([res1, res2, res3])
    results_df.to_csv("data/decision_rule_results.csv", index=False)
    print("\nSaved evaluation summary to data/decision_rule_results.csv")

if __name__ == "__main__":
    main()
