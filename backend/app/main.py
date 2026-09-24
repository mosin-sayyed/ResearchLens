from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import papers, auth


from app.database import Base,engine
from app.models.user import User
from app.models.saved_paper import SavedPaper

app = FastAPI(title="ResearchLens API")

Base.metadata.create_all(bind=engine)

# Allow your frontend (adjust origin once you know where it's served from)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten this before deployment
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(papers.router)
app.include_router(auth.router)


@app.get("/")
def root():
    return {"status": "ResearchLens API is running"}