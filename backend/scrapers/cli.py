"""
Command-line interface for running scrapers.
Useful for batch importing historical documents.
"""

import argparse
import sys
import os

# Add parent directory to path to import app modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from scrapers.europeana_scraper import EuropeanaScraper
from scrapers.archive_org_scraper import ArchiveOrgScraper
import json


def main():
    """Main CLI function."""
    parser = argparse.ArgumentParser(
        description="Scrape historical documents from various archives"
    )
    parser.add_argument(
        "source",
        choices=["europeana", "archive_org"],
        help="Archive source to scrape from",
    )
    parser.add_argument(
        "query",
        help="Search query (e.g., 'Italian Renaissance', 'World War I')",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=10,
        help="Maximum number of results (default: 10)",
    )
    parser.add_argument(
        "--output",
        help="Output JSON file (default: print to stdout)",
    )
    parser.add_argument(
        "--api-key",
        help="API key for Europeana (if using Europeana)",
    )

    args = parser.parse_args()

    # Initialize scraper
    if args.source == "europeana":
        scraper = EuropeanaScraper(api_key=args.api_key)
    elif args.source == "archive_org":
        scraper = ArchiveOrgScraper()
    else:
        print(f"Unknown source: {args.source}")
        return

    # Perform search
    print(f"Searching {args.source} for: {args.query}")
    results = scraper.scrape_search_results(args.query, args.limit)

    # Output results
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print(f"\nResults saved to {args.output}")
    else:
        print("\nResults:")
        print(json.dumps(results, indent=2, ensure_ascii=False))

    print(f"\nFound {len(results)} documents")


if __name__ == "__main__":
    main()
