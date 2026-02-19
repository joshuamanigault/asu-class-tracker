"""Standalone test script for the ASU class scraper.

Usage:
    python test_scraper.py <course_id> <term>

Example:
    python test_scraper.py 12345 2261

Term format: 2YYX where YY = last two digits of year, X = semester
    1 = Spring, 4 = Summer, 7 = Fall
    e.g. 2261 = Spring 2026, 2267 = Fall 2026
"""

import asyncio
import json
import sys

from scraper.class_scraper import parse_classes, ScrapeError


async def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)

    try:
        course_id = int(sys.argv[1])
        term = int(sys.argv[2])
    except ValueError:
        print("Error: course_id and term must be integers.")
        print(__doc__)
        sys.exit(1)

    print(f"Scraping ASU catalog for course_id={course_id}, term={term}...")
    print("(This may take a few seconds while Chromium loads the page)\n")

    try:
        results = await parse_classes(course_id, term)
        print(f"Found {len(results)} class section(s):\n")
        print(json.dumps(results, indent=2))
    except ScrapeError as e:
        print(f"Scrape error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
