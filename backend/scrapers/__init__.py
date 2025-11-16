"""
Web scraping package for historical documents.
Modular scrapers for different historical archives.
"""

from scrapers.base_scraper import BaseScraper
from scrapers.europeana_scraper import EuropeanaScraper
from scrapers.archive_org_scraper import ArchiveOrgScraper

__all__ = ["BaseScraper", "EuropeanaScraper", "ArchiveOrgScraper"]
