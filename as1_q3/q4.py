import torch
from transformers import RobertaTokenizer, RobertaModel
from sklearn.metrics.pairwise import cosine_similarity

# CodeBERT encoder for semantic similarity
tokenizer = RobertaTokenizer.from_pretrained("microsoft/codebert-base")
model = RobertaModel.from_pretrained("microsoft/codebert-base")

def compute_semantic_similarity(code1, code2):
    try:
        inputs = tokenizer([code1, code2], padding=True, truncation=True, return_tensors="pt")
        with torch.no_grad():
            outputs = model(**inputs)
        
        # mean pooling for sequence embedding
        embeddings = outputs.last_hidden_state.mean(dim=1)
        sim = cosine_similarity(
            embeddings[0].unsqueeze(0),
            embeddings[1].unsqueeze(0)
        )[0][0]
        return sim
    except Exception:
        return 0.0


import nltk
from nltk.translate.bleu_score import sentence_bleu, SmoothingFunction

nltk.download("punkt")  # tokenizer resource for BLEU

def compute_bleu_similarity(code1, code2):
    try:
        ref_tokens = nltk.word_tokenize(code1)
        cand_tokens = nltk.word_tokenize(code2)
        smoothie = SmoothingFunction().method4
        return sentence_bleu([ref_tokens], cand_tokens, smoothing_function=smoothie)
    except Exception:
        return 0.0


import pandas as pd

# Compute semantic and token-level similarities, then persist
df = pd.read_csv("lab2_dataset_with_metrics.csv")
df["Semantic_Similarity"] = df.apply(lambda row: compute_semantic_similarity(str(row["source_before"]), str(row["source_after"])), axis=1)
df["Token_Similarity"] = df.apply(lambda row: compute_bleu_similarity(str(row["source_before"]), str(row["source_after"])), axis=1)
df.to_csv("lab2_dataset_with_change_magnitude.csv", index=False)

print("✅ Added Semantic_Similarity and Token_Similarity columns!")

