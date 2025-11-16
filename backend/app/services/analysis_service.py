"""
Service layer for document analysis operations.
Coordinates NLP analysis and entity extraction.
"""

from typing import List, Dict
from sqlalchemy.orm import Session
from app.models.document import Document
from app.models.entity import Entity, EntityType
from app.models.event import Event
from app.nlp.claude_client import ClaudeClient


class AnalysisService:
    """Service for AI-powered document analysis."""

    def __init__(self, db: Session):
        """
        Initialize AnalysisService.

        Args:
            db: Database session
        """
        self.db = db
        self.claude_client = ClaudeClient()

    async def analyze_document(self, document_id: int) -> Dict:
        """
        Perform full analysis on a document.
        Extracts entities, generates summary, and identifies events.

        Args:
            document_id: Document ID to analyze

        Returns:
            Dictionary with analysis results

        Raises:
            ValueError: If document not found
        """
        # Get document
        document = self.db.query(Document).filter(Document.id == document_id).first()
        if not document:
            raise ValueError(f"Document {document_id} not found")

        results = {
            "document_id": document_id,
            "entities_extracted": 0,
            "events_extracted": 0,
            "summary_generated": False,
        }

        # Generate summary
        summary = await self.claude_client.generate_summary(document.content)
        document.summary = summary
        results["summary_generated"] = True

        # Extract entities
        entities_data = await self.claude_client.extract_entities(document.content)
        for entity_data in entities_data:
            entity = Entity(
                document_id=document_id,
                name=entity_data["name"],
                entity_type=EntityType(entity_data["type"]),
                context=entity_data.get("context"),
                confidence=entity_data.get("confidence"),
                normalized_name=entity_data["name"].lower().strip(),
            )
            self.db.add(entity)
            results["entities_extracted"] += 1

        # Extract events
        events_data = await self.claude_client.extract_events(document.content)
        for event_data in events_data:
            event = Event(
                document_id=document_id,
                title=event_data["title"],
                description=event_data.get("description"),
                date=event_data.get("date"),
                location=event_data.get("location"),
                participants=event_data.get("participants"),
                event_type=event_data.get("event_type"),
                significance=event_data.get("significance"),
            )
            self.db.add(event)
            results["events_extracted"] += 1

        self.db.commit()
        return results

    async def extract_entities_only(self, document_id: int) -> List[Entity]:
        """
        Extract only entities from a document.

        Args:
            document_id: Document ID

        Returns:
            List of extracted entities
        """
        document = self.db.query(Document).filter(Document.id == document_id).first()
        if not document:
            raise ValueError(f"Document {document_id} not found")

        entities_data = await self.claude_client.extract_entities(document.content)
        entities = []

        for entity_data in entities_data:
            entity = Entity(
                document_id=document_id,
                name=entity_data["name"],
                entity_type=EntityType(entity_data["type"]),
                context=entity_data.get("context"),
                confidence=entity_data.get("confidence"),
                normalized_name=entity_data["name"].lower().strip(),
            )
            self.db.add(entity)
            entities.append(entity)

        self.db.commit()
        return entities

    async def generate_summary_only(self, document_id: int) -> str:
        """
        Generate only summary for a document.

        Args:
            document_id: Document ID

        Returns:
            Generated summary
        """
        document = self.db.query(Document).filter(Document.id == document_id).first()
        if not document:
            raise ValueError(f"Document {document_id} not found")

        summary = await self.claude_client.generate_summary(document.content)
        document.summary = summary
        self.db.commit()
        return summary

    def get_entity_statistics(self) -> Dict:
        """
        Get statistics about extracted entities.

        Returns:
            Dictionary with entity statistics
        """
        from sqlalchemy import func

        total = self.db.query(func.count(Entity.id)).scalar()

        # Count by type
        by_type = {}
        for entity_type in EntityType:
            count = (
                self.db.query(func.count(Entity.id))
                .filter(Entity.entity_type == entity_type)
                .scalar()
            )
            if count > 0:
                by_type[entity_type.value] = count

        # Most frequent entities
        most_frequent = (
            self.db.query(
                Entity.normalized_name,
                Entity.entity_type,
                func.count(Entity.id).label("count"),
            )
            .group_by(Entity.normalized_name, Entity.entity_type)
            .order_by(func.count(Entity.id).desc())
            .limit(10)
            .all()
        )

        return {
            "total_entities": total,
            "by_type": by_type,
            "most_frequent": [
                {
                    "name": name,
                    "type": entity_type.value,
                    "count": count,
                }
                for name, entity_type, count in most_frequent
            ],
        }
