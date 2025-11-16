"""
Scraper for Internet Archive (archive.org).
The Internet Archive contains millions of historical documents, books, and texts.
"""

from typing import List, Dict
from scrapers.base_scraper import BaseScraper
import json


class ArchiveOrgScraper(BaseScraper):
    """
    Scraper for Internet Archive historical documents.

    Uses Internet Archive's public APIs.
    API docs: https://archive.org/developers/
    """

    def __init__(self):
        """Initialize Archive.org scraper."""
        super().__init__(base_url="https://archive.org", delay=1.5)
        self.search_api = "https://archive.org/advancedsearch.php"
        self.metadata_api = "https://archive.org/metadata"

    def scrape_search_results(self, query: str, limit: int = 10) -> List[Dict]:
        """
        Search Internet Archive for historical documents.

        Args:
            query: Search query
            limit: Maximum results

        Returns:
            List of document metadata
        """
        print(f"Searching Internet Archive for: {query}")

        # Build search query for historical texts
        # Focus on texts with specific mediatype
        search_query = f"{query} AND mediatype:texts"

        params = {
            "q": search_query,
            "fl[]": ["identifier", "title", "creator", "date", "description", "language"],
            "rows": limit,
            "page": 1,
            "output": "json",
        }

        try:
            html = self.fetch_page(self.search_api + "?" + "&".join(
                f"{k}={v}" if not isinstance(v, list) else "&".join(f"{k}={x}" for x in v)
                for k, v in params.items()
            ))

            if html:
                data = json.loads(html)
                results = []

                for item in data.get("response", {}).get("docs", []):
                    doc_data = {
                        "id": item.get("identifier"),
                        "title": item.get("title", "Untitled"),
                        "author": item.get("creator", "Unknown"),
                        "date": item.get("date"),
                        "source": "Internet Archive",
                        "archive": "archive.org",
                        "collection": "texts",
                        "url": f"https://archive.org/details/{item.get('identifier')}",
                        "language": item.get("language", "unknown"),
                        "content": item.get("description", ""),
                    }
                    results.append(self.normalize_document(doc_data))

                return results
            return []

        except Exception as e:
            print(f"Error scraping Archive.org search: {str(e)}")
            return []

    def scrape_document_details(self, document_id: str) -> Dict:
        """
        Get detailed metadata for a specific Archive.org item.

        Args:
            document_id: Archive.org identifier

        Returns:
            Detailed document metadata
        """
        print(f"Fetching Archive.org document: {document_id}")

        metadata_url = f"{self.metadata_api}/{document_id}"

        try:
            html = self.fetch_page(metadata_url)
            if html:
                data = json.loads(html)
                metadata = data.get("metadata", {})
                files = data.get("files", [])

                # Find text file
                text_file = None
                for f in files:
                    if f.get("name", "").endswith("_djvu.txt") or f.get("format") == "DjVuTXT":
                        text_file = f.get("name")
                        break

                doc_data = {
                    "id": document_id,
                    "title": metadata.get("title", "Untitled"),
                    "author": metadata.get("creator", "Unknown"),
                    "date": metadata.get("date"),
                    "source": "Internet Archive",
                    "archive": "archive.org",
                    "url": f"https://archive.org/details/{document_id}",
                    "language": metadata.get("language", "unknown"),
                    "content": metadata.get("description", ""),
                    "collection": metadata.get("collection", []),
                    "subjects": metadata.get("subject", []),
                    "text_file_url": f"https://archive.org/download/{document_id}/{text_file}" if text_file else None,
                }

                return self.normalize_document(doc_data)

            return {}

        except Exception as e:
            print(f"Error fetching Archive.org document details: {str(e)}")
            return {}

    def download_full_text(self, document_id: str) -> str:
        """
        Download full text of a document if available.

        Args:
            document_id: Archive.org identifier

        Returns:
            Full text content
        """
        details = self.scrape_document_details(document_id)
        text_url = details.get("metadata", {}).get("text_file_url")

        if text_url:
            try:
                text_content = self.fetch_page(text_url)
                return text_content if text_content else ""
            except Exception as e:
                print(f"Error downloading full text: {str(e)}")
                return ""

        return ""
