"""
Relationship model for connections between entities.
"""

from sqlalchemy import Column, Integer, String, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.database import Base


class Relationship(Base):
    """
    Represents a relationship between two entities.

    Example: "Napoleon" -> "COMMANDED" -> "Grande Armée"

    Attributes:
        id: Primary key
        entity_from_id: Source entity
        entity_to_id: Target entity
        relationship_type: Type of relationship (e.g., "commanded", "located_in")
        description: Details about the relationship
        confidence: Confidence score from extraction
    """

    __tablename__ = "relationships"

    id = Column(Integer, primary_key=True, index=True)
    entity_from_id = Column(Integer, ForeignKey("entities.id", ondelete="CASCADE"))
    entity_to_id = Column(Integer, ForeignKey("entities.id", ondelete="CASCADE"))
    relationship_type = Column(String, nullable=False)
    description = Column(Text)
    confidence = Column(String)

    # Relationships
    entity_from = relationship(
        "Entity",
        foreign_keys=[entity_from_id],
        back_populates="relationships_from"
    )
    entity_to = relationship(
        "Entity",
        foreign_keys=[entity_to_id],
        back_populates="relationships_to"
    )

    def __repr__(self):
        return f"<Relationship(id={self.id}, type='{self.relationship_type}')>"
