import io
import json
import os
import torch
import numpy as np
import pandas as pd
from transformers import AutoTokenizer, AutoModel
from sklearn.metrics import precision_recall_curve, auc

def load_msmarco_contriever():
    local_path = "./models/contriever-msmarco"
    if os.path.exists(os.path.join(local_path, "pytorch_model.bin")):
        print(f"Loading local contriever-msmarco from: {local_path}...")
        model_name = local_path
    else:
        print("Local msmarco path incomplete, falling back to Hugging Face...")
        model_name = "facebook/contriever-msmarco"

    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModel.from_pretrained(model_name)
    if torch.cuda.is_available():
        model = model.cuda()
        print("Model loaded on GPU.")
    return tokenizer, model

def compute_mean_pooled_embeddings(texts, tokenizer, model):
    inputs = tokenizer(texts, padding=True, truncation=True, max_length=512, return_tensors="pt")
    if torch.cuda.is_available():
        inputs = {k: v.cuda() for k, v in inputs.items()}

    with torch.no_grad():
        outputs = model(**inputs)
        token_embeddings = outputs[0]
        mask = inputs['attention_mask'].unsqueeze(-1).expand(token_embeddings.size()).float()
        sum_embeddings = torch.sum(token_embeddings * mask, 1)
        sum_mask = torch.clamp(mask.sum(1), min=1e-9)
        embeddings = sum_embeddings / sum_mask
    return embeddings

def evaluate_hit(passage_text, possible_answers):
    passage_lower = passage_text.lower()
    for ans in possible_answers:
        if isinstance(ans, str) and ans.lower() in passage_lower:
            return True
    return False

def calculate_pr_auc(y_true, y_scores):
    if len(np.unique(y_true)) < 2:
        return 0.0
    precision, recall, _ = precision_recall_curve(y_true, y_scores)
    return auc(recall, precision)

def main():
    print("=== Extracting Retrieval-Native Signals on PopQA TSV ===")
    tokenizer, model = load_msmarco_contriever()

    dataset_path = "data/popqa_longtail_w_gs.jsonl"
    if not os.path.exists(dataset_path):
        print(f"Error: {dataset_path} not found.")
        return

    popqa_df = pd.read_csv(dataset_path, sep="\t")
    print(f"Successfully loaded {len(popqa_df)} PopQA queries.")

    # Candidate corpus pool for testing signal metrics
    candidate_corpus = [
        "George Rankin was an Australian politician and military officer who served as a Senator for Victoria.",
        "George Rankin (1888–1957) was a high-ranking officer in the Australian Imperial Force during WWI and WWII.",
        "George Rankin was an American professional baseball player born in 1911 in Philadelphia.",
        "The Rankin family held significant landholdings and political influence throughout 20th-century Australia.",
        "John Mayne was an Australian merchant, politician, and philanthropist who founded the Mayne Chair at the University of Queensland.",
        "Henry Feilden was a British army officer, politician, and ornithologist who served as MP for Blackburn.",
        "Kathy Saltzman is an American politician who served as a member of the Minnesota Senate.",
        "Eleanor Davis is an American cartoonist, illustrator, and graphic novelist based in Athens, Georgia."
    ]

    print(f"Pre-computing embeddings for {len(candidate_corpus)} candidate corpus passages...")
    corpus_embs = compute_mean_pooled_embeddings(candidate_corpus, tokenizer, model)

    results = []
    num_samples = (len(popqa_df))
    print(f"Processing first {num_samples} queries...")

    for idx in range(num_samples):
        row = popqa_df.iloc[idx]
        query = row['question']
        
        raw_ans = row['possible_answers']
        try:
            answers = json.loads(raw_ans) if isinstance(raw_ans, str) else [str(raw_ans)]
        except Exception:
            answers = [str(raw_ans)]

        query_emb = compute_mean_pooled_embeddings([query], tokenizer, model)
        scores = torch.matmul(query_emb, corpus_embs.T).squeeze(0).cpu().numpy()

        ranked_indices = np.argsort(scores)[::-1]
        sorted_scores = scores[ranked_indices]
        top_passage = candidate_corpus[ranked_indices[0]]

        s1 = float(sorted_scores[0])
        s2 = float(sorted_scores[1])
        s3 = float(sorted_scores[2]) if len(sorted_scores) > 2 else s2
        gap_1_2 = s1 - s2
        gap_1_3 = s1 - s3
        score_mean = float(np.mean(sorted_scores))
        score_std = float(np.std(sorted_scores))
        hit_1 = evaluate_hit(top_passage, answers)

        results.append({
            "query": query,
            "top_1_score": round(s1, 4),
            "gap_1_2": round(gap_1_2, 4),
            "gap_1_3": round(gap_1_3, 4),
            "score_mean": round(score_mean, 4),
            "score_std": round(score_std, 4),
            "hit_top1": hit_1
        })

    df = pd.DataFrame(results)
    print("\n=== Summary Statistics Across 100 Queries ===")
    print(f"Overall Hit@1 Accuracy: {df['hit_top1'].mean() * 100:.2f}%")
    
    print("\n=== Signal Comparison: Correct (Hit=True) vs Incorrect (Hit=False) ===")
    grouped = df.groupby("hit_top1")[["top_1_score", "gap_1_2", "gap_1_3", "score_std"]].mean()
    print(grouped.round(4).to_string())

    y_true = df["hit_top1"].astype(int).values
    print("\n=== Signal Predictiveness (PR-AUC) ===")
    print(f"PR-AUC (Top-1 Score): {calculate_pr_auc(y_true, df['top_1_score'].values):.4f}")
    print(f"PR-AUC (Gap 1->2):   {calculate_pr_auc(y_true, df['gap_1_2'].values):.4f}")
    print(f"PR-AUC (Score Std):  {calculate_pr_auc(y_true, df['score_std'].values):.4f}")

    df.to_csv("data/popqa_signals_full.csv", index=False)
    print("\nSaved signal results to data/popqa_signals_full.csv")

if __name__ == "__main__":
    main()
