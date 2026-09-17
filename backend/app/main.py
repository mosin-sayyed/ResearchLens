from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import papers

app = FastAPI(title="ResearchLens API")

# Allow your frontend (adjust origin once you know where it's served from)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten this before deployment
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(papers.router)


@app.get("/")
def root():
    return {"status": "ResearchLens API is running"}