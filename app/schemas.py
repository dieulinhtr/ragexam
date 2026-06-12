from typing import List, Optional
from pydantic import BaseModel


class UploadRequest(BaseModel):
    doc_id: Optional[str] = None
    text: str


class UploadResponse(BaseModel):
    status: str
    doc_id: Optional[str] = None
    chunks: int


class AskRequest(BaseModel):
    question: str


class AskResponse(BaseModel):
    answer: str
    sources: List[str] = []


class HealthResponse(BaseModel):
    status: str
    vector_loaded: bool
    chunks: int
