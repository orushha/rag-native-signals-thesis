import numpy as np
import pandas as pd
from sklearn.model_selection import KFold
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score

# 1. Load dataset
df = pd.read_csv("data/popqa_signals_1k.csv")

# 2. Extract features
df['norm_gap_1_2'] = df['gap_1_2'] / (df['score_std'] + 1e-8)
df['norm_gap_1_5'] = df['gap_1_5'] / (df['score_std'] + 1e-8)

feature_cols = ['gap_1_2', 'gap_1_5', 'norm_gap_1_2', 'norm_gap_1_5', 'score_std', 'composite_signal']
X = df[feature_cols].values
y = df['hit_top1'].values

# 3. Fit full model with scaling to inspect weights
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)
model = LogisticRegression().fit(X_scaled, y)

print("\n=================== FEATURE IMPORTANCE (COEFFICIENTS) ===================")
for col, coef in zip(feature_cols, model.coef_[0]):
    print(f"{col:20s}: {coef:+.4f}")
print("=========================================================================\n")
