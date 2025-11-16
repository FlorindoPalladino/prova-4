"""
Service layer for chat/Q&A functionality.
Handles natural language queries about documents.
"""

from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.document import Document
from app.nlp.claude_client import ClaudeClient


class ChatService:
    """Service for AI-powered chat and Q&A about documents."""

    def __init__(self, db: Session):
        """
        Initialize ChatService.

        Args:
            db: Database session
        """
        self.db = db
        self.claude_client = ClaudeClient()

    async def answer_question(
        self,
        question: str,
        document_id: Optional[int] = None,
        context_limit: int = 5,
    ) -> tuple[str, List[int]]:
        """
        Answer a question about documents using AI.

        Args:
            question: User's question
            document_id: Optional specific document ID to query
            context_limit: Maximum number of documents to use as context

        Returns:
            Tuple of (answer, list of document IDs used)
        """
        # Get relevant documents
        if document_id:
            documents = [
                self.db.query(Document).filter(Document.id == document_id).first()
            ]
            if not documents[0]:
                return "Document not found.", []
        else:
            # Get most recent documents as context
            # In a real implementation, use semantic search or keyword matching
            documents = (
                self.db.query(Document)
                .order_by(Document.upload_date.desc())
                .limit(context_limit)
                .all()
            )

        if not documents:
            return "No documents available to answer the question.", []

        # Prepare context from documents
        context = self._prepare_context(documents)

        # Get answer from Claude
        answer = await self.claude_client.answer_question(question, context)

        # Return answer and source document IDs
        document_ids = [doc.id for doc in documents if doc]
        return answer, document_ids

    def _prepare_context(self, documents: List[Document]) -> str:
        """
        Prepare context string from documents for AI query.

        Args:
            documents: List of documents

        Returns:
            Formatted context string
        """
        context_parts = []
        for doc in documents:
            if doc:
                context_parts.append(f"### Document: {doc.title}\n")
                if doc.author:
                    context_parts.append(f"Author: {doc.author}\n")
                if doc.historical_date:
                    context_parts.append(f"Date: {doc.historical_date}\n")
                if doc.summary:
                    context_parts.append(f"Summary: {doc.summary}\n\n")
                # Include first part of content (to avoid token limits)
                content_preview = doc.content[:2000] if len(doc.content) > 2000 else doc.content
                context_parts.append(f"Content: {content_preview}\n\n")
                context_parts.append("---\n\n")

        return "".join(context_parts)

    async def search_documents(self, query: str, limit: int = 10) -> List[Document]:
        """
        Search documents based on query.
        Simple implementation using text matching.

        Args:
            query: Search query
            limit: Maximum results to return

        Returns:
            List of matching documents
        """
        # Simple text search in title and content
        # In production, use full-text search or vector embeddings
        documents = (
            self.db.query(Document)
            .filter(
                (Document.title.ilike(f"%{query}%"))
                | (Document.content.ilike(f"%{query}%"))
            )
            .limit(limit)
            .all()
        )
        return documents
