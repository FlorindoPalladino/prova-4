"""
Helper utilities for entity extraction and normalization.
"""

from typing import List, Dict, Set
import re


class EntityExtractor:
    """
    Utility class for entity extraction and normalization.
    Provides helpers for post-processing AI-extracted entities.
    """

    # Common historical name variations for normalization
    NAME_VARIANTS = {
        "napoleon": ["napoleone", "napoleon bonaparte", "bonaparte"],
        "garibaldi": ["giuseppe garibaldi", "g. garibaldi"],
        "dante": ["dante alighieri", "alighieri"],
    }

    @staticmethod
    def normalize_entity_name(name: str) -> str:
        """
        Normalize entity name for matching and deduplication.

        Args:
            name: Original entity name

        Returns:
            Normalized name (lowercase, stripped, standardized)
        """
        # Convert to lowercase and strip whitespace
        normalized = name.lower().strip()

        # Remove multiple spaces
        normalized = re.sub(r"\s+", " ", normalized)

        # Remove common titles
        titles = ["mr.", "mrs.", "dr.", "prof.", "sir", "lord", "count"]
        for title in titles:
            if normalized.startswith(title + " "):
                normalized = normalized[len(title) + 1 :]

        return normalized

    @staticmethod
    def deduplicate_entities(entities: List[Dict]) -> List[Dict]:
        """
        Remove duplicate entities based on normalized names.

        Args:
            entities: List of entity dictionaries

        Returns:
            Deduplicated list of entities
        """
        seen: Set[tuple] = set()
        unique_entities = []

        for entity in entities:
            # Create key from normalized name and type
            key = (
                EntityExtractor.normalize_entity_name(entity.get("name", "")),
                entity.get("type", "").lower(),
            )

            if key not in seen:
                seen.add(key)
                unique_entities.append(entity)

        return unique_entities

    @staticmethod
    def extract_date_entities(text: str) -> List[str]:
        """
        Extract date mentions from text using regex patterns.

        Args:
            text: Text to analyze

        Returns:
            List of date strings found
        """
        date_patterns = [
            r"\b\d{4}\b",  # Year: 1789
            r"\b\d{1,2}/\d{1,2}/\d{4}\b",  # Date: 14/7/1789
            r"\b\d{1,2}\s+\w+\s+\d{4}\b",  # Date: 14 luglio 1789
            r"\b\w+\s+\d{4}\b",  # Month Year: luglio 1789
        ]

        dates = []
        for pattern in date_patterns:
            matches = re.findall(pattern, text)
            dates.extend(matches)

        return list(set(dates))  # Remove duplicates

    @staticmethod
    def merge_entities_with_same_name(entities: List[Dict]) -> List[Dict]:
        """
        Merge entities with the same normalized name, combining contexts.

        Args:
            entities: List of entity dictionaries

        Returns:
            Merged list of entities
        """
        merged: Dict[tuple, Dict] = {}

        for entity in entities:
            normalized = EntityExtractor.normalize_entity_name(entity.get("name", ""))
            entity_type = entity.get("type", "").lower()
            key = (normalized, entity_type)

            if key in merged:
                # Merge contexts
                existing_context = merged[key].get("context", "")
                new_context = entity.get("context", "")
                if new_context and new_context not in existing_context:
                    merged[key]["context"] = f"{existing_context}; {new_context}"
            else:
                merged[key] = entity.copy()
                merged[key]["normalized_name"] = normalized

        return list(merged.values())
