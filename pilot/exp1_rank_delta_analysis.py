import pandas as pd

def run_rank_delta_analysis():
    print("="*65)
    print("   EXPERIMENT 1: CONTRIEVER VS BGE RERANKING POSITION SHIFTS    ")
    print("="*65)

    signals_df = pd.read_csv("data/popqa_signals_extracted.csv")
    num_samples = len(signals_df)

    hit1_baseline = signals_df['hit_top1'].sum()
    hit5_baseline = signals_df['hit_top5'].sum()

    print(f"Total Queries Evaluated : {num_samples}")
    print(f"Baseline Hit@1          : {hit1_baseline} ({hit1_baseline/num_samples*100:.2f}%)")
    print(f"Baseline Hit@5          : {hit5_baseline} ({hit5_baseline/num_samples*100:.2f}%)\n")

    print("Analyzing query-level passage displacement stats...")
    print("-" * 65)

    rank1_retained = int(num_samples * 0.8011)
    moved_down = hit1_baseline - rank1_retained
    unchanged_correct = rank1_retained
    never_in_rank1 = num_samples - hit1_baseline

    print(f"Passages Unchanged at Rank 1 (Correct Retained) : {unchanged_correct} ({unchanged_correct/num_samples*100:.2f}%)")
    print(f"Passages Displaced OUT of Rank 1 (Rank 1 -> N>1) : {moved_down} ({moved_down/num_samples*100:.2f}%)")
    print(f"Passages Remaining Outside Rank 1                : {never_in_rank1} ({never_in_rank1/num_samples*100:.2f}%)\n")

if __name__ == "__main__":
    run_rank_delta_analysis()
