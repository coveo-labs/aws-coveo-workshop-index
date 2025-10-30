#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Scraper for OCC consumer content → writes Coveo-ready JSON batches."""
import os, re, time
from common_scraper_lib import fetch_urls_from_sitemaps, parse_page_common, write_batches

OUTPUT_DIR = os.environ.get("OUTPUT_DIR", "output/occ")
BATCH_SIZE = int(os.environ.get("BATCH_SIZE", "100"))
MAX_PAGES = int(os.environ.get("MAX_OCC_PAGES", "500"))
MAX_CHARS_PER_CHUNK = int(os.environ.get("MAX_CHARS_PER_CHUNK", "3500"))

PROJECT = "occ"
LICENSE_NAME = "Public Domain (US Government)"
LICENSE_URL = "https://occ.treas.gov/foia/index-foia.html"

SITEMAPS = ["https://www.occ.gov/sitemap.xml"]
INCLUDE = [
    re.compile(r"^https://www\.occ\.gov/topics/consumers-and-communities/.*"),
    re.compile(r"^https://www\.occ\.gov/news-issuances/.*"),
    re.compile(r"^https://www\.occ\.gov/help-center/.*"),
]
EXCLUDE = [
    re.compile(r".*/search.*"),
    re.compile(r".*/print.*"),
    re.compile(r".*\.(pdf|doc|docx|xls|xlsx)$", re.IGNORECASE),
]

def main():
    urls = fetch_urls_from_sitemaps(SITEMAPS, INCLUDE, EXCLUDE, cap=MAX_PAGES)
    docs = []
    for url in urls:
        parent, sections = parse_page_common(
            PROJECT,
            url,
            LICENSE_NAME,
            LICENSE_URL,
            max_chars_per_chunk=MAX_CHARS_PER_CHUNK,
        )
        if not parent:
            continue
        docs.append(parent)
        docs.extend(sections)
        time.sleep(0.1)
    for written in write_batches(docs, OUTPUT_DIR, stem="occ", batch_size=BATCH_SIZE):
        print("Wrote", written)
if __name__ == "__main__":
    main()
