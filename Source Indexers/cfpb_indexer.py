#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Scraper for cfpb → writes Coveo-ready JSON batches (schema identical to Wikimedia indexer)."""
import os
import re
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
COMMON_LIB_DIR = REPO_ROOT / "Common Libraries"
if str(COMMON_LIB_DIR) not in sys.path:
    sys.path.insert(0, str(COMMON_LIB_DIR))

from common_scraper_lib import fetch_urls_from_sitemaps, parse_page_common, write_batches  # type: ignore[import]

OUTPUT_DIR = os.environ.get("OUTPUT_DIR", "output/cfpb")
BATCH_SIZE = int(os.environ.get("BATCH_SIZE", "100"))
MAX_PAGES  = int(os.environ.get("MAX_CFPB_PAGES", "300"))
MAX_CHARS_PER_CHUNK = int(os.environ.get("MAX_CHARS_PER_CHUNK", "3500"))

PROJECT = "cfpb"
LICENSE_NAME = "Public Domain (US Government)"
LICENSE_URL  = "https://www.consumerfinance.gov/accessibility/"

SITEMAPS = ['https://www.consumerfinance.gov/sitemap.xml']
INCLUDE = [
    re.compile(r'^https://www\.consumerfinance\.gov/(ask-cfpb/.*|consumer-tools/.*|rules-policy/.*|data-research/.*)')
]
EXCLUDE = [re.compile(r'/es/')]  # Skip Spanish if you want English-only demo

def main():
    urls = fetch_urls_from_sitemaps(SITEMAPS, INCLUDE, EXCLUDE, cap=MAX_PAGES)
    docs = []
    for u in urls:
        parent, sections = parse_page_common(PROJECT, u, LICENSE_NAME, LICENSE_URL, max_chars_per_chunk=MAX_CHARS_PER_CHUNK)
        if not parent:
            continue
        docs.append(parent); docs.extend(sections)
        if len(docs) >= MAX_PAGES * 4:
            break
        time.sleep(0.1)
    written = write_batches(docs, OUTPUT_DIR, stem="cfpb", batch_size=BATCH_SIZE)
    for w in written:
        print("Wrote", w)

if __name__ == "__main__":
    main()
