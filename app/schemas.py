"""Pydantic v2 request and response schemas."""

from pydantic import BaseModel, Field


class TriageRequest(BaseModel):
    complaint: str = Field(..., min_length=3, max_length=1000, description="Kullanıcı şikayet metni")
    duration_days: int = Field(default=1, ge=0, le=3650, description="Şikayetin kaç gündür sürdüğü")


class TriageResponse(BaseModel):
    is_emergency: bool
    urgency: str
    suggested_department: str
    matched_rules: list[str]
    guidance: str
    disclaimer: str


class GuideDocumentCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=160)
    source: str = Field(..., min_length=2, max_length=160)
    category: str = Field(..., min_length=2, max_length=80)
    content: str = Field(..., min_length=10, max_length=5000)


class GuideDocumentResponse(BaseModel):
    id: int
    title: str
    source: str
    category: str
    content: str
    created_at: str


class SearchHit(BaseModel):
    document_id: int
    title: str
    source: str
    category: str
    score: float
    excerpt: str


class SearchResponse(BaseModel):
    query: str
    hits: list[SearchHit]
