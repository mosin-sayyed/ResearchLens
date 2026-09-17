from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query

from app.services.aggregator import search_all_sources, AVAILABLE_SOURCES
from app.services.similarity import rank_by_query, find_similar
from app.schemas.paper import SearchResponse, RecommendRequest

router = APIRouter(prefix="/papers", tags=["papers"])


@router.get("/search", response_model=SearchResponse)
def search(
    q: str = Query(..., min_length=1, description="Search keywords"),
    sources: Optional[List[str]] = Query(
        None,
        description=f"Subset of sources to query. Options: {AVAILABLE_SOURCES}. Omit to search all.",
    ),
):
    """Search arXiv + Semantic Scholar, merge + de-dupe, then re-rank by
    TF-IDF relevance to the query. Every result is guaranteed to have a
    title, authors, abstract, and a link — nothing partial."""
    result = search_all_sources(q, sources=sources)
    papers = result["papers"]

    if not papers:
        raise HTTPException(status_code=502, detail="No complete results from either source — try a different query.")

    ranked = rank_by_query(papers, q)
    return {
        "query": q,
        "count": len(ranked),
        "source_breakdown": result["raw_counts"],
        "results": ranked,
    }


@router.post("/related")
def related(payload: RecommendRequest):
    """Content-based 'related papers': broaden the search around the query
    across all sources, then rank candidates by similarity to the top hit.
    (Later: swap this to rank against a specific saved paper's abstract.)"""
    candidates = search_all_sources(payload.query)["papers"]

    if not candidates:
        return {"query": payload.query, "results": []}

    # Treat the top hit as the "anchor" paper, find what's similar to it
    anchor = candidates[0]
    similar = find_similar(anchor, candidates[1:], top_k=payload.top_k)

    return {
        "anchor_paper": anchor,
        "results": similar,
    }