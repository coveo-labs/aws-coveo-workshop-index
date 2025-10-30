#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Scraper for fdic → writes Coveo-ready JSON batches (schema identical to Wikimedia indexer)."""
import os, re, time
from common_scraper_lib import fetch_urls_from_sitemaps, parse_page_common, write_batches

OUTPUT_DIR = os.environ.get("OUTPUT_DIR", "output/fdic")
BATCH_SIZE = int(os.environ.get("BATCH_SIZE", "100"))
MAX_PAGES  = int(os.environ.get("MAX_FDIC_PAGES", "500"))
MAX_CHARS_PER_CHUNK = int(os.environ.get("MAX_CHARS_PER_CHUNK", "3500"))

PROJECT = "fdic"
LICENSE_NAME = "Public Domain (US Government)"
LICENSE_URL  = "https://www.fdic.gov/policies/index.html"

SITEMAPS = [
    'https://www.fdic.gov/sitemap.xml?page=1',
    'https://www.fdic.gov/sitemap.xml?page=2',
    'https://www.fdic.gov/sitemap.xml?page=3'
]
INCLUDE = [
    re.compile(r'^https://www\.fdic\.gov/[^/]+.*'),  # Match all FDIC URLs with at least one path segment
    re.compile(r'^https://www\.fdic\.gov/resources/consumers/.*'),  # Specific consumer resources
    re.compile(r'^https://www\.fdic\.gov/consumer/consumer-news/.*')  # Consumer news
]
EXCLUDE = [
    re.compile(r'.*/search.*'),
    re.compile(r'.*/print.*'),
    re.compile(r'.*\.(pdf|doc|docx|xls|xlsx)$', re.IGNORECASE)
]

def main():
    print(f"Starting FDIC indexer...")
    print(f"MAX_PAGES: {MAX_PAGES}")
    print(f"OUTPUT_DIR: {OUTPUT_DIR}")
    print(f"Fetching URLs from FDIC sitemaps...")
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
    written = write_batches(docs, OUTPUT_DIR, stem="fdic", batch_size=BATCH_SIZE)
    print("Batch writing completed!")
    for w in written:
        print("Wrote", w)

if __name__ == "__main__":
    main()
