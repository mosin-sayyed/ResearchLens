from pydantic import BaseModel, Field
from typing import Annotated, List, Optional


class Paper(BaseModel):
    id:str
    source:str
    title:Annotated[str,Field(...,description="titel of the paper")]
    authors:list[str]
    abstract:str
    published:str
    paper_url:str
    pdf_url:Optional[str]=None
    relevance_score:Optional[float]=None
    similarity_score:Optional[float]=None

class SearchResponse(BaseModel):
    query:str
    count:int 
    source_breakdown:dict
    results:List[Paper]

class RecommendRequest(BaseModel):
    # Either pass a paper's abstract/title directly, or an arxiv_id already in `results`
    query: str
    top_k: int = 5