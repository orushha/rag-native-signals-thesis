import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, precision_recall_curve, f1_score

def main():
    df = pd.read_csv("data/popqa_signals_full.csv")
    print(f"Loaded {len(df)} samples from data/popqa_signals_full.csv")
    print(f"Global Hit@1 Rate: {df['hit_top1'].mean()*100:.2f}%\n")

    features = ["top_1_score", "gap_1_2", "gap_1_3", "gap_1_5", "norm_gap_1_2", "norm_gap_1_5", "score_std", "composite_signal"]
    X = df[features].values
    y = df["hit_top1"].astype(int).values

    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

    fold_aucs_s1 = []
    fold_aucs_gap = []
    fold_aucs_logreg = []

    for fold, (train_idx, test_idx) in enumerate(skf.split(X, y)):
        X_train, X_test = X[train_idx], X[test_idx]
        y_train, y_test = y[train_idx], y[test_idx]

        # Single feature baselines
        s1_test = X_test[:, features.index("top_1_score")]
        gap_test = X_test[:, features.index("norm_gap_1_2")]

        auc_s1 = roc_auc_score(y_test, s1_test)
        auc_gap = roc_auc_score(y_test, gap_test)

        # Logistic Regression on full feature vector
        clf = LogisticRegression(max_iter=1000)
        clf.fit(X_train, y_train)
        probs = clf.predict_proba(X_test)[:, 1]
        auc_lr = roc_auc_score(y_test, probs)

        fold_aucs_s1.append(auc_s1)
        fold_aucs_gap.append(auc_gap)
        fold_aucs_logreg.append(auc_lr)

    print("=== 5-Fold Cross Validation Results (14.2k Full PopQA) ===")
    print(f"Top-1 Score Baseline ROC-AUC:  {np.mean(fold_aucs_s1):.4f} +/- {np.std(fold_aucs_s1):.4f}")
    print(f"Norm Gap 1->2 ROC-AUC:         {np.mean(fold_aucs_gap):.4f} +/- {np.std(fold_aucs_gap):.4f}")
    print(f"LogReg Multi-Feature ROC-AUC:  {np.mean(fold_aucs_logreg):.4f} +/- {np.std(fold_aucs_logreg):.4f}")

    # Feature Importance Weights from final fit
    clf = LogisticRegression(max_iter=1000)
    clf.fit(X, y)
    print("\n=== Logistic Regression Feature Weights ===")
    for name, coef in zip(features, clf.coef_[0]):
        print(f"  {name:<20}: {coef:+.4f}")

if __name__ == "__main__":
    main()
