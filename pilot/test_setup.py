import io
import sys
import pandas as pd
import requests
import torch


def main():
    # --- 1. Python Environment & System Checks ---
    print("=== Environment Verification ===")
    print(f"Python Version: {sys.version.split()[0]}")

    cuda_available = torch.cuda.is_available()
    print(f"CUDA Available: {cuda_available}")

    if cuda_available:
        print(f"GPU Device: {torch.cuda.get_device_name(0)}")
    else:
        print("Note: Running on CPU/Login node (No GPU allocated)")

    # --- 2. Benchmark Dxataset Loading Check ---
    print("\n=== Dataset Loading Check ===")

    # Exact location from the official Adaptive Retrieval (PopQA) paper repo
    url = "https://raw.githubusercontent.com/AlexTMallen/adaptive-retrieval/main/data/popQA.tsv"
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"
    }

    try:
        res = requests.get(url, headers=headers, timeout=10)
        if res.status_code == 200:
            popqa_df = pd.read_csv(io.StringIO(res.text), sep="\t")
            print("Successfully loaded PopQA!")
            print(f"Total queries: {len(popqa_df)}")
            print(f"Columns: {list(popqa_df.columns)}")
            print(f"Sample Question: {popqa_df.iloc[0]['question']}")
            print(
                f"Ground Truth Answers: {popqa_df.iloc[0]['possible_answers']}"
            )
        else:
            print(f"Failed to fetch dataset: HTTP {res.status_code}")
    except requests.exceptions.ConnectionError:
        print(
            "Network Error: Unable to reach GitHub. Check cluster internet access."
        )
    except requests.exceptions.Timeout:
        print("Request Timed Out.")


if __name__ == "__main__":
    main()