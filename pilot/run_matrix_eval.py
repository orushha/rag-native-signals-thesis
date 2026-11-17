import os
import torch
import pandas as pd
import numpy as np
import json
from transformers import AutoModelForSequenceClassification, AutoTokenizer

os.environ['TRANSFORMERS_OFFLINE'] = '1'
os.environ['HF_HUB_OFFLINE'] = '1'

def evaluate_hit(passage_text, possible_answers):
    text_lower = str(passage_text).lower()
    return any(str(ans).lower() in text_lower for ans in possible_answers)

def run_reranker_matrix(model_path):
    print(f"\n=======================================================")
    print(f" RUNNING MATRIX EVALUATION: {model_path}")
    print(f"=======================================================")
    
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Using device: {device}")
    
    tokenizer = AutoTokenizer.from_pretrained(model_path, local_files_only=True)
    model = AutoModelForSequenceClassification.from_pretrained(model_path, local_files_only=True).to(device)
    model.eval()

    matrix = np.zeros((10, 10), dtype=int)
    stable, promotions, demotions, total_eval = 0, 0, 0, 0

    popqa_path = 'data/popqa_longtail_w_gs.jsonl'

    with open(popqa_path, 'r') as f:
        for idx, line in enumerate(f):
            if not line.strip():
                continue
            try:
                data = json.loads(line)
            except Exception:
                continue

            query = data.get('question', data.get('query', ''))
            possible_answers = data.get('possible_answers', [])
            if isinstance(possible_answers, str):
                try:
                    possible_answers = eval(possible_answers)
                except:
                    possible_answers = [possible_answers]
                    
            ctxs = data.get('ctxs', [])[:10]
            if not ctxs:
                continue
                
            initial_hits = [evaluate_hit(c.get('text', ''), possible_answers) for c in ctxs]
            pairs = [[query, c.get('text', '')] for c in ctxs]
            
            inputs = tokenizer(pairs, padding=True, truncation=True, return_tensors='pt', max_length=512).to(device)
            
            with torch.no_grad():
                scores = model(**inputs).logits.squeeze(-1).cpu().numpy()
                
            rerank_order = np.argsort(scores)[::-1]
            reranked_hits = [initial_hits[i] for i in rerank_order]
            
            init_rank = initial_hits.index(True) + 1 if True in initial_hits else 11
            rerank_rank = reranked_hits.index(True) + 1 if True in reranked_hits else 11
            
            if init_rank <= 10 and rerank_rank <= 10:
                matrix[init_rank - 1, rerank_rank - 1] += 1
            
            if init_rank == 1 and rerank_rank == 1:
                stable += 1
            elif init_rank > 1 and rerank_rank == 1:
                promotions += 1
            elif init_rank == 1 and rerank_rank > 1:
                demotions += 1
                
            total_eval += 1
            if (idx + 1) % 2000 == 0:
                print(f"Processed {idx + 1} queries...")

    print(f"\n--- RESULTS: {model_path} ---")
    print(f"Total Queries Evaluated : {total_eval}")
    print(f"Stable Rank 1 Hits      : {stable}")
    print(f"Promotions              : {promotions}")
    print(f"Demotions               : {demotions}")
    
    labels = [f"Rank {i}" for i in range(1, 11)]
    df_matrix = pd.DataFrame(matrix, index=[f"Retriever {l}" for l in labels],
                                     columns=[f"Reranker {l}" for l in labels])
    print("\n10x10 RANK TRANSITION MATRIX:")
    print(df_matrix.to_string())
    
    out_name = os.path.basename(model_path.rstrip('/'))
    df_matrix.to_csv(f'data/{out_name}_10x10_matrix.csv')
    print(f"\nSaved matrix to data/{out_name}_10x10_matrix.csv")
    return df_matrix

if __name__ == '__main__':
    run_reranker_matrix('models/bge-reranker-base')
