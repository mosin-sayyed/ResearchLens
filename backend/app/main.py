from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import papers, auth, admin

from app.database import Base, engine
from app.models import user, saved_paper, search_history  # noqa: F401 — import so every model registers with Base before create_all

app = FastAPI(title="ResearchLens API")

Base.metadata.create_all(bind=engine)

# Allow your frontend (adjust origin once you know where it's served from)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten this before deployment
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(papers.router)
app.include_router(admin.router)


@app.get("/")
def root():
    return {"status": "ResearchLens API is running"}