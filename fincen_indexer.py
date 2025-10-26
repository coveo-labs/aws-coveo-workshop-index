#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Scraper for FinCEN advisories and BOI guidance → writes Coveo-ready JSON batches."""
import os, re, time
from common_scraper_lib import fetch_urls_from_sitemaps, parse_page_common, write_batches

OUTPUT_DIR = os.environ.get("OUTPUT_DIR", "output/fincen")
BATCH_SIZE = int(os.environ.get("BATCH_SIZE", "100"))
MAX_PAGES = int(os.environ.get("MAX_FINCEN_PAGES", "500"))
MAX_CHARS_PER_CHUNK = int(os.environ.get("MAX_CHARS_PER_CHUNK", "3500"))

PROJECT = "fincen"
LICENSE_NAME = "Public Domain (US Government)"
LICENSE_URL = "https://www.fincen.gov/about/contact-us/freedom-information-act-foia"

SITEMAPS = [
    "https://www.fincen.gov/sitemap.xml?page=1",
    "https://www.fincen.gov/sitemap.xml?page=2",
]
INCLUDE = [
    re.compile(r"^https://www\.fincen\.gov/resources/advisories.*"),
    re.compile(r"^https://www\.fincen\.gov/resources/boi/.*"),
    re.compile(r"^https://www\.fincen\.gov/news/news-releases/.*"),
    re.compile(r"^https://www\.fincen\.gov/news-room/.*"),
    re.compile(r"^https://www\.fincen\.gov/faqs/.*"),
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
    for written in write_batches(docs, OUTPUT_DIR, stem="fincen", batch_size=BATCH_SIZE):
        print("Wrote", written)


if __name__ == "__main__":
    main()
