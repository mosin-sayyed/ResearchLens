from fastapi import FastAPI
from app.services.arxiv_service import search_papers
from app.services.nlp_service import rank_papers

app=FastAPI(title="ResearchLens API")

@app.get("/")
def home():
    return {"Message":"Welcome to reasearchLens API"}

@app.get("/search")
def search(query:str):
    papers=search_papers(query)

    ranked_papers=rank_papers(query,papers)

    return ranked_papers


