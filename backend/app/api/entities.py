"""
Entity API endpoints.
Handles entity queries and statistics.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.models.user import User
from app.models.entity import Entity, EntityType
from app.schemas.entity import Entity as EntitySchema, EntityStats
from app.services.analysis_service import AnalysisService
from app.utils.auth import get_current_active_user


router = APIRouter()


@router.get("/", response_model=List[EntitySchema])
def get_entities(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    entity_type: Optional[EntityType] = None,
    document_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Get list of entities with optional filtering.

    Args:
        skip: Number of records to skip
        limit: Maximum number of records
        entity_type: Filter by entity type
        document_id: Filter by document ID
        db: Database session
        current_user: Current authenticated user

    Returns:
        List of entities
    """
    query = db.query(Entity)

    if entity_type:
        query = query.filter(Entity.entity_type == entity_type)

    if document_id:
        query = query.filter(Entity.document_id == document_id)

    entities = query.offset(skip).limit(limit).all()
    return entities


@router.get("/stats", response_model=EntityStats)
def get_entity_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Get entity statistics.

    Args:
        db: Database session
        current_user: Current authenticated user

    Returns:
        Entity statistics
    """
    service = AnalysisService(db)
    stats = service.get_entity_statistics()
    return EntityStats(**stats)


@router.get("/search", response_model=List[EntitySchema])
def search_entities(
    query: str = Query(..., min_length=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Search entities by name.

    Args:
        query: Search query
        limit: Maximum results
        db: Database session
        current_user: Current authenticated user

    Returns:
        List of matching entities
    """
    entities = (
        db.query(Entity)
        .filter(Entity.name.ilike(f"%{query}%"))
        .limit(limit)
        .all()
    )
    return entities
