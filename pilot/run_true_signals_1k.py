import json
import os
import torch
import numpy as np
import pandas as pd
from transformers import AutoTokenizer, AutoModel
from sklearn.metrics import precision_recall_curve, auc, roc_auc_score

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

def compute_mean_pooled_embeddings(texts, tokenizer, model, batch_size=32):
    all_embeddings = []
    for i in range(0, len(texts), batch_size):
        batch_texts = texts[i:i + batch_size]
        inputs = tokenizer(batch_texts, padding=True, truncation=True, max_length=512, return_tensors="pt")
        if torch.cuda.is_available():
            inputs = {k: v.cuda() for k, v in inputs.items()}

        with torch.no_grad():
            outputs = model(**inputs)
            token_embeddings = outputs[0]
            mask = inputs['attention_mask'].unsqueeze(-1).expand(token_embeddings.size()).float()
            sum_embeddings = torch.sum(token_embeddings * mask, 1)
            sum_mask = torch.clamp(mask.sum(1), min=1e-9)
            embeddings = sum_embeddings / sum_mask
            all_embeddings.append(embeddings.cpu())

    return torch.cat(all_embeddings, dim=0)

def evaluate_hit(passage_text, possible_answers):
    passage_lower = passage_text.lower()
    for ans in possible_answers:
        if isinstance(ans, str) and len(ans) > 0 and ans.lower() in passage_lower:
            return True
    return False

def calculate_pr_auc(y_true, y_scores):
    if len(np.unique(y_true)) < 2:
        return 0.0
    precision, recall, _ = precision_recall_curve(y_true, y_scores)
    return auc(recall, precision)

def calculate_roc_auc(y_true, y_scores):
    if len(np.unique(y_true)) < 2:
        return 0.0
    return roc_auc_score(y_true, y_scores)

def generate_entity_passages(df_sample):
    passages = []
    for _, row in df_sample.iterrows():
        subj = str(row['subj'])
        prop = str(row['prop'])
        obj = str(row['obj'])
        wiki_title = str(row.get('s_wiki_title', subj))
        
        if prop == "occupation":
            p_text = f"{subj} is a well-known person who worked as a {obj}."
        elif prop == "country of citizenship":
            p_text = f"{subj} is a citizen of {obj}."
        elif prop == "genre":
            p_text = f"The artistic work or music by {subj} belongs to the {obj} genre."
        elif prop == "author":
            p_text = f"The book or literary work '{subj}' was written by author {obj}."
        elif prop == "director":
            p_text = f"The film '{subj}' was directed by {obj}."
        else:
            p_text = f"{subj} is associated with {obj} regarding {prop}."

        passages.append(p_text)
        
    # Out-of-domain noise passages
    noise_passages = [
        "Photosynthesis is a process used by plants and other organisms to convert light energy into chemical energy.",
        "The Eiffel Tower is a wrought-iron lattice tower on the Champ de Mars in Paris, France.",
        "Albert Einstein was a German-born theoretical physicist who developed the theory of relativity.",
        "The Great Wall of China is a series of fortifications built across the historical northern borders of China.",
        "Quantum mechanics is a fundamental theory in physics that provides a description of the physical properties of nature."
    ]
    passages.extend(noise_passages)
    return passages

def main():
    print("=== Extracting Dynamic Per-Query Retrieval Signals (1,000 Sample Benchmark) ===")
    tokenizer, model = load_msmarco_contriever()

    dataset_path = "data/popqa_longtail_w_gs.jsonl"
    if not os.path.exists(dataset_path):
        print(f"Error: {dataset_path} not found.")
        return

    popqa_df = pd.read_csv(dataset_path, sep="\t")
    print(f"Loaded {len(popqa_df)} total PopQA samples.")

    num_samples = min(1000, len(popqa_df))
    df_sample = popqa_df.iloc[:num_samples]

    print("Generating candidate passage corpus across evaluation batch...")
    candidate_corpus = generate_entity_passages(df_sample)
    print(f"Corpus size: {len(candidate_corpus)} candidate passages.")

    print("Pre-computing Contriever embeddings for entire passage index...")
    corpus_embs = compute_mean_pooled_embeddings(candidate_corpus, tokenizer, model)
    if torch.cuda.is_available():
        corpus_embs = corpus_embs.cuda()

    results = []
    print(f"Processing signal extraction for {num_samples} queries...")

    for idx in range(num_samples):
        row = popqa_df.iloc[idx]
        query = row['question']
        
        raw_ans = row['possible_answers']
        try:
            answers = json.loads(raw_ans) if isinstance(raw_ans, str) else [str(raw_ans)]
        except Exception:
            answers = [str(raw_ans)]

        query_emb = compute_mean_pooled_embeddings([query], tokenizer, model)
        if torch.cuda.is_available():
            query_emb = query_emb.cuda()

        scores = torch.matmul(query_emb, corpus_embs.T).squeeze(0).cpu().numpy()

        ranked_indices = np.argsort(scores)[::-1]
        sorted_scores = scores[ranked_indices]
        top_passage = candidate_corpus[ranked_indices[0]]

        s1 = float(sorted_scores[0])
        s2 = float(sorted_scores[1])
        s3 = float(sorted_scores[2]) if len(sorted_scores) > 2 else s2
        s5 = float(sorted_scores[4]) if len(sorted_scores) >= 5 else s3

        gap_1_2 = s1 - s2
        gap_1_5 = s1 - s5
        score_mean = float(np.mean(sorted_scores))
        score_std = float(np.std(sorted_scores))
        composite_signal = s1 * gap_1_2

        hit_1 = evaluate_hit(top_passage, answers)

        results.append({
            "query": query,
            "top_1_score": round(s1, 4),
            "gap_1_2": round(gap_1_2, 4),
            "gap_1_5": round(gap_1_5, 4),
            "score_std": round(score_std, 4),
            "composite_signal": round(composite_signal, 4),
            "hit_top1": hit_1
        })

    df = pd.DataFrame(results)
    print("\n=== Summary Statistics Across 1,000 Queries ===")
    print(f"Overall Hit@1 Accuracy: {df['hit_top1'].mean() * 100:.2f}%")
    
    print("\n=== Signal Comparison: Hit=True vs Hit=False ===")
    grouped = df.groupby("hit_top1")[["top_1_score", "gap_1_2", "gap_1_5", "score_std", "composite_signal"]].mean()
    print(grouped.round(4).to_string())

    y_true = df["hit_top1"].astype(int).values
    print("\n=== Signal Predictiveness Evaluation (PR-AUC & ROC-AUC) ===")
    print(f"PR-AUC (Top-1 Score):       {calculate_pr_auc(y_true, df['top_1_score'].values):.4f} | ROC-AUC: {calculate_roc_auc(y_true, df['top_1_score'].values):.4f}")
    print(f"PR-AUC (Gap 1->2):         {calculate_pr_auc(y_true, df['gap_1_2'].values):.4f} | ROC-AUC: {calculate_roc_auc(y_true, df['gap_1_2'].values):.4f}")
    print(f"PR-AUC (Gap 1->5):         {calculate_pr_auc(y_true, df['gap_1_5'].values):.4f} | ROC-AUC: {calculate_roc_auc(y_true, df['gap_1_5'].values):.4f}")
    print(f"PR-AUC (Score Std):        {calculate_pr_auc(y_true, df['score_std'].values):.4f} | ROC-AUC: {calculate_roc_auc(y_true, df['score_std'].values):.4f}")
    print(f"PR-AUC (Composite S1*Gap): {calculate_pr_auc(y_true, df['composite_signal'].values):.4f} | ROC-AUC: {calculate_roc_auc(y_true, df['composite_signal'].values):.4f}")

    df.to_csv("data/true_popqa_signals_1k.csv", index=False)
    print("\nSaved signal results to data/true_popqa_signals_1k.csv")

if __name__ == "__main__":
    main()
