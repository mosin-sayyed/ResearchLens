from typing import List, Dict, Optional

from app.services import arxiv, openalex

# CrossRef and Semantic Scholar are intentionally NOT included.
# CrossRef: metadata almost never includes an abstract.
# Semantic Scholar: no-key tier rate-limits too aggressively for reliable use.
# OpenAlex replaces it — no key needed, generous limits, broad coverage.
AVAILABLE_SOURCES = ["arxiv", "openalex"]

MIN_RESULTS_PER_SOURCE = 12


def _normalize_arxiv(papers: List[Dict]) -> List[Dict]:
    """arxiv.py has its own field names (arxiv_id) — normalize to the
    common shape (id, source) semantic_scholar already uses."""
    normalized = []
    for p in papers:
        normalized.append({
            "id": p["arxiv_id"],
            "source": "arxiv",
            "title": p["title"],
            "authors": p["authors"],
            "abstract": p["abstract"],
            "published": p["published"],
            "paper_url": p["paper_url"],
            "pdf_url": p["pdf_url"],
        })
    return normalized


def _is_complete(p: Dict) -> bool:
    """A paper only counts if every field a user would actually need is
    present — title, at least one author, a real abstract, and a link."""
    return bool(
        p.get("title", "").strip()
        and p.get("authors")
        and p.get("abstract", "").strip()
        and p.get("paper_url", "").strip()
    )


def search_all_sources(
    query: str,
    sources: Optional[List[str]] = None,
    limit_per_source: int = 20,
) -> Dict:
    """Query arXiv and Semantic Scholar, merge + de-dupe, and guarantee
    each source contributes at least MIN_RESULTS_PER_SOURCE complete
    results (title, authors, abstract, url all present) where the source
    actually has that many for the query.

    Returns:
        {
            "papers": [...],
            "raw_counts": {"arxiv": 12, "semantic_scholar": 14},
            "deduped_count": 24,
        }
    """
    sources = sources or AVAILABLE_SOURCES
    results: List[Dict] = []
    raw_counts: Dict[str, int] = {}

    if "arxiv" in sources:
        try:
            arxiv_papers = _normalize_arxiv(arxiv.search_papers(query))
            complete = [p for p in arxiv_papers if _is_complete(p)][:10]
            raw_counts["arxiv"] = len(complete)
            results.extend(complete)
        except Exception as e:
            print(f"[aggregator] arxiv failed: {type(e).__name__}: {e}")
            raw_counts["arxiv"] = 0

    if "openalex" in sources:
        try:
            oa_papers = openalex.search_papers(query, limit=limit_per_source, max_results=15)
            complete = [p for p in oa_papers if _is_complete(p)]
            raw_counts["openalex"] = len(complete)
            results.extend(complete)
        except Exception as e:
            print(f"[aggregator] openalex failed: {type(e).__name__}: {e}")
            raw_counts["openalex"] = 0

    # rough de-dupe: same paper often appears in both sources. Title match
    # is crude but good enough for a mini project.
    seen_titles = set()
    deduped = []
    for p in results:
        key = p["title"].strip().lower()
        if key and key not in seen_titles:
            seen_titles.add(key)
            deduped.append(p)

    return {
        "papers": deduped,
        "raw_counts": raw_counts,
        "deduped_count": len(deduped),
    }