#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Scraper for Federal Reserve consumer education content → writes Coveo-ready JSON batches."""
import os, re, time
from collections import deque
from urllib.parse import urljoin

from bs4 import BeautifulSoup
from bs4 import SoupStrainer

from common_scraper_lib import get_text, parse_page_common, write_batches

OUTPUT_DIR = os.environ.get("OUTPUT_DIR", "output/frb")
BATCH_SIZE = int(os.environ.get("BATCH_SIZE", "100"))
MAX_PAGES = int(os.environ.get("MAX_FRB_PAGES", "500"))
MAX_CHARS_PER_CHUNK = int(os.environ.get("MAX_CHARS_PER_CHUNK", "3500"))

PROJECT = "frb"
LICENSE_NAME = "Public Domain (US Government)"
LICENSE_URL = "https://www.federalreserve.gov/foia/about_foia.htm"

OUTPUT_SEEDS = [
    "https://www.federalreserve.gov/consumerscommunities.htm",
    "https://www.federalreserve.gov/education.htm",
    "https://www.federalreserve.gov/consumerinfo.htm",
]
START_URLS = OUTPUT_SEEDS + ["https://www.federalreserve.gov/sitemap.htm"]
ALLOWED_PREFIXES = [
    "https://www.federalreserve.gov/consumerscommunities/",
    "https://www.federalreserve.gov/education/",
    "https://www.federalreserve.gov/consumerinfo/",
]
WHITELIST_ALWAYS = set(OUTPUT_SEEDS)
EXCLUDE = [
    re.compile(r".*/search.*"),
    re.compile(r".*/print.*"),
    re.compile(r".*\.(pdf|doc|docx|xls|xlsx|zip)$", re.IGNORECASE),
]

# Breadth-first crawl because the site no longer exposes an XML sitemap for these sections.
def collect_urls(start_urls, allowed_prefixes, exclude_patterns, cap):
    queue = deque(start_urls)
    seen = set(start_urls)
    collected = []
    while queue and len(collected) < cap:
        current = queue.popleft()
        if any(rx.search(current) for rx in exclude_patterns):
            continue
        html = get_text(current)
        if not html:
            continue
        is_allowed = any(current.startswith(prefix) for prefix in allowed_prefixes) or current in WHITELIST_ALWAYS
        if is_allowed and current not in collected:
            collected.append(current)
        try:
            soup = BeautifulSoup(html, "html.parser", parse_only=SoupStrainer("a"))
        except Exception:
            if os.environ.get("DEBUG_FRB"):
                print(f"Skipping unparsable page: {current}")
            continue
        for anchor in soup.select("a[href]"):
            href = anchor.get("href", "").strip()
            if not href or href.startswith("#"):
                continue
            lower = href.lower()
            if lower.startswith("mailto:") or lower.startswith("javascript:"):
                continue
            target = urljoin(current, href)
            if not any(target.startswith(prefix) for prefix in allowed_prefixes):
                continue
            if any(rx.search(target) for rx in exclude_patterns):
                continue
            if target not in seen:
                seen.add(target)
                queue.append(target)
        time.sleep(0.05)
    return collected[:cap]


def main():
    urls = collect_urls(START_URLS, ALLOWED_PREFIXES, EXCLUDE, cap=MAX_PAGES)
    if os.environ.get("DEBUG_FRB"):
        print(f"Collected {len(urls)} urls")
    docs = []
    for url in urls:
        try:
            parent, sections = parse_page_common(
                PROJECT,
                url,
                LICENSE_NAME,
                LICENSE_URL,
                max_chars_per_chunk=MAX_CHARS_PER_CHUNK,
            )
        except Exception as exc:
            if os.environ.get("DEBUG_FRB"):
                print(f"Skipping {url} due to parse error: {exc}")
            continue
        if not parent:
            continue
        docs.append(parent)
        docs.extend(sections)
        time.sleep(0.1)
    if os.environ.get("DEBUG_FRB"):
        print(f"Preparing {len(docs)} documents")
    for written in write_batches(docs, OUTPUT_DIR, stem="frb", batch_size=BATCH_SIZE):
        print("Wrote", written)


if __name__ == "__main__":
    main()
