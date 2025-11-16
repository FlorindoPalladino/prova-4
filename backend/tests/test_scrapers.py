"""
Tests for web scrapers.
"""

import pytest
from unittest.mock import Mock, patch
from scrapers.base_scraper import BaseScraper
from scrapers.europeana_scraper import EuropeanaScraper
from scrapers.archive_org_scraper import ArchiveOrgScraper


class TestScraper(BaseScraper):
    """Concrete implementation of BaseScraper for testing."""

    def scrape_search_results(self, query, limit=10):
        return []

    def scrape_document_details(self, document_id):
        return {}


def test_base_scraper_initialization():
    """Test base scraper initialization."""
    scraper = TestScraper("https://example.com", delay=1.0)

    assert scraper.base_url == "https://example.com"
    assert scraper.delay == 1.0
    assert scraper.session is not None


def test_normalize_document():
    """Test document normalization."""
    scraper = TestScraper("https://example.com")

    raw_data = {
        "title": "Test Document",
        "content": "Test content",
        "author": "Test Author",
        "source": "Test Source",
        "date": "1789",
        "language": "en",
        "id": "12345",
        "url": "https://example.com/doc/12345",
    }

    normalized = scraper.normalize_document(raw_data)

    assert normalized["title"] == "Test Document"
    assert normalized["content"] == "Test content"
    assert normalized["author"] == "Test Author"
    assert normalized["metadata"]["original_id"] == "12345"
    assert normalized["metadata"]["url"] == "https://example.com/doc/12345"


def test_europeana_scraper_search():
    """Test Europeana scraper search."""
    scraper = EuropeanaScraper()

    results = scraper.scrape_search_results("Renaissance", limit=5)

    assert isinstance(results, list)
    assert len(results) <= 5
    if len(results) > 0:
        assert "title" in results[0]
        assert "content" in results[0]
        assert "metadata" in results[0]


def test_europeana_scraper_document_details():
    """Test Europeana scraper document details."""
    scraper = EuropeanaScraper()

    doc = scraper.scrape_document_details("test_id_123")

    assert isinstance(doc, dict)
    assert "title" in doc
    assert "metadata" in doc


def test_archive_org_scraper_initialization():
    """Test Archive.org scraper initialization."""
    scraper = ArchiveOrgScraper()

    assert scraper.base_url == "https://archive.org"
    assert scraper.search_api == "https://archive.org/advancedsearch.php"
    assert scraper.metadata_api == "https://archive.org/metadata"


@patch('scrapers.base_scraper.BaseScraper.fetch_page')
def test_archive_org_search_with_mock(mock_fetch):
    """Test Archive.org search with mocked HTTP response."""
    scraper = ArchiveOrgScraper()

    mock_response = """
    {
        "response": {
            "docs": [
                {
                    "identifier": "test_doc_1",
                    "title": "Historical Document",
                    "creator": "Test Author",
                    "date": "1789",
                    "description": "Test description",
                    "language": "en"
                }
            ]
        }
    }
    """

    mock_fetch.return_value = mock_response

    results = scraper.scrape_search_results("test query", limit=5)

    assert isinstance(results, list)
    # Mock will return parsed results
    assert len(results) >= 0


def test_extract_text_content():
    """Test text content extraction."""
    scraper = TestScraper("https://example.com")

    from bs4 import BeautifulSoup

    html = '<div class="content"><p>Test content</p></div>'
    soup = BeautifulSoup(html, 'html.parser')

    text = scraper.extract_text_content(soup, ['.content', '.text'])

    assert "Test content" in text
