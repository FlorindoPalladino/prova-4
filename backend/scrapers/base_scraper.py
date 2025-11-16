"""
Base scraper class providing common functionality for all scrapers.
All specific scrapers should inherit from this class.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Optional
import requests
from bs4 import BeautifulSoup
import time
from tenacity import retry, stop_after_attempt, wait_exponential


class BaseScraper(ABC):
    """
    Abstract base class for historical document scrapers.

    Provides common functionality:
    - HTTP requests with retry logic
    - HTML parsing
    - Rate limiting
    - Data normalization
    """

    def __init__(self, base_url: str, delay: float = 1.0):
        """
        Initialize scraper.

        Args:
            base_url: Base URL of the archive
            delay: Delay between requests in seconds (rate limiting)
        """
        self.base_url = base_url
        self.delay = delay
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "HistoricalDocsBot/1.0 (Educational Research)"
        })

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    def fetch_page(self, url: str) -> Optional[str]:
        """
        Fetch a web page with retry logic.

        Args:
            url: URL to fetch

        Returns:
            HTML content or None if failed
        """
        try:
            time.sleep(self.delay)  # Rate limiting
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            print(f"Error fetching {url}: {str(e)}")
            return None

    def parse_html(self, html: str) -> BeautifulSoup:
        """
        Parse HTML content.

        Args:
            html: HTML string

        Returns:
            BeautifulSoup object
        """
        return BeautifulSoup(html, 'lxml')

    @abstractmethod
    def scrape_search_results(self, query: str, limit: int = 10) -> List[Dict]:
        """
        Search for documents matching query.

        Args:
            query: Search query
            limit: Maximum number of results

        Returns:
            List of document metadata dictionaries
        """
        pass

    @abstractmethod
    def scrape_document_details(self, document_id: str) -> Dict:
        """
        Get detailed information about a specific document.

        Args:
            document_id: Document identifier

        Returns:
            Document metadata dictionary
        """
        pass

    def normalize_document(self, raw_data: Dict) -> Dict:
        """
        Normalize scraped data to standard format.

        Args:
            raw_data: Raw scraped data

        Returns:
            Normalized document data matching our schema
        """
        return {
            "title": raw_data.get("title", "Untitled"),
            "content": raw_data.get("content", ""),
            "author": raw_data.get("author"),
            "source": raw_data.get("source"),
            "historical_date": raw_data.get("date"),
            "language": raw_data.get("language", "it"),
            "metadata": {
                "original_id": raw_data.get("id"),
                "url": raw_data.get("url"),
                "archive": raw_data.get("archive"),
                "collection": raw_data.get("collection"),
                "scrape_date": time.strftime("%Y-%m-%d"),
            },
        }

    def extract_text_content(self, soup: BeautifulSoup, selectors: List[str]) -> str:
        """
        Extract text content using CSS selectors.

        Args:
            soup: BeautifulSoup object
            selectors: List of CSS selectors to try

        Returns:
            Extracted text
        """
        for selector in selectors:
            element = soup.select_one(selector)
            if element:
                return element.get_text(strip=True, separator="\n")
        return ""

    def extract_metadata_field(
        self, soup: BeautifulSoup, selectors: List[str]
    ) -> Optional[str]:
        """
        Extract a metadata field using multiple selectors.

        Args:
            soup: BeautifulSoup object
            selectors: List of CSS selectors to try

        Returns:
            Extracted field value or None
        """
        for selector in selectors:
            element = soup.select_one(selector)
            if element:
                return element.get_text(strip=True)
        return None
