"""
Chat API endpoints.
Handles AI-powered Q&A about documents.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.event import Event
from app.schemas.chat import ChatMessage, ChatResponse
from app.schemas.event import TimelineEvent
from app.services.chat_service import ChatService
from app.utils.auth import get_current_active_user
from typing import List


router = APIRouter()


@router.post("/", response_model=ChatResponse)
async def chat(
    message: ChatMessage,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Ask a question about documents and get AI-powered answer.

    Args:
        message: Chat message with question
        db: Database session
        current_user: Current authenticated user

    Returns:
        AI-generated answer with sources

    Raises:
        HTTPException: If error occurs during processing
    """
    service = ChatService(db)
    try:
        answer, sources = await service.answer_question(
            message.question, message.document_id, message.context_limit
        )
        return ChatResponse(answer=answer, sources=sources)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process question: {str(e)}",
        )


@router.get("/timeline", response_model=List[TimelineEvent])
def get_timeline(
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Get historical timeline of events from all documents.

    Args:
        limit: Maximum number of events to return
        db: Database session
        current_user: Current authenticated user

    Returns:
        List of events sorted by date
    """
    from app.models.document import Document

    # Get events with their associated documents
    events = (
        db.query(Event, Document.title)
        .join(Document, Event.document_id == Document.id)
        .filter(Event.date.isnot(None))
        .order_by(Event.date)
        .limit(limit)
        .all()
    )

    timeline_events = []
    for event, doc_title in events:
        timeline_events.append(
            TimelineEvent(
                id=event.id,
                title=event.title,
                date=event.date,
                description=event.description,
                location=event.location,
                document_id=event.document_id,
                document_title=doc_title,
            )
        )

    return timeline_events
