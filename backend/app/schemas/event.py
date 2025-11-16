"""
Pydantic schemas for Event model.
"""

from pydantic import BaseModel, Field
from typing import Optional, List


class EventBase(BaseModel):
    """Base event schema."""
    title: str = Field(..., min_length=1, max_length=500)
    description: Optional[str] = None
    date: Optional[str] = None
    location: Optional[str] = None
    participants: Optional[List[str]] = None
    significance: Optional[str] = None
    event_type: Optional[str] = None


class EventCreate(EventBase):
    """Schema for creating a new event."""
    document_id: int


class Event(EventBase):
    """Schema for event responses."""
    id: int
    document_id: int

    class Config:
        from_attributes = True


class TimelineEvent(BaseModel):
    """Schema for timeline visualization."""
    id: int
    title: str
    date: str
    description: Optional[str] = None
    location: Optional[str] = None
    document_id: int
    document_title: str
