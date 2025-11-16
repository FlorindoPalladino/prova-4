"""
Tests for NLP functionality (with mocked API calls).
"""

import pytest
from unittest.mock import AsyncMock, patch
from app.nlp.claude_client import ClaudeClient


@pytest.mark.asyncio
async def test_extract_entities_mock():
    """Test entity extraction with mocked Claude API."""
    client = ClaudeClient()

    mock_response = """
    [
        {
            "name": "Napoleon Bonaparte",
            "type": "person",
            "context": "Napoleon led the French army...",
            "confidence": "high"
        },
        {
            "name": "Paris",
            "type": "location",
            "context": "The events took place in Paris...",
            "confidence": "high"
        }
    ]
    """

    with patch.object(client, '_make_request', new=AsyncMock(return_value=mock_response)):
        entities = await client.extract_entities("Test document about Napoleon in Paris.")

        assert len(entities) == 2
        assert entities[0]["name"] == "Napoleon Bonaparte"
        assert entities[0]["type"] == "person"
        assert entities[1]["name"] == "Paris"
        assert entities[1]["type"] == "location"


@pytest.mark.asyncio
async def test_generate_summary_mock():
    """Test summary generation with mocked Claude API."""
    client = ClaudeClient()

    mock_summary = "This document discusses the historical events of the French Revolution in 1789."

    with patch.object(client, '_make_request', new=AsyncMock(return_value=mock_summary)):
        summary = await client.generate_summary("Long historical document text...")

        assert summary == mock_summary
        assert isinstance(summary, str)
        assert len(summary) > 0


@pytest.mark.asyncio
async def test_extract_events_mock():
    """Test event extraction with mocked Claude API."""
    client = ClaudeClient()

    mock_response = """
    [
        {
            "title": "Storming of the Bastille",
            "description": "Revolutionary event in Paris",
            "date": "1789-07-14",
            "location": "Paris",
            "participants": ["French revolutionaries"],
            "event_type": "revolution",
            "significance": "Symbol of the French Revolution"
        }
    ]
    """

    with patch.object(client, '_make_request', new=AsyncMock(return_value=mock_response)):
        events = await client.extract_events("Document about the French Revolution...")

        assert len(events) == 1
        assert events[0]["title"] == "Storming of the Bastille"
        assert events[0]["date"] == "1789-07-14"
        assert events[0]["location"] == "Paris"


@pytest.mark.asyncio
async def test_answer_question_mock():
    """Test question answering with mocked Claude API."""
    client = ClaudeClient()

    mock_answer = "Napoleon Bonaparte was a French military leader who became Emperor of France in 1804."

    with patch.object(client, '_make_request', new=AsyncMock(return_value=mock_answer)):
        answer = await client.answer_question(
            "Who was Napoleon?",
            "Context about Napoleon..."
        )

        assert answer == mock_answer
        assert isinstance(answer, str)


@pytest.mark.asyncio
async def test_extract_entities_invalid_json():
    """Test handling of invalid JSON response."""
    client = ClaudeClient()

    with patch.object(client, '_make_request', new=AsyncMock(return_value="Invalid JSON")):
        entities = await client.extract_entities("Test document")

        # Should return empty list on JSON parse error
        assert entities == []
