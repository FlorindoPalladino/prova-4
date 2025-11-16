"""
Event model for historical events extracted from documents.
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.database import Base


class Event(Base):
    """
    Historical event extracted from a document.

    Attributes:
        id: Primary key
        title: Event title/name
        description: Event description
        date: Event date (flexible format)
        location: Where the event occurred
        participants: People/entities involved
        significance: Why this event is important
        document_id: Foreign key to source document
    """

    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text)
    date = Column(String, index=True)  # Flexible: "1789-07-14", "Summer 1914", etc.
    location = Column(String)
    participants = Column(JSON)  # List of people/entities involved
    significance = Column(Text)  # Historical significance
    event_type = Column(String)  # battle, treaty, revolution, etc.

    # Foreign Keys
    document_id = Column(Integer, ForeignKey("documents.id", ondelete="CASCADE"))

    # Relationships
    document = relationship("Document", back_populates="events")

    def __repr__(self):
        return f"<Event(id={self.id}, title='{self.title}', date='{self.date}')>"
