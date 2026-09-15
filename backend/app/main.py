from fastapi import FastAPI
from app.services.arxiv_service import search_papers

app=FastAPI(title="ResearchLens API")

@app.get("/")
def home():
    return {"Message":"Welcome to reasearchLens API"}

@app.get("/search")
def search(query:str):
    return search_papers(query)

