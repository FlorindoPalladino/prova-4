"""
Pydantic schemas for Entity model.
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from app.models.entity import EntityType


class EntityBase(BaseModel):
    """Base entity schema."""
    name: str = Field(..., min_length=1, max_length=200)
    entity_type: EntityType
    context: Optional[str] = None
    confidence: Optional[str] = None
    normalized_name: Optional[str] = None


class EntityCreate(EntityBase):
    """Schema for creating a new entity."""
    document_id: int


class Entity(EntityBase):
    """Schema for entity responses."""
    id: int
    document_id: int

    class Config:
        from_attributes = True


class EntityList(BaseModel):
    """Schema for entity list with aggregation."""
    name: str
    entity_type: EntityType
    count: int  # Number of occurrences across documents
    documents: List[int]  # List of document IDs


class EntityStats(BaseModel):
    """Schema for entity statistics."""
    total_entities: int
    by_type: Dict[str, int]
    most_frequent: List[EntityList]
