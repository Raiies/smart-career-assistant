"""Semantic similarity, weighted scoring, explanations and learning roadmap."""
import os
from functools import lru_cache

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .skills import SKILLS, extract_skills

MODEL_NAME = "all-MiniLM-L6-v2"
WEIGHTS = {"skills": 0.45, "semantic": 0.30, "experience": 0.15, "education": 0.10}
LEVEL_NAMES = {0: "none stated", 1: "diploma", 2: "bachelor's", 3: "master's", 4: "PhD"}


@lru_cache(maxsize=1)
def _model():
    """Returns the embedding model, or None so we fall back to TF-IDF."""
    if os.getenv("SCA_USE_TFIDF") == "1":
        return None
    try:
        from sentence_transformers import SentenceTransformer
        return SentenceTransformer(MODEL_NAME)
    except Exception as exc:
        print(f"Embedding model unavailable, using TF-IDF keyword matching: {exc}")
        return None


def method() -> str:
    return "Sentence embeddings" if _model() else "TF-IDF (keyword fallback)"


def similarities(profile_text: str, job_texts: list[str], tfidf: bool = False) -> list[float]:
    model = None if tfidf else _model()
    if model:
        # The model truncates long input, so average the similarity of CV chunks.
        words = profile_text.split()
        chunks = [" ".join(words[i:i + 150]) for i in range(0, len(words), 150)] or [""]
        vectors = model.encode(chunks, normalize_embeddings=True).mean(axis=0, keepdims=True)
        others = model.encode(job_texts, normalize_embeddings=True)
    else:
        matrix = TfidfVectorizer(stop_words="english").fit_transform([profile_text] + job_texts)
        vectors, others = matrix[0], matrix[1:]
    return [float(max(0.0, min(1.0, s))) for s in cosine_similarity(vectors, others)[0]]


def job_text(job: dict) -> str:
    return f"{job['title']}. {job['description']} Skills: {job['skills']}"


def rank_jobs(profile: dict, jobs: list[dict], learned: list[str] | None = None) -> list[dict]:
    if not jobs:
        return []
    have = set(profile["skills"]) | set(learned or [])
    semantic = similarities(profile["text"], [job_text(j) for j in jobs])
    results = []
    for job, sim in zip(jobs, semantic):
        required = extract_skills(job["skills"])
        matched = [s for s in required if s in have]
        missing = [s for s in required if s not in have]
        need_years, need_level = float(job["min_years"]), int(job["education_level"])
        parts = {
            "skills": len(matched) / len(required) if required else 0.0,
            "semantic": sim,
            "experience": 1.0 if need_years <= 0 else min(1.0, profile["years_experience"] / need_years),
            "education": 1.0 if need_level <= 0 else min(1.0, profile["education_level"] / need_level),
        }
        strengths, weaknesses = [], []
        if matched:
            strengths.append(f"You have {len(matched)} of {len(required)} required skills: {', '.join(matched)}.")
        if missing:
            weaknesses.append(f"Missing skills: {', '.join(missing)}.")
        (strengths if parts["experience"] == 1 else weaknesses).append(
            f"Experience: {profile['years_experience']} years, {need_years:g} required.")
        (strengths if parts["education"] == 1 else weaknesses).append(
            f"Education: {LEVEL_NAMES[profile['education_level']]}, {LEVEL_NAMES[need_level]} required.")
        results.append({
            **job,
            "score": round(100 * sum(WEIGHTS[k] * v for k, v in parts.items()), 1),
            "breakdown": {k: round(100 * v, 1) for k, v in parts.items()},
            "matched": matched, "missing": missing,
            "strengths": strengths, "weaknesses": weaknesses,
        })
    return sorted(results, key=lambda r: r["score"], reverse=True)


def roadmap(missing: list[str]) -> list[dict]:
    return [{"step": i, "skill": s, "category": SKILLS[s][0], "resource": SKILLS[s][2], "project": SKILLS[s][3]}
            for i, s in enumerate(missing, 1)]
