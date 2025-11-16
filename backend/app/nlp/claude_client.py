"""
Claude API client for NLP operations.
Handles communication with Anthropic's Claude API.
"""

import json
from typing import List, Dict, Optional
from anthropic import Anthropic, AsyncAnthropic
from tenacity import retry, stop_after_attempt, wait_exponential

from app.config import settings


class ClaudeClient:
    """
    Client for interacting with Claude API for NLP tasks.
    """

    def __init__(self):
        """Initialize Claude client with API key from settings."""
        self.client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)
        self.model = settings.CLAUDE_MODEL
        self.max_tokens = settings.MAX_TOKENS

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
    )
    async def _make_request(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        Make a request to Claude API with retry logic.

        Args:
            prompt: User prompt
            system_prompt: Optional system prompt for context

        Returns:
            Claude's response text

        Raises:
            Exception: If API request fails after retries
        """
        try:
            message = await self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                system=system_prompt if system_prompt else "You are a helpful AI assistant specialized in analyzing historical documents.",
                messages=[{"role": "user", "content": prompt}],
            )
            return message.content[0].text
        except Exception as e:
            print(f"Claude API error: {str(e)}")
            raise

    async def extract_entities(self, text: str) -> List[Dict]:
        """
        Extract named entities from text using Claude.

        Args:
            text: Text to analyze

        Returns:
            List of extracted entities with metadata

        Example output:
            [
                {
                    "name": "Napoleone Bonaparte",
                    "type": "person",
                    "context": "...surrounding text...",
                    "confidence": "high"
                },
                ...
            ]
        """
        system_prompt = """You are an expert in analyzing historical documents.
Extract named entities from the provided text. Focus on:
- PERSON: Historical figures, authors, individuals
- LOCATION: Cities, countries, regions, geographical places
- ORGANIZATION: Institutions, governments, groups
- DATE: Specific dates, time periods, eras
- EVENT: Historical events, battles, treaties
- ARTIFACT: Historical objects, buildings, monuments

Return ONLY a valid JSON array with this exact structure:
[
    {
        "name": "entity name",
        "type": "person|location|organization|date|event|artifact",
        "context": "surrounding text from document",
        "confidence": "high|medium|low"
    }
]

If no entities found, return an empty array: []
"""

        prompt = f"""Analyze this historical document and extract all relevant entities:

{text[:3000]}

Return only the JSON array, no additional text."""

        try:
            response = await self._make_request(prompt, system_prompt)
            # Extract JSON from response (Claude might add explanation text)
            json_start = response.find("[")
            json_end = response.rfind("]") + 1
            if json_start != -1 and json_end > json_start:
                json_str = response[json_start:json_end]
                entities = json.loads(json_str)
                return entities
            return []
        except json.JSONDecodeError:
            print(f"Failed to parse entities JSON: {response}")
            return []
        except Exception as e:
            print(f"Entity extraction error: {str(e)}")
            return []

    async def generate_summary(self, text: str, length: str = "medium") -> str:
        """
        Generate a summary of the document.

        Args:
            text: Document text
            length: Summary length ("short", "medium", "long")

        Returns:
            Generated summary
        """
        length_instructions = {
            "short": "in 2-3 sentences",
            "medium": "in 1-2 paragraphs",
            "long": "in 3-4 paragraphs with detailed analysis",
        }

        system_prompt = """You are an expert historian analyzing historical documents.
Provide accurate, well-structured summaries that capture the key historical significance."""

        prompt = f"""Summarize this historical document {length_instructions.get(length, 'in 1-2 paragraphs')}:

{text[:4000]}

Focus on:
- Main historical events or topics
- Key figures and their roles
- Historical context and significance
- Important dates and locations

Provide only the summary, no additional commentary."""

        try:
            summary = await self._make_request(prompt, system_prompt)
            return summary.strip()
        except Exception as e:
            print(f"Summary generation error: {str(e)}")
            return "Summary generation failed."

    async def extract_events(self, text: str) -> List[Dict]:
        """
        Extract historical events from text.

        Args:
            text: Text to analyze

        Returns:
            List of extracted events with metadata
        """
        system_prompt = """You are an expert in analyzing historical documents.
Extract historical events from the text. For each event, provide:
- title: Event name
- description: Brief description
- date: Date or period (if mentioned)
- location: Where it occurred (if mentioned)
- participants: Key people/groups involved (as array)
- event_type: Type (battle, treaty, revolution, discovery, etc.)
- significance: Historical importance

Return ONLY a valid JSON array:
[
    {
        "title": "event name",
        "description": "description",
        "date": "date or period",
        "location": "location",
        "participants": ["person1", "person2"],
        "event_type": "type",
        "significance": "why it matters"
    }
]

If no events found, return: []
"""

        prompt = f"""Extract all historical events from this document:

{text[:3000]}

Return only the JSON array."""

        try:
            response = await self._make_request(prompt, system_prompt)
            json_start = response.find("[")
            json_end = response.rfind("]") + 1
            if json_start != -1 and json_end > json_start:
                json_str = response[json_start:json_end]
                events = json.loads(json_str)
                return events
            return []
        except json.JSONDecodeError:
            print(f"Failed to parse events JSON: {response}")
            return []
        except Exception as e:
            print(f"Event extraction error: {str(e)}")
            return []

    async def answer_question(self, question: str, context: str) -> str:
        """
        Answer a question about documents using provided context.

        Args:
            question: User's question
            context: Document context to use for answering

        Returns:
            Answer to the question
        """
        system_prompt = """You are a knowledgeable historian assistant.
Answer questions about historical documents accurately based on the provided context.
If the answer is not in the context, say so clearly.
Cite specific parts of the documents when relevant."""

        prompt = f"""Based on the following historical documents, answer this question:

Question: {question}

Documents:
{context}

Provide a clear, accurate answer based only on the information in these documents.
If the documents don't contain enough information to answer the question, state that clearly."""

        try:
            answer = await self._make_request(prompt, system_prompt)
            return answer.strip()
        except Exception as e:
            print(f"Question answering error: {str(e)}")
            return "I apologize, but I encountered an error while processing your question."
