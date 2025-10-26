#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Scraper for investor_gov → writes Coveo-ready JSON batches (schema identical to Wikimedia indexer)."""
import os, re, time
from common_scraper_lib import fetch_urls_from_sitemaps, parse_page_common, write_batches

OUTPUT_DIR = os.environ.get("OUTPUT_DIR", "output")
BATCH_SIZE = int(os.environ.get("BATCH_SIZE", "100"))
MAX_PAGES  = int(os.environ.get("MAX_INVESTOR_PAGES", "1000"))  # Increased from 300 to 1000
MAX_CHARS_PER_CHUNK = int(os.environ.get("MAX_CHARS_PER_CHUNK", "3500"))

PROJECT = "investor_gov"
LICENSE_NAME = "Public Domain (US Government)"
LICENSE_URL  = "https://www.investor.gov/about-us/policies-disclaimers"

SITEMAPS = ['https://www.investor.gov/sitemap.xml']
INCLUDE = [
    re.compile(r'^https://www\.investor\.gov/[^/]+.*')  # Match all URLs with at least one path segment
]
EXCLUDE = [
    re.compile(r'.*/search.*'),      # Exclude search pages
    re.compile(r'.*/contact.*'),     # Exclude contact forms
    re.compile(r'.*/sitemap.*'),     # Exclude sitemap pages
    re.compile(r'.*/print.*'),       # Exclude print versions
    re.compile(r'.*\.(pdf|doc|docx|xls|xlsx)$', re.IGNORECASE)  # Exclude document files
]

def main():
    print(f"Starting investor.gov indexer...")
    print(f"MAX_PAGES: {MAX_PAGES}")
    print(f"OUTPUT_DIR: {OUTPUT_DIR}")
    print(f"Fetching URLs from sitemap...")
    urls = fetch_urls_from_sitemaps(SITEMAPS, INCLUDE, EXCLUDE, cap=MAX_PAGES)
    print(f"Found {len(urls)} URLs to process")
    docs = []
    for i, u in enumerate(urls):
        print(f"Processing {i+1}/{len(urls)}: {u}")
        parent, sections = parse_page_common(PROJECT, u, LICENSE_NAME, LICENSE_URL, max_chars_per_chunk=MAX_CHARS_PER_CHUNK)
        if not parent:
            print(f"  -> No content extracted")
            continue
        docs.append(parent); docs.extend(sections)
        print(f"  -> Added {1 + len(sections)} documents (total: {len(docs)})")
        time.sleep(0.1)
    print(f"\nCompleted processing {len(urls)} URLs")
    print(f"Total documents created: {len(docs)}")
    print(f"Writing batches to {OUTPUT_DIR}...")
    written = write_batches(docs, OUTPUT_DIR, stem="investor_gov", batch_size=BATCH_SIZE)
    print(f"Batch writing completed!")
    for w in written:
        print("Wrote", w)

if __name__ == "__main__":
    main()
