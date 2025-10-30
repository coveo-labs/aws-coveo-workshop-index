#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Scraper for IRS consumer tax guidance → writes Coveo-ready JSON batches."""
import os, re, time
from common_scraper_lib import fetch_urls_from_sitemaps, parse_page_common, write_batches

OUTPUT_DIR = os.environ.get("OUTPUT_DIR", "output/irs")
BATCH_SIZE = int(os.environ.get("BATCH_SIZE", "100"))
MAX_PAGES = int(os.environ.get("MAX_IRS_PAGES", "1000"))
MAX_CHARS_PER_CHUNK = int(os.environ.get("MAX_CHARS_PER_CHUNK", "3500"))

PROJECT = "irs"
LICENSE_NAME = "Public Domain (US Government)"
LICENSE_URL = "https://www.irs.gov/privacy-policy"

SITEMAPS = [
    "https://www.irs.gov/sitemap.xml?page=7",
    "https://www.irs.gov/sitemap.xml?page=8",
    "https://www.irs.gov/sitemap.xml?page=9",
    "https://www.irs.gov/sitemap.xml?page=10",
    "https://www.irs.gov/sitemap.xml?page=11",
    "https://www.irs.gov/sitemap.xml?page=12",
]
INCLUDE = [
    re.compile(r"^https://www\.irs\.gov/newsroom/.*"),
    re.compile(r"^https://www\.irs\.gov/credits-deductions/.*"),
    re.compile(r"^https://www\.irs\.gov/filing/.*"),
    re.compile(r"^https://www\.irs\.gov/refunds/.*"),
    re.compile(r"^https://www\.irs\.gov/taxtopics/.*"),
]
EXCLUDE = [
    re.compile(r".*/search.*"),
    re.compile(r".*/print.*"),
    re.compile(r".*\.(pdf|doc|docx|xls|xlsx)$", re.IGNORECASE),
    re.compile(r"/(es|zh-hans|zh-hant|ko|ru|vi|ht|pt|de|ja)/", re.IGNORECASE),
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
    for written in write_batches(docs, OUTPUT_DIR, stem="irs", batch_size=BATCH_SIZE):
        print("Wrote", written)


if __name__ == "__main__":
    main()
