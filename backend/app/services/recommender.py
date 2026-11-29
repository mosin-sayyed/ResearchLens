"""
Personalised recommendations from a user's saved papers and recent searches,
using the same TF-IDF + cosine similarity approach as the search ranking.

How it works:
  1. Build a "profile" from the user's saved papers (title + abstract) and
     their recent search queries.
  2. Pull the strongest TF-IDF keywords out of the saved papers and use them
     (plus the recent queries) as fresh searches, which gives a pool of
     candidate papers.
  3. Drop anything the user already saved.
  4. Score every candidate by cosine similarity to the profile (the average of
     all profile document vectors) and return the best ones, along with the
     words they have in common with the profile.

Because step 2 needs live searches (slow), finished results are cached for a
few minutes. The cache key is the user's saved papers + recent searches, so it
refreshes by itself as soon as either one changes.
"""

import threading
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, List, Optional, Tuple

import numpy as np
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.services.aggregator import search_all_sources

MAX_KEYWORDS = 6          # keywords shown to the user
QUERY_KEYWORDS = 4        # keywords combined into the search query
MAX_RECENT_QUERIES = 2    # recent searches re-used as candidate searches
DEFAULT_TOP_N = 10
CACHE_TTL_SECONDS = 600   # how long a finished recommendation list is reused

# letters only, 2+ characters: ignores numbers and symbols
TOKEN_PATTERN = r"(?u)\b[a-zA-Z][a-zA-Z]+\b"

# words that appear in almost every abstract but say nothing about the topic
FILLER_WORDS = {
    "using", "used", "use", "based", "paper", "papers", "study", "studies",
    "approach", "approaches", "method", "methods", "result", "results",
    "propose", "proposed", "present", "presented", "show", "shows", "shown",
    "new", "novel", "work", "research", "article", "review", "analysis",
    "problem", "problems", "different", "various", "important", "significant",
}
STOP_WORDS = list(ENGLISH_STOP_WORDS | FILLER_WORDS)


# ---------- small in-memory cache ----------

_cache: Dict[tuple, Tuple[float, Dict]] = {}
_locks: Dict[tuple, threading.Lock] = {}
_registry_lock = threading.Lock()


def _lock_for(key: tuple) -> threading.Lock:
    """One lock per cache key: if the same request arrives twice at once (React
    does this in development), the second waits and then reuses the first's result."""
    with _registry_lock:
        if len(_locks) > 500:
            for k in [k for k, lock in _locks.items() if not lock.locked()]:
                del _locks[k]
        lock = _locks.get(key)
        if lock is None:
            lock = _locks[key] = threading.Lock()
        return lock


def _store(key: tuple, outcome: Dict) -> None:
    now = time.time()
    for k in [k for k, (ts, _) in _cache.items() if now - ts >= CACHE_TTL_SECONDS]:
        del _cache[k]
    _cache[key] = (now, outcome)


def _signature(saved_papers: List[Dict], recent_queries: List[str], top_n: int) -> tuple:
    return (
        tuple(sorted(p["id"] for p in saved_papers)),
        tuple(q.strip().lower() for q in recent_queries),
        top_n,
    )


# ---------- text helpers ----------

def _paper_text(paper: Dict) -> str:
    title = paper.get("title", "")
    return f"{title} {title} {paper.get('abstract', '')}"


def extract_keywords(texts: List[str], n: int = MAX_KEYWORDS) -> List[str]:
    """Top-n terms by summed TF-IDF weight across the given texts."""
    if not texts:
        return []
    try:
        vectorizer = TfidfVectorizer(
            stop_words=STOP_WORDS, sublinear_tf=True, token_pattern=TOKEN_PATTERN
        )
        matrix = vectorizer.fit_transform(texts)
    except ValueError:  # nothing usable left after removing stop words
        return []

    scores = np.asarray(matrix.sum(axis=0)).ravel()
    terms = vectorizer.get_feature_names_out()
    top = scores.argsort()[::-1][:n]
    return [str(terms[i]) for i in top if scores[i] > 0]


def _fetch_candidates(jobs: List[Tuple[str, Optional[List[str]]]]) -> List[Dict]:
    """Run the searches in parallel and merge the results (de-duplicated by title).
    Each job is (query, sources); sources=None means every source."""
    if not jobs:
        return []

    def run(job: Tuple[str, Optional[List[str]]]) -> List[Dict]:
        query, sources = job
        try:
            return search_all_sources(query, sources=sources)["papers"]
        except Exception as e:
            print(f"[recommender] search failed for {query!r}: {type(e).__name__}: {e}")
            return []

    with ThreadPoolExecutor(max_workers=len(jobs)) as pool:
        batches = list(pool.map(run, jobs))

    merged, seen = [], set()
    for batch in batches:
        for paper in batch:
            key = paper["title"].strip().lower()
            if key and key not in seen:
                seen.add(key)
                merged.append(paper)
    return merged


# ---------- the recommender ----------

def _compute(saved_papers: List[Dict], recent_queries: List[str], top_n: int) -> Dict:
    saved_texts = [_paper_text(p) for p in saved_papers]
    profile_docs = saved_texts + list(recent_queries)

    empty = {"keywords": [], "queries": [], "results": []}
    if not profile_docs:
        return empty

    keywords = extract_keywords(saved_texts)

    queries: List[str] = []
    if keywords:
        queries.append(" ".join(keywords[:QUERY_KEYWORDS]))
    for q in recent_queries[:MAX_RECENT_QUERIES]:
        if q.strip().lower() not in {x.lower() for x in queries}:
            queries.append(q)

    # arXiv asks clients to send only about one request every few seconds, and it
    # is the slowest source, so just the first query goes to arXiv. The rest use
    # OpenAlex only.
    jobs = [(q, None if i == 0 else ["openalex"]) for i, q in enumerate(queries)]
    candidates = _fetch_candidates(jobs)

    saved_ids = {p["id"] for p in saved_papers}
    saved_titles = {p["title"].strip().lower() for p in saved_papers}
    candidates = [
        c for c in candidates
        if c["id"] not in saved_ids and c["title"].strip().lower() not in saved_titles
    ]
    if not candidates:
        return {"keywords": keywords, "queries": queries, "results": []}

    corpus = profile_docs + [_paper_text(c) for c in candidates]
    try:
        vectorizer = TfidfVectorizer(
            stop_words=STOP_WORDS, sublinear_tf=True, token_pattern=TOKEN_PATTERN
        )
        matrix = vectorizer.fit_transform(corpus)
    except ValueError:
        return {"keywords": keywords, "queries": queries, "results": []}

    n_profile = len(profile_docs)
    profile = np.asarray(matrix[:n_profile].mean(axis=0))   # shape (1, vocabulary)
    candidate_matrix = matrix[n_profile:]

    scores = cosine_similarity(profile, candidate_matrix).ravel()
    terms = vectorizer.get_feature_names_out()

    results = []
    for idx in scores.argsort()[::-1][:top_n]:
        overlap = candidate_matrix[idx].toarray().ravel() * profile.ravel()
        shared = [str(terms[i]) for i in overlap.argsort()[::-1][:3] if overlap[i] > 0]
        results.append({
            **candidates[idx],
            "score": round(float(scores[idx]), 4),
            "matched_terms": shared,
        })

    return {"keywords": keywords, "queries": queries, "results": results}


def recommend(
    saved_papers: List[Dict],
    recent_queries: List[str],
    top_n: int = DEFAULT_TOP_N,
    use_cache: bool = True,
) -> Dict:
    """saved_papers: dicts with id, title, abstract. recent_queries: newest first.
    Returns {"keywords": [...], "queries": [...], "results": [...]}.
    use_cache=False forces a fresh computation (the Refresh button)."""
    key = _signature(saved_papers, recent_queries, top_n)

    with _lock_for(key):
        if use_cache:
            hit = _cache.get(key)
            if hit and time.time() - hit[0] < CACHE_TTL_SECONDS:
                return hit[1]

        outcome = _compute(saved_papers, recent_queries, top_n)

        # don't remember empty answers: they usually mean the sources failed
        if outcome["results"]:
            _store(key, outcome)
        return outcome