from typing import List, Dict
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def _paper_text(paper: Dict) -> str:
    """Combine title + abstract into one string for vectorization.
    Title is weighted by repeating it — cheap way to bump its importance
    without a fancier weighting scheme."""
    title = paper.get("title", "")
    abstract = paper.get("abstract", "")
    return f"{title} {title} {abstract}"


def rank_by_query(papers: List[Dict], query: str) -> List[Dict]:
    """Re-rank a list of papers by TF-IDF cosine similarity to the query text.
    arXiv's own ordering is relevance-ish but noisy; this sharpens it using
    the same technique the recommendation engine uses, so results feel consistent."""
    if not papers:
        return papers

    corpus = [_paper_text(p) for p in papers]
    corpus.append(query)  # query goes in as the last "document"

    try:
        vectorizer = TfidfVectorizer(stop_words="english")
        tfidf_matrix = vectorizer.fit_transform(corpus)
    except ValueError:
        # Happens when everything left after removing stopwords is empty —
        # e.g. a short/common query ("a", "is") combined with papers that
        # have sparse abstracts (CrossRef often has none). There's nothing
        # meaningful to rank on, so just return papers unranked with score 0
        # instead of crashing the whole search.
        return [{**p, "relevance_score": 0.0} for p in papers]

    query_vec = tfidf_matrix[-1]
    paper_vecs = tfidf_matrix[:-1]

    scores = cosine_similarity(query_vec, paper_vecs).flatten()

    scored_papers = list(zip(papers, scores))
    scored_papers.sort(key=lambda x: x[1], reverse=True)

    ranked = []
    for paper, score in scored_papers:
        paper_with_score = {**paper, "relevance_score": round(float(score), 4)}
        ranked.append(paper_with_score)

    return ranked


def find_similar(target: Dict, candidates: List[Dict], top_k: int = 5) -> List[Dict]:
    """Given one paper (target) and a pool of candidate papers, return the
    top_k most similar candidates by TF-IDF cosine similarity. Used for
    'related papers' / content-based recommendations."""
    if not candidates:
        return []

    corpus = [_paper_text(target)] + [_paper_text(c) for c in candidates]

    try:
        vectorizer = TfidfVectorizer(stop_words="english")
        tfidf_matrix = vectorizer.fit_transform(corpus)
    except ValueError:
        # same empty-vocabulary edge case as rank_by_query — bail out cleanly
        return [{**c, "similarity_score": 0.0} for c in candidates[:top_k]]

    target_vec = tfidf_matrix[0]
    candidate_vecs = tfidf_matrix[1:]

    scores = cosine_similarity(target_vec, candidate_vecs).flatten()

    scored = list(zip(candidates, scores))
    # exclude the paper itself if it shows up in candidates (same id)
    scored = [
        (c, s) for c, s in scored
        if c.get("id") != target.get("id")
    ]
    scored.sort(key=lambda x: x[1], reverse=True)

    results = []
    for paper, score in scored[:top_k]:
        results.append({**paper, "similarity_score": round(float(score), 4)})
    return results