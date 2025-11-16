"""
Document model representing historical documents.
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Document(Base):
    """
    Model representing a historical document.

    Attributes:
        id: Primary key
        title: Document title
        content: Full text content of the document
        summary: AI-generated summary
        file_path: Path to uploaded file (if any)
        source: Source of the document (e.g., archive name, URL)
        author: Document author (if known)
        historical_date: Date/period the document refers to
        upload_date: When document was uploaded
        language: Document language (ISO code)
        metadata: Additional metadata as JSON
        owner_id: Foreign key to User who uploaded
    """

    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False, index=True)
    content = Column(Text, nullable=False)
    summary = Column(Text)
    file_path = Column(String)
    source = Column(String)  # Archive name, URL, etc.
    author = Column(String)
    historical_date = Column(String)  # Flexible: "1789", "1914-1918", "15th century"
    upload_date = Column(DateTime(timezone=True), server_default=func.now())
    language = Column(String(10), default="it")  # ISO language code
    metadata = Column(JSON)  # Flexible metadata storage

    # Foreign Keys
    owner_id = Column(Integer, ForeignKey("users.id"))

    # Relationships
    owner = relationship("User", back_populates="documents")
    entities = relationship("Entity", back_populates="document", cascade="all, delete-orphan")
    events = relationship("Event", back_populates="document", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Document(id={self.id}, title='{self.title[:30]}...', date='{self.historical_date}')>"
