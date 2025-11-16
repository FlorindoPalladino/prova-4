"""
Service layer for document operations.
Handles business logic for document management.
"""

from typing import List, Optional, Dict
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from fastapi import HTTPException, UploadFile
import os
import PyPDF2
from pathlib import Path

from app.models.document import Document
from app.models.entity import Entity, EntityType
from app.models.event import Event
from app.schemas.document import DocumentCreate, DocumentUpdate


class DocumentService:
    """Service for document-related business operations."""

    def __init__(self, db: Session):
        """
        Initialize DocumentService.

        Args:
            db: Database session
        """
        self.db = db

    def get_document(self, document_id: int) -> Optional[Document]:
        """
        Get a document by ID.

        Args:
            document_id: Document ID

        Returns:
            Document if found, None otherwise
        """
        return self.db.query(Document).filter(Document.id == document_id).first()

    def get_documents(
        self,
        skip: int = 0,
        limit: int = 100,
        source: Optional[str] = None,
        historical_period: Optional[str] = None,
    ) -> List[Document]:
        """
        Get list of documents with optional filtering.

        Args:
            skip: Number of records to skip (pagination)
            limit: Maximum number of records to return
            source: Filter by source
            historical_period: Filter by historical period

        Returns:
            List of documents
        """
        query = self.db.query(Document)

        if source:
            query = query.filter(Document.source.ilike(f"%{source}%"))

        if historical_period:
            query = query.filter(Document.historical_date.ilike(f"%{historical_period}%"))

        return query.order_by(desc(Document.upload_date)).offset(skip).limit(limit).all()

    def create_document(
        self, document_data: DocumentCreate, owner_id: int, file_path: Optional[str] = None
    ) -> Document:
        """
        Create a new document.

        Args:
            document_data: Document data
            owner_id: ID of user creating the document
            file_path: Optional path to uploaded file

        Returns:
            Created document
        """
        document = Document(
            **document_data.model_dump(),
            owner_id=owner_id,
            file_path=file_path,
        )
        self.db.add(document)
        self.db.commit()
        self.db.refresh(document)
        return document

    def update_document(
        self, document_id: int, document_data: DocumentUpdate
    ) -> Optional[Document]:
        """
        Update a document.

        Args:
            document_id: Document ID
            document_data: Updated document data

        Returns:
            Updated document if found, None otherwise
        """
        document = self.get_document(document_id)
        if not document:
            return None

        update_data = document_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(document, field, value)

        self.db.commit()
        self.db.refresh(document)
        return document

    def delete_document(self, document_id: int) -> bool:
        """
        Delete a document and its associated file.

        Args:
            document_id: Document ID

        Returns:
            True if deleted, False if not found
        """
        document = self.get_document(document_id)
        if not document:
            return False

        # Delete associated file if exists
        if document.file_path and os.path.exists(document.file_path):
            os.remove(document.file_path)

        self.db.delete(document)
        self.db.commit()
        return True

    async def process_upload(self, file: UploadFile, upload_dir: str) -> tuple[str, str]:
        """
        Process uploaded file and extract text.

        Args:
            file: Uploaded file
            upload_dir: Directory to save uploaded files

        Returns:
            Tuple of (file_path, extracted_text)

        Raises:
            HTTPException: If file processing fails
        """
        # Create upload directory if not exists
        Path(upload_dir).mkdir(parents=True, exist_ok=True)

        # Save file
        file_path = os.path.join(upload_dir, file.filename)
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)

        # Extract text based on file type
        text = ""
        if file.filename.endswith(".pdf"):
            text = self._extract_text_from_pdf(file_path)
        elif file.filename.endswith(".txt"):
            with open(file_path, "r", encoding="utf-8") as f:
                text = f.read()
        else:
            raise HTTPException(status_code=400, detail="Unsupported file type")

        return file_path, text

    def _extract_text_from_pdf(self, file_path: str) -> str:
        """
        Extract text from PDF file.

        Args:
            file_path: Path to PDF file

        Returns:
            Extracted text
        """
        text = ""
        try:
            with open(file_path, "rb") as f:
                pdf_reader = PyPDF2.PdfReader(f)
                for page in pdf_reader.pages:
                    text += page.extract_text()
        except Exception as e:
            raise HTTPException(
                status_code=500, detail=f"Failed to extract text from PDF: {str(e)}"
            )
        return text

    def get_statistics(self) -> Dict:
        """
        Get document statistics.

        Returns:
            Dictionary with various statistics
        """
        total = self.db.query(func.count(Document.id)).scalar()

        # Documents by period (simplified grouping)
        by_period = {}
        documents = self.db.query(Document.historical_date).all()
        for doc in documents:
            if doc.historical_date:
                # Extract century or year range
                period = doc.historical_date[:4] if len(doc.historical_date) >= 4 else "Unknown"
                by_period[period] = by_period.get(period, 0) + 1

        # Documents by source
        by_source = {}
        documents = self.db.query(Document.source).all()
        for doc in documents:
            source = doc.source or "Unknown"
            by_source[source] = by_source.get(source, 0) + 1

        return {
            "total_documents": total,
            "documents_by_period": by_period,
            "documents_by_source": by_source,
        }
