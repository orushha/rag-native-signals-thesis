import os
import torch
import pandas as pd
import numpy as np
from transformers import AutoTokenizer, AutoModel, AutoModelForSequenceClassification

def load_contriever():
    local_path = "./models/contriever-msmarco"
    if os.path.exists(os.path.join(local_path, "pytorch_model.bin")):
        model_name = local_path
    else:
        model_name = "facebook/contriever-msmarco"

    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModel.from_pretrained(model_name)
    if torch.cuda.is_available():
        model = model.cuda()
    return tokenizer, model

def load_reranker():
    local_path = "./models/bge-reranker-base"
    if os.path.exists(os.path.join(local_path, "pytorch_model.bin")):
        model_name = local_path
    else:
        model_name = "BAAI/bge-reranker-base"

    print(f"Loading Reranker model from: {model_name}...")
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSequenceClassification.from_pretrained(model_name)
    if torch.cuda.is_available():
        model = model.cuda()
    model.eval()
    return tokenizer, model

def compute_mean_pooled_embeddings(texts, tokenizer, model, batch_size=64):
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
    passage_lower = str(passage_text).lower()
    for ans in possible_answers:
        if isinstance(ans, str) and len(ans) > 0 and ans.lower() in passage_lower:
            return True
    return False

def generate_entity_passages(df_sample):
    passages = []
    for _, row in df_sample.iterrows():
        subj, prop, obj = str(row['subj']), str(row['prop']), str(row['obj'])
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
    print("=== Stage 2: Cross-Encoder Neural Reranking Evaluation ===")
    c_tok, c_model = load_contriever()
    r_tok, r_model = load_reranker()

    dataset_path = "data/popqa_longtail_w_gs.jsonl"
    popqa_df = pd.read_csv(dataset_path, sep="\t")
    num_samples = len(popqa_df)

    print("Generating candidate passage corpus...")
    candidate_corpus = generate_entity_passages(popqa_df)

    print("Pre-computing corpus embeddings...")
    corpus_embs = compute_mean_pooled_embeddings(candidate_corpus, c_tok, c_model, batch_size=64)
    
    queries = popqa_df['question'].tolist()
    print("Pre-computing query embeddings...")
    query_embs = compute_mean_pooled_embeddings(queries, c_tok, c_model, batch_size=64)

    if torch.cuda.is_available():
        corpus_embs = corpus_embs.cuda()
        query_embs = query_embs.cuda()

    hit_1_list, hit_5_list, mrr_list = [], [], []

    print("Executing Top-10 Retrieval + Cross-Encoder Reranking...")
    for idx in range(num_samples):
        query = queries[idx]
        q_emb = query_embs[idx : idx + 1]
        scores = torch.matmul(q_emb, corpus_embs.T).squeeze(0)
        
        # Initial Top-10 candidates from Contriever
        top_10_indices = torch.topk(scores, k=10).indices.cpu().numpy()
        top_10_passages = [candidate_corpus[i] for i in top_10_indices]
        
        # Cross-Encoder Reranking
        pairs = [[query, p] for p in top_10_passages]
        inputs = r_tok(pairs, padding=True, truncation=True, max_length=512, return_tensors="pt")
        if torch.cuda.is_available():
            inputs = {k: v.cuda() for k, v in inputs.items()}
            
        with torch.no_grad():
            rerank_scores = r_model(**inputs).logits.squeeze(-1).cpu().numpy()
            
        # Re-sort Top-10 according to Cross-Encoder logits
        reranked_order = np.argsort(rerank_scores)[::-1]
        reranked_passages = [top_10_passages[i] for i in reranked_order]
        
        # Ground truth match check
        row = popqa_df.iloc[idx]
        possible_answers = eval(row['possible_answers']) if isinstance(row['possible_answers'], str) else row['possible_answers']
        
        rank_matches = [evaluate_hit(p, possible_answers) for p in reranked_passages]

        hit_1_list.append(rank_matches[0])
        hit_5_list.append(any(rank_matches[:5]))
        
        if True in rank_matches:
            first_hit = rank_matches.index(True) + 1
            mrr_list.append(1.0 / first_hit)
        else:
            mrr_list.append(0.0)

        if (idx + 1) % 2000 == 0 or (idx + 1) == num_samples:
            print(f"Processed {idx + 1}/{num_samples} queries...")

    print("\n" + "="*60)
    print("        STAGE 2: POST-RERANKING EVALUATION METRICS       ")
    print("="*60)
    print(f"Total Queries Evaluated   : {num_samples}")
    print(f"Reranked Hit@1 Accuracy   : {np.mean(hit_1_list)*100:.2f}% (Baseline: 91.27%)")
    print(f"Reranked Hit@5 Accuracy   : {np.mean(hit_5_list)*100:.2f}% (Baseline: 99.09%)")
    print(f"Reranked MRR              : {np.mean(mrr_list):.4f} (Baseline: 0.9481)")
    print("="*60)

if __name__ == "__main__":
    main()
