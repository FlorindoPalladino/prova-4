"""
Pydantic schemas for chat/Q&A functionality.
"""

from pydantic import BaseModel, Field
from typing import Optional, List


class ChatMessage(BaseModel):
    """Schema for chat message from user."""
    question: str = Field(..., min_length=1, max_length=2000)
    document_id: Optional[int] = None  # If None, search across all documents
    context_limit: int = Field(default=5, ge=1, le=20)  # Number of documents to use as context


class ChatResponse(BaseModel):
    """Schema for chat response from AI."""
    answer: str
    sources: List[int]  # List of document IDs used to generate answer
    confidence: Optional[str] = None


class AnalysisRequest(BaseModel):
    """Schema for requesting document analysis."""
    document_id: int
    analysis_type: str = Field(
        default="full",
        pattern="^(full|entities|summary|events)$"
    )


class AnalysisResponse(BaseModel):
    """Schema for analysis results."""
    document_id: int
    status: str
    message: str
    entities_count: Optional[int] = None
    events_count: Optional[int] = None
