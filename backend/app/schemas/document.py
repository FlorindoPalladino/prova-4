"""
Pydantic schemas for Document model.
"""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List, Dict, Any


class DocumentBase(BaseModel):
    """Base document schema."""
    title: str = Field(..., min_length=1, max_length=500)
    content: str = Field(..., min_length=1)
    author: Optional[str] = None
    source: Optional[str] = None
    historical_date: Optional[str] = None
    language: str = "it"
    metadata: Optional[Dict[str, Any]] = None


class DocumentCreate(DocumentBase):
    """Schema for creating a new document."""
    pass


class DocumentUpdate(BaseModel):
    """Schema for updating a document."""
    title: Optional[str] = None
    content: Optional[str] = None
    author: Optional[str] = None
    source: Optional[str] = None
    historical_date: Optional[str] = None
    language: Optional[str] = None
    summary: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class Document(DocumentBase):
    """Schema for document responses."""
    id: int
    summary: Optional[str] = None
    file_path: Optional[str] = None
    upload_date: datetime
    owner_id: int

    class Config:
        from_attributes = True


class DocumentList(BaseModel):
    """Schema for document list item (without full content)."""
    id: int
    title: str
    author: Optional[str] = None
    source: Optional[str] = None
    historical_date: Optional[str] = None
    upload_date: datetime
    summary: Optional[str] = None

    class Config:
        from_attributes = True


class DocumentDetail(Document):
    """Schema for detailed document view with related entities and events."""
    entities: List[Any] = []  # Will be populated with Entity schemas
    events: List[Any] = []  # Will be populated with Event schemas

    class Config:
        from_attributes = True


class DocumentStats(BaseModel):
    """Schema for document statistics."""
    total_documents: int
    documents_by_period: Dict[str, int]
    documents_by_source: Dict[str, int]
    recent_uploads: int
