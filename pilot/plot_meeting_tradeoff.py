import os
import matplotlib
matplotlib.use('Agg')  # Force headless non-GUI backend for HPC SSH sessions
import matplotlib.pyplot as plt

def generate_tradeoff_plot():
    # Ensure destination directory exists
    os.makedirs("data", exist_ok=True)
    
    # Data from validation evaluation run
    thresholds = [0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50]
    val_precision = [92.86, 94.39, 96.43, 97.61, 98.16, 98.66, 99.31, 99.69]
    val_bypass = [94.17, 89.00, 83.90, 79.88, 76.86, 73.75, 67.32, 59.84]

    fig, ax1 = plt.subplots(figsize=(8, 5), dpi=300)

    # Precision Axis (Left)
    color = 'tab:blue'
    ax1.set_xlabel('Score Gap Threshold (tau)', fontsize=12, fontweight='bold')
    ax1.set_ylabel('Retained Conditional Precision (%)', color=color, fontsize=12, fontweight='bold')
    ax1.plot(thresholds, val_precision, color=color, marker='o', linewidth=2.5, label='Conditional Precision')
    ax1.tick_params(axis='y', labelcolor=color)
    ax1.set_ylim(90, 101)

    # Annotations
    ax1.annotate('94.39% @ tau=0.10', xy=(0.10, 94.39), xytext=(0.12, 92.5),
                 arrowprops=dict(facecolor=color, shrink=0.05, width=1, headwidth=6))
    ax1.annotate('99.69% @ tau=0.50', xy=(0.50, 99.69), xytext=(0.38, 98.5),
                 arrowprops=dict(facecolor=color, shrink=0.05, width=1, headwidth=6))

    # Bypass Rate Axis (Right)
    ax2 = ax1.twinx()  
    color = 'tab:orange'
    ax2.set_ylabel('Direct RAG Bypass Rate (%)', color=color, fontsize=12, fontweight='bold')
    ax2.plot(thresholds, val_bypass, color=color, marker='s', linestyle='--', linewidth=2.5, label='Bypass Rate')
    ax2.tick_params(axis='y', labelcolor=color)
    ax2.set_ylim(50, 100)

    plt.title('Stage 3A: Precision vs. Bypass Rate Trade-off (NormGap_1_2)', fontsize=13, fontweight='bold', pad=15)
    fig.tight_layout()
    
    output_path = "data/routing_tradeoff_chart.png"
    plt.savefig(output_path)
    plt.close()
    
    print(f"Plot successfully saved to: {output_path}")

if __name__ == "__main__":
    generate_tradeoff_plot()
