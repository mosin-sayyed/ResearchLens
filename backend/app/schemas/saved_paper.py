from datetime import datetime
from typing import List, AnyStr, Optional, Annotated
from pydantic import BaseModel, Field

class SavePaperRequest(BaseModel):
    id:str
    source:Annotated[str,Field(...,description="name of the source from papers we gating")]
    title:Annotated[str,Field(description="title of the research paper")]
    authors:List[str]
    abstract:str
    published:Optional[str]=None
    paper_url:str
    pdf_url:str
    pdf_url:Optional[str]=None

class SavedPaperOut(BaseModel):
    id:int 
    external_id:str
    source:str
    title:str
    authors:List[str]
    abstract:str
    published:Optional[str]=None
    paper_url:str 
    pdf_url:Optional[str]=None
    saved_at:datetime

    class config:
        from_attributes=True


    

