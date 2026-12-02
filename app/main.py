"""FastAPI entrypoint for MedGuide Starter."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Query

from app import database
from app.rules import evaluate_triage
from app.schemas import (
    GuideDocumentCreate,
    GuideDocumentResponse,
    SearchResponse,
    TriageRequest,
    TriageResponse,
)
from app.search import tfidf_search


@asynccontextmanager
async def lifespan(_: FastAPI):
    database.init_db()
    yield


app = FastAPI(
    title="MedGuide FastAPI Starter",
    description="Kural tabanlı acil tarama ve kaynak atıflı rehber arama API şablonu (tıbbi cihaz değildir).",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "medguide-fastapi-starter"}


@app.post("/api/v1/triage/check", response_model=TriageResponse)
def triage_check(payload: TriageRequest) -> TriageResponse:
    return evaluate_triage(payload.complaint, payload.duration_days)


@app.get("/api/v1/docs", response_model=list[GuideDocumentResponse])
def get_docs() -> list[dict]:
    return database.list_documents()


@app.post("/api/v1/docs", response_model=GuideDocumentResponse, status_code=201)
def add_doc(payload: GuideDocumentCreate) -> dict:
    return database.create_document(
        title=payload.title,
        source=payload.source,
        category=payload.category,
        content=payload.content,
    )


@app.get("/api/v1/docs/search", response_model=SearchResponse)
def search_docs(
    q: str = Query(..., min_length=2, max_length=200),
    limit: int = Query(default=3, ge=1, le=10),
) -> SearchResponse:
    docs = database.list_documents()
    hits = tfidf_search(q, docs, limit=limit)
    return SearchResponse(query=q, hits=hits)


@app.get("/api/v1/stats")
def get_stats() -> dict:
    return database.get_category_stats()
