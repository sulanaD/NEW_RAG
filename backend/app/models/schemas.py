from typing import Any, Dict, List, Optional
from datetime import datetime
from pydantic import BaseModel

# Upload response
class UploadZipResponse(BaseModel):
    doc_id: str
    file_count: int
    page_count: int
    pages_index: List[Dict[str, Any]]  # [{file_id, source_path, page_number, title}]

# Document file info
class DocumentFile(BaseModel):
    id: str
    source_path: str
    page_number: int
    title: str
    content: Optional[Dict[str, Any]] = None

# Document responses
class DocumentResponse(BaseModel):
    id: str
    name: str
    file_count: int
    page_count: int
    created_at: datetime
    meta: Dict[str, Any]
    pages: List[DocumentFile]

class DocumentSummary(BaseModel):
    id: str
    name: str
    file_count: int
    page_count: int
    created_at: datetime
    pages: List[Dict[str, Any]]  # [{source_path, page_number, title}]

class DocumentListResponse(BaseModel):
    documents: List[DocumentSummary]

# Page content response
class PageContentResponse(BaseModel):
    file_id: str
    doc_id: str
    source_path: str
    page_number: int
    title: str
    content: str
    file_type: str
    metadata: Optional[Dict[str, Any]] = None

# Summarize (page) response
class SummarizeResponse(BaseModel):
    doc_id: Optional[str] = None
    file_id: Optional[str] = None
    page_number: Optional[int] = None
    title: Optional[str] = None
    summary: str
    cached: bool = False
    source_pages: int = 1

# Search request/response
class SearchRequest(BaseModel):
    query: str
    top_k: int = 6
    scope: Optional[str] = "document"   # "page" | "document"
    doc_id: Optional[str] = None
    selected_file_id: Optional[str] = None
    filter_meta: Optional[Dict[str, Any]] = None

class SearchHit(BaseModel):
    file_id: str
    doc_id: str
    page_number: int
    title: str
    snippet: str
    similarity: float
    highlights: Optional[List[Dict[str, int]]] = None

class SearchResponse(BaseModel):
    answer: str
    hits: List[SearchHit]

