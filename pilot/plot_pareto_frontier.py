import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

df = pd.read_csv("data/popqa_signals_extracted.csv")

thresholds = np.linspace(0.01, 0.85, 50)
coverages, accuracies, routes = [], [], []

for t in thresholds:
    high_conf = df['norm_gap_1_2'] >= t
    acc = df.loc[high_conf, 'hit_top1'].mean() * 100 if high_conf.sum() > 0 else 100.0
    cov = high_conf.mean() * 100
    coverages.append(cov)
    accuracies.append(acc)
    routes.append(100.0 - cov)

plt.figure(figsize=(8, 5))
plt.plot(routes, accuracies, marker='o', color='#1f77b4', linewidth=2, label='Native Signal Gating (NormGap)')
plt.axhline(y=91.27, color='r', linestyle='--', label='Baseline Contriever (91.27%)')
plt.axhline(y=80.11, color='g', linestyle=':', label='Blind BGE Reranker (80.11%)')

plt.title('Thesis Stage 3: Trade-off Between LLM Routing Rate & RAG Precision')
plt.xlabel('Queries Routed to Downstream LLM / Reranker (%)')
plt.ylabel('Retained RAG Top-1 Accuracy (%)')
plt.grid(True, alpha=0.3)
plt.legend(loc='lower right')
plt.tight_layout()

plt.savefig('data/pareto_frontier.png', dpi=300)
print("Saved Pareto frontier plot to 'data/pareto_frontier.png'.")
