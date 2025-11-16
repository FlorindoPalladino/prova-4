"""
Entity model for extracted named entities from documents.
"""

from sqlalchemy import Column, Integer, String, Enum, ForeignKey, Text
from sqlalchemy.orm import relationship
import enum
from app.database import Base


class EntityType(str, enum.Enum):
    """Types of entities that can be extracted from historical documents."""
    PERSON = "person"
    LOCATION = "location"
    ORGANIZATION = "organization"
    DATE = "date"
    EVENT = "event"
    ARTIFACT = "artifact"  # Historical objects, buildings, etc.
    OTHER = "other"


class Entity(Base):
    """
    Named entity extracted from a historical document.

    Attributes:
        id: Primary key
        name: Entity name/text
        entity_type: Type of entity (person, location, etc.)
        context: Surrounding text where entity was found
        confidence: Confidence score from NLP extraction (0-1)
        metadata: Additional entity information (JSON)
        document_id: Foreign key to source document
    """

    __tablename__ = "entities"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    entity_type = Column(Enum(EntityType), nullable=False, index=True)
    context = Column(Text)  # Surrounding text
    confidence = Column(String)  # Confidence score as string to handle various formats
    normalized_name = Column(String, index=True)  # Normalized form for matching

    # Foreign Keys
    document_id = Column(Integer, ForeignKey("documents.id", ondelete="CASCADE"))

    # Relationships
    document = relationship("Document", back_populates="entities")
    relationships_from = relationship(
        "Relationship",
        foreign_keys="Relationship.entity_from_id",
        back_populates="entity_from",
        cascade="all, delete-orphan"
    )
    relationships_to = relationship(
        "Relationship",
        foreign_keys="Relationship.entity_to_id",
        back_populates="entity_to",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Entity(id={self.id}, name='{self.name}', type={self.entity_type.value})>"
