import json
import os
import requests


def download_sample_data(output_path="data/popqa_sample.jsonl"):
    """Downloads the official Self-RAG PopQA pre-retrieved file with inline fallback URLs.

    Self-RAG uses pre-retrieved context files containing queries, ground truth answers,
    and retrieved paragraphs.
    """
    # Create the local 'data' directory if it doesn't already exist
    os.makedirs("data", exist_ok=True)

    # Primary and fallback URLs where Self-RAG hosts evaluation data
    urls = [
        "https://raw.githubusercontent.com/AkariAsai/self-rag/main/popqa_longtail_w_gs.jsonl",
        "https://huggingface.co/datasets/selfrag/selfrag_eval/raw/main/popqa_longtail_w_gs.jsonl",
        "https://raw.githubusercontent.com/AkariAsai/self-rag/main/eval_data/popqa_longtail_w_gs.jsonl",
    ]

    # If the file is already downloaded, skip network fetching
    if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
        print(f"Dataset already cached at {output_path}")
        return True

    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"
    }

    # Iterate through potential URLs until a HTTP 200 OK response is received
    for url in urls:
        print(f"Attempting download from: {url}")
        try:
            res = requests.get(url, headers=headers, timeout=15)
            if res.status_code == 200:
                # Write fetched JSONL dataset to local path
                with open(output_path, "w", encoding="utf-8") as f:
                    f.write(res.text)
                print(f"Successfully saved dataset to {output_path}")
                return True
            else:
                print(f"--> HTTP Status {res.status_code} (Not found at this URL)")
        except requests.exceptions.RequestException as e:
            print(f"--> Network request failed for {url}: {e}")

    print("Error: Failed to fetch Self-RAG PopQA data from all candidate URLs.")
    return False


def inspect_entry(file_path="data/popqa_sample.jsonl"):
    """Parses and prints the structural layout of the first query and its retrieved passages.

    This helps us inspect key thesis questions:
    - What is the document structure?
    - How many passages are retrieved per query (k)?
    - What retrieval score or ranking metadata is available?
    """
    if not os.path.exists(file_path):
        print(f"Error: File {file_path} not found.")
        return

    # Read the first JSON object from the JSONL file
    with open(file_path, "r", encoding="utf-8") as f:
        first_line = f.readline()
        if not first_line:
            print("Error: File is empty.")
            return
        data = json.loads(first_line)

    print("\n=== Self-RAG Data Structure Inspection ===")
    # Print root dictionary keys (e.g., question, ctxs, answers)
    print(f"Query-level Keys: {list(data.keys())}")

    # Extract query text and possible ground truth answers
    query = data.get("question", data.get("query", "N/A"))
    answers = data.get("possible_answers", data.get("answers", "N/A"))
    print(f"\nQuery: {query}")
    print(f"Ground Truth Answers: {answers}")

    # Extract retrieved contexts/passages array
    ctxs = data.get("ctxs", [])
    print(f"\nTotal Retrieved Passages (k): {len(ctxs)}")

    # Inspect fields of the Rank-1 document
    if ctxs:
        print("\n--- Inspecting Rank 1 Passage (Top-1 Retrieved Doc) ---")
        first_doc = ctxs[0]
        print(f"Passage Metadata Keys: {list(first_doc.keys())}")
        print(f"Title: {first_doc.get('title', 'N/A')}")
        print(f"Snippet: {first_doc.get('text', '')[:150]}...")

        # Check for similarity scores or retriever confidence metrics
        score = first_doc.get("score", first_doc.get("retrieval_score", "N/A"))
        print(f"Retrieval Score/Metric: {score}")


def main():
    # Execute download check followed by entry inspection
    if download_sample_data():
        inspect_entry()


if __name__ == "__main__":
    main()