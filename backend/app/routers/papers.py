from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query, Depends, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.services.aggregator import search_all_sources, AVAILABLE_SOURCES
from app.services.similarity import rank_by_query, find_similar
from app.services.recommender import recommend
from app.schemas.paper import SearchResponse, RecommendRequest
from app.schemas.saved_paper import SavePaperRequest, SavedPaperOut
from app.schemas.recommendation import RecommendationsResponse
from app.database import get_db
from app.models.saved_paper import SavedPaper
from app.models.search_history import SearchHistory
from app.models.user import User
from app.routers.auth import get_current_user
from app.core.optional_auth import get_optional_user

router = APIRouter(prefix="/papers", tags=["papers"])


@router.get("/search", response_model=SearchResponse)
def search(
    q: str = Query(..., min_length=1, description="Search keywords"),
    sources: Optional[List[str]] = Query(
        None,
        description=f"Subset of sources to query. Options: {AVAILABLE_SOURCES}. Omit to search all.",
    ),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    """Search arXiv + OpenAlex, merge + de-dupe, then re-rank by TF-IDF
    relevance to the query. If the caller is logged in, the search is
    remembered so it can feed their recommendations."""
    result = search_all_sources(q, sources=sources)
    papers = result["papers"]

    if not papers:
        raise HTTPException(status_code=502, detail="No complete results from either source — try a different query.")

    if current_user is not None:
        try:
            db.add(SearchHistory(user_id=current_user.id, query_text=q.strip()[:300]))
            db.commit()
        except Exception:
            db.rollback()  # never let history logging break a search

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
    across all sources, then rank candidates by similarity to the top hit."""
    candidates = search_all_sources(payload.query)["papers"]

    if not candidates:
        return {"query": payload.query, "results": []}

    anchor = candidates[0]
    similar = find_similar(anchor, candidates[1:], top_k=payload.top_k)

    return {
        "anchor_paper": anchor,
        "results": similar,
    }


@router.get("/recommendations", response_model=RecommendationsResponse)
def get_recommendations(
    refresh: bool = Query(False, description="Skip the cache and recompute"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Papers the user might like, based on what they saved and searched for."""
    saved_rows = (
        db.query(SavedPaper)
        .filter(SavedPaper.user_id == current_user.id)
        .order_by(SavedPaper.saved_at.desc(), SavedPaper.id.desc())
        .limit(20)
        .all()
    )
    saved = [
        {"id": r.external_id, "title": r.title, "abstract": r.abstract}
        for r in saved_rows
    ]

    history_rows = (
        db.query(SearchHistory.query_text)
        .filter(SearchHistory.user_id == current_user.id)
        .order_by(SearchHistory.created_at.desc(), SearchHistory.id.desc())
        .limit(30)
        .all()
    )
    recent, seen = [], set()
    for (text,) in history_rows:
        key = text.strip().lower()
        if key and key not in seen:
            seen.add(key)
            recent.append(text)
        if len(recent) >= 5:
            break

    outcome = recommend(saved, recent, use_cache=not refresh)
    return {
        "saved_count": len(saved),
        "recent_queries": recent,
        "keywords": outcome["keywords"],
        "results": outcome["results"],
    }


@router.post("/save", response_model=SavedPaperOut, status_code=status.HTTP_201_CREATED)
def save_paper(
    payload: SavePaperRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Save a paper to the logged-in user's list. Requires a valid token."""
    existing = (
        db.query(SavedPaper)
        .filter(SavedPaper.user_id == current_user.id, SavedPaper.external_id == payload.id)
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="You've already saved this paper.")

    saved = SavedPaper(
        user_id=current_user.id,
        external_id=payload.id,
        source=payload.source,
        title=payload.title,
        authors=payload.authors,
        abstract=payload.abstract,
        published=payload.published,
        paper_url=payload.paper_url,
        pdf_url=payload.pdf_url,
    )
    db.add(saved)
    try:
        db.commit()
    except IntegrityError as e:
        db.rollback()
        print("[save_paper] IntegrityError:", repr(e.orig))
        raise HTTPException(status_code=400, detail=f"Database rejected this save: {e.orig}")
    db.refresh(saved)
    return saved


@router.get("/saved", response_model=List[SavedPaperOut])
def list_saved_papers(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List everything the logged-in user has saved, most recent first."""
    return (
        db.query(SavedPaper)
        .filter(SavedPaper.user_id == current_user.id)
        .order_by(SavedPaper.saved_at.desc())
        .all()
    )


@router.delete("/saved/{saved_id}", status_code=status.HTTP_204_NO_CONTENT)
def unsave_paper(
    saved_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Remove a paper from the logged-in user's saved list."""
    saved = (
        db.query(SavedPaper)
        .filter(SavedPaper.id == saved_id, SavedPaper.user_id == current_user.id)
        .first()
    )
    if not saved:
        raise HTTPException(status_code=404, detail="Saved paper not found.")

    db.delete(saved)
    db.commit()