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

def main():
    print("=== Scaled Experiment: 1,000 Queries & Expanded Corpus ===")
    tokenizer, model = load_msmarco_contriever()

    dataset_path = "data/popqa_longtail_w_gs.jsonl"
    if not os.path.exists(dataset_path):
        print(f"Error: {dataset_path} not found.")
        return

    popqa_df = pd.read_csv(dataset_path, sep="\t")
    print(f"Successfully loaded {len(popqa_df)} total PopQA queries.")

    # Expanded candidate corpus (diverse entities + background facts)
    candidate_corpus = [
        "George Rankin was an Australian politician and military officer who served as a Senator for Victoria.",
        "George Rankin (1888–1957) was a high-ranking officer in the Australian Imperial Force during WWI and WWII.",
        "George Rankin was an American professional baseball player born in 1911 in Philadelphia.",
        "The Rankin family held significant landholdings and political influence throughout 20th-century Australia.",
        "John Mayne was an Australian merchant, politician, and philanthropist who founded the Mayne Chair at the University of Queensland.",
        "Henry Feilden was a British army officer, politician, and ornithologist who served as MP for Blackburn.",
        "Kathy Saltzman is an American politician who served as a member of the Minnesota Senate.",
        "Eleanor Davis is an American cartoonist, illustrator, and graphic novelist based in Athens, Georgia.",
        "The Parliament of Australia is the supreme legislative body of the Commonwealth of Australia.",
        "Victoria is a state in southeastern Australia, containing the city of Melbourne.",
        "Baseball is a bat-and-ball sport played between two teams of nine players each.",
        "Philadelphia is the largest city in the Commonwealth of Pennsylvania in the United States.",
        "The University of Queensland is a public research university located in Brisbane, Australia.",
        "Blackburn is a industrial town in Lancashire, England, located north of the West Pennine Moors.",
        "The Minnesota Senate is the upper house of the Minnesota Legislature.",
        "Graphic novels are sequential art books that tell a continuous story using comic format.",
        "Albert Einstein was a German-born theoretical physicist who developed the theory of relativity.",
        "The Eiffel Tower is a wrought-iron lattice tower on the Champ de Mars in Paris, France.",
        "Photosynthesis is a biological process used by plants to convert light energy into chemical energy.",
        "The Great Wall of China is a series of fortifications built across the historical northern borders of ancient Chinese states."
    ]

    print(f"Pre-computing embeddings for {len(candidate_corpus)} candidate corpus passages...")
    corpus_embs = compute_mean_pooled_embeddings(candidate_corpus, tokenizer, model)
    if torch.cuda.is_available():
        corpus_embs = corpus_embs.cuda()

    results = []
    num_samples = min(1000, len(popqa_df))
    print(f"Processing batch of {num_samples} queries...")

    for idx in range(num_samples):
        row = popqa_df.iloc[idx]
        query = row['question']
        
        raw_ans = row['possible_answers']
        try:
            answers = json.loads(raw_ans) if isinstance(raw_ans, str) else [str(raw_ans)]
        except Exception:
            answers = [str(raw_ans)]

        # Compute query embedding
        query_emb = compute_mean_pooled_embeddings([query], tokenizer, model)
        if torch.cuda.is_available():
            query_emb = query_emb.cuda()

        # Dot-product similarity scores
        scores = torch.matmul(query_emb, corpus_embs.T).squeeze(0).cpu().numpy()

        ranked_indices = np.argsort(scores)[::-1]
        sorted_scores = scores[ranked_indices]
        top_passage = candidate_corpus[ranked_indices[0]]

        s1 = float(sorted_scores[0])
        s2 = float(sorted_scores[1])
        s3 = float(sorted_scores[2])
        s5 = float(sorted_scores[4]) if len(sorted_scores) >= 5 else s3

        gap_1_2 = s1 - s2
        gap_1_5 = s1 - s5
        score_mean = float(np.mean(sorted_scores))
        score_std = float(np.std(sorted_scores))
        
        # Composite Signal Formulation: Score Margin Product
        composite_signal = s1 * gap_1_2

        hit_1 = evaluate_hit(top_passage, answers)

        results.append({
            "query_id": row['id'],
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
    print("\n=== Signal Predictiveness Evaluation (1,000 Sample Batch) ===")
    print(f"PR-AUC (Top-1 Score):       {calculate_pr_auc(y_true, df['top_1_score'].values):.4f} | ROC-AUC: {calculate_roc_auc(y_true, df['top_1_score'].values):.4f}")
    print(f"PR-AUC (Gap 1->2):         {calculate_pr_auc(y_true, df['gap_1_2'].values):.4f} | ROC-AUC: {calculate_roc_auc(y_true, df['gap_1_2'].values):.4f}")
    print(f"PR-AUC (Gap 1->5):         {calculate_pr_auc(y_true, df['gap_1_5'].values):.4f} | ROC-AUC: {calculate_roc_auc(y_true, df['gap_1_5'].values):.4f}")
    print(f"PR-AUC (Score Std):        {calculate_pr_auc(y_true, df['score_std'].values):.4f} | ROC-AUC: {calculate_roc_auc(y_true, df['score_std'].values):.4f}")
    print(f"PR-AUC (Composite S1*Gap): {calculate_pr_auc(y_true, df['composite_signal'].values):.4f} | ROC-AUC: {calculate_roc_auc(y_true, df['composite_signal'].values):.4f}")

    df.to_csv("data/popqa_signals_1k.csv", index=False)
    print("\nSaved 1,000-query results to data/popqa_signals_1k.csv")

if __name__ == "__main__":
    main()
