import pandas as pd

def verify_103():
    df = pd.read_csv("data/popqa_signals_extracted.csv")
    print("="*65)
    print("AVAILABLE COLUMNS IN DATASET:")
    print(df.columns.tolist())
    print("="*65)
    
    row = df[df["query_idx"] == 103]
    print("\nEXACT DATA RECORD FOR QUERY 103:")
    print("-" * 65)
    for col in df.columns:
        print(f"  {col:<20}: {row[col].values[0]}")
    print("="*65)

if __name__ == "__main__":
    verify_103()
