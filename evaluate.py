"""Compares semantic matching with a TF-IDF baseline. Usage: python evaluate.py [labels.csv]"""
import sys

import numpy as np
import pandas as pd
from sklearn.metrics import ndcg_score

from app.matcher import job_text, method, similarities

labels = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else "data/demo_labels.csv")
jobs = pd.read_csv("data/jobs.csv").set_index("title")


def evaluate(tfidf):
    precision, ndcg = [], []
    for cv, group in labels.groupby("cv_text"):
        texts = [job_text({"title": t, **jobs.loc[t]}) for t in group.job_title]
        scores = np.array(similarities(cv, texts, tfidf=tfidf))
        top = np.argsort(-scores)[:5]
        precision.append((group.relevance.to_numpy()[top] > 0).mean())
        ndcg.append(ndcg_score([group.relevance], [scores], k=5))
    return np.mean(precision), np.mean(ndcg)


for name, tfidf in [("TF-IDF baseline", True), (method(), False)]:
    p, n = evaluate(tfidf)
    print(f"{name:28s} Precision@5={p:.3f}  NDCG@5={n:.3f}")
