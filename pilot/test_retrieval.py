import os
import torch
from transformers import AutoTokenizer, AutoModel

def main():
    print("=== Contriever Retrieval Inspection ===")
    
    # Path to locally cloned model weights
    local_model_path = "./models/contriever"
    
    if os.path.exists(local_model_path):
        model_name = local_model_path
        print(f"Loading local model from: {model_name}...")
    else:
        model_name = "facebook/contriever"
        print(f"Local path not found, attempting remote fetch: {model_name}...")
    
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModel.from_pretrained(model_name)
    
    if torch.cuda.is_available():
        model = model.cuda()
        print("Model successfully loaded onto GPU!")
    else:
        print("Running on CPU.")

    # Sample Query & Passages from PopQA
    query = "What is George Rankin's occupation?"
    passages = [
        "George Rankin was an Australian politician and military officer who served as a Senator.",
        "George Rankin was a professional baseball player born in 1911.",
        "The Rankin family was prominent in 20th-century Australian political history."
    ]

    # Compute Embeddings
    inputs = tokenizer([query] + passages, padding=True, truncation=True, return_tensors="pt")
    if torch.cuda.is_available():
        inputs = {k: v.cuda() for k, v in inputs.items()}

    with torch.no_grad():
        outputs = model(**inputs)
        token_embeddings = outputs[0]
        mask = inputs['attention_mask'].unsqueeze(-1).expand(token_embeddings.size()).float()
        sum_embeddings = torch.sum(token_embeddings * mask, 1)
        sum_mask = torch.clamp(mask.sum(1), min=1e-9)
        embeddings = sum_embeddings / sum_mask

    query_emb = embeddings[0:1]
    passage_embs = embeddings[1:]

    # Calculate Cosine Similarity Scores
    scores = torch.matmul(query_emb, passage_embs.T).squeeze(0).cpu().tolist()

    print("\n=== Retrieval Output & Scores ===")
    print(f"Query: {query}\n")
    
    ranked_results = sorted(zip(scores, passages), key=lambda x: x[0], reverse=True)
    
    for rank, (score, passage) in enumerate(ranked_results, 1):
        print(f"Rank {rank} | Cosine Score: {score:.4f} | Text: {passage}")

if __name__ == "__main__":
    main()
