from typing import List, Optional
from pydantic import BaseModel


class RecommendedPaper(BaseModel):
    id: str
    source: str
    title: str
    authors: List[str]
    abstract: str
    published: Optional[str] = ""
    paper_url: str
    pdf_url: Optional[str] = None
    score: float
    matched_terms: List[str] = []


class RecommendationsResponse(BaseModel):
    saved_count: int
    recent_queries: List[str]
    keywords: List[str]
    results: List[RecommendedPaper]