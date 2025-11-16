"""
Document API endpoints.
Handles document CRUD operations, file uploads, and analysis.
"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.models.user import User
from app.schemas.document import (
    Document as DocumentSchema,
    DocumentCreate,
    DocumentUpdate,
    DocumentList,
    DocumentDetail,
    DocumentStats,
)
from app.schemas.chat import AnalysisRequest, AnalysisResponse
from app.services.document_service import DocumentService
from app.services.analysis_service import AnalysisService
from app.utils.auth import get_current_active_user
from app.config import settings


router = APIRouter()


@router.get("/", response_model=List[DocumentList])
def get_documents(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    source: Optional[str] = None,
    historical_period: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Get list of documents with optional filtering.

    Args:
        skip: Number of records to skip (pagination)
        limit: Maximum number of records to return
        source: Filter by source
        historical_period: Filter by historical period
        db: Database session
        current_user: Current authenticated user

    Returns:
        List of documents
    """
    service = DocumentService(db)
    documents = service.get_documents(skip, limit, source, historical_period)
    return documents


@router.get("/stats", response_model=DocumentStats)
def get_document_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Get document statistics for dashboard.

    Args:
        db: Database session
        current_user: Current authenticated user

    Returns:
        Document statistics
    """
    service = DocumentService(db)
    stats = service.get_statistics()
    return DocumentStats(**stats)


@router.get("/{document_id}", response_model=DocumentDetail)
def get_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Get a specific document by ID with full details.

    Args:
        document_id: Document ID
        db: Database session
        current_user: Current authenticated user

    Returns:
        Document details

    Raises:
        HTTPException: If document not found
    """
    service = DocumentService(db)
    document = service.get_document(document_id)
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Document not found"
        )
    return document


@router.post("/", response_model=DocumentSchema, status_code=status.HTTP_201_CREATED)
def create_document(
    document_data: DocumentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Create a new document.

    Args:
        document_data: Document data
        db: Database session
        current_user: Current authenticated user

    Returns:
        Created document
    """
    service = DocumentService(db)
    document = service.create_document(document_data, current_user.id)
    return document


@router.post("/upload", response_model=DocumentSchema, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    title: str = Query(...),
    author: Optional[str] = None,
    source: Optional[str] = None,
    historical_date: Optional[str] = None,
    language: str = "it",
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Upload a document file and create document record.

    Args:
        file: Uploaded file
        title: Document title
        author: Document author
        source: Document source
        historical_date: Historical date/period
        language: Document language
        db: Database session
        current_user: Current authenticated user

    Returns:
        Created document

    Raises:
        HTTPException: If file type is not allowed
    """
    # Check file extension
    file_ext = file.filename.split(".")[-1].lower()
    if file_ext not in settings.ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type not allowed. Allowed: {', '.join(settings.ALLOWED_EXTENSIONS)}",
        )

    service = DocumentService(db)

    # Process uploaded file
    file_path, extracted_text = await service.process_upload(file, settings.UPLOAD_DIR)

    # Create document
    document_data = DocumentCreate(
        title=title,
        content=extracted_text,
        author=author,
        source=source,
        historical_date=historical_date,
        language=language,
    )
    document = service.create_document(document_data, current_user.id, file_path)

    return document


@router.put("/{document_id}", response_model=DocumentSchema)
def update_document(
    document_id: int,
    document_data: DocumentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Update a document.

    Args:
        document_id: Document ID
        document_data: Updated document data
        db: Database session
        current_user: Current authenticated user

    Returns:
        Updated document

    Raises:
        HTTPException: If document not found
    """
    service = DocumentService(db)
    document = service.update_document(document_id, document_data)
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Document not found"
        )
    return document


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Delete a document.

    Args:
        document_id: Document ID
        db: Database session
        current_user: Current authenticated user

    Raises:
        HTTPException: If document not found
    """
    service = DocumentService(db)
    deleted = service.delete_document(document_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Document not found"
        )


@router.post("/{document_id}/analyze", response_model=AnalysisResponse)
async def analyze_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Analyze a document using AI (extract entities, events, generate summary).

    Args:
        document_id: Document ID to analyze
        db: Database session
        current_user: Current authenticated user

    Returns:
        Analysis results

    Raises:
        HTTPException: If document not found or analysis fails
    """
    service = AnalysisService(db)
    try:
        results = await service.analyze_document(document_id)
        return AnalysisResponse(
            document_id=document_id,
            status="success",
            message="Document analyzed successfully",
            entities_count=results["entities_extracted"],
            events_count=results["events_extracted"],
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Analysis failed: {str(e)}",
        )
