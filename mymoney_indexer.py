#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Scraper for MyMoney.gov financial literacy content → writes Coveo-ready JSON batches."""
import os
import re
import time
from collections import Counter
from urllib.parse import urlparse

from common_scraper_lib import (
    fetch_urls_from_sitemaps,
    parse_page_common,
    write_batches,
)

OUTPUT_DIR = os.environ.get("OUTPUT_DIR", "output/mymoney")
BATCH_SIZE = int(os.environ.get("BATCH_SIZE", "100"))
MAX_PAGES = int(os.environ.get("MAX_MYMONEY_PAGES", "500"))
MAX_CHARS_PER_CHUNK = int(os.environ.get("MAX_CHARS_PER_CHUNK", "3500"))

PROJECT = "mymoney"
LICENSE_NAME = "Public Domain (US Government)"
LICENSE_URL = "https://www.mymoney.gov/"

SITEMAPS = [
    "https://www.mymoney.gov/sitemap.xml",
]

INCLUDE = [
    re.compile(r"^https://www\.mymoney\.gov/?$", re.IGNORECASE),
    re.compile(r"^https://www\.mymoney\.gov/(?!es/)(?!es$).+", re.IGNORECASE),
]

EXCLUDE = [
    re.compile(r"/es(/|$)", re.IGNORECASE),
    re.compile(r"[?&]language=es", re.IGNORECASE),
    re.compile(r"/print(/|$)", re.IGNORECASE),
    re.compile(r"\.(pdf|doc|docx|xls|xlsx)$", re.IGNORECASE),
]


def first_segment(url: str) -> str:
    parsed = urlparse(url)
    parts = [p for p in parsed.path.split("/") if p]
    return parts[0].lower() if parts else "root"


def main() -> None:
    urls = fetch_urls_from_sitemaps(SITEMAPS, INCLUDE, EXCLUDE, cap=MAX_PAGES)

    docs = []
    per_segment = Counter()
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
        per_segment[first_segment(url)] += 1
        time.sleep(0.1)

    if os.environ.get("DEBUG_MYMONEY"):
        print(f"Collected {len(urls)} MyMoney.gov URLs")
        for segment, count in per_segment.most_common():
            print(f"  {segment or 'root'}: {count}")

    for written in write_batches(docs, OUTPUT_DIR, stem="mymoney", batch_size=BATCH_SIZE):
        print("Wrote", written)


if __name__ == "__main__":
    main()
