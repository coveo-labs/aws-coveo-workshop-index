#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Scraper for NCUA and MyCreditUnion content → writes Coveo-ready JSON batches."""
import os, re, time
from collections import Counter, deque, defaultdict
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup
from bs4 import SoupStrainer

from common_scraper_lib import fetch_urls_from_sitemaps, get_text, parse_page_common, write_batches

OUTPUT_DIR = os.environ.get("OUTPUT_DIR", "output/ncua")
BATCH_SIZE = int(os.environ.get("BATCH_SIZE", "100"))
MAX_PAGES = int(os.environ.get("MAX_NCUA_PAGES", "1000"))
MAX_CHARS_PER_CHUNK = int(os.environ.get("MAX_CHARS_PER_CHUNK", "3500"))
MAX_MYCU_PAGES = int(os.environ.get("MAX_MYCU_PAGES", "120"))

PROJECT = "ncua"
LICENSE_NAME = "Public Domain (US Government)"
LICENSE_URL = "https://ncua.gov/open"

SITEMAPS = [
    "https://ncua.gov/sitemap.xml",
    "https://www.ncua.gov/sitemap.xml",
    "https://mycreditunion.gov/sitemap.xml",
]
INCLUDE = [
    re.compile(r"^https://(www\.)?ncua\.gov/consumers?/.*", re.IGNORECASE),
    re.compile(r"^https://(www\.)?ncua\.gov/.*/consumer[^/]*.*", re.IGNORECASE),
    re.compile(r"^https://mycreditunion\.gov/(?!sites/default/static-files/).*", re.IGNORECASE),
]
EXCLUDE = [
    re.compile(r".*/search.*"),
    re.compile(r".*/print.*"),
    re.compile(r".*\.(pdf|doc|docx|xls|xlsx)(?:$|[?#].*)", re.IGNORECASE),
    re.compile(r".*/static-files/.*", re.IGNORECASE),
]

CRAWL_SEEDS = [
    "https://ncua.gov/consumers",
    "https://ncua.gov/consumers/share-insurance-coverage",
    "https://ncua.gov/consumers/consumer-assistance-center/ncuas-consumer-assistance-center-faqs",
    "https://ncua.gov/regulation-supervision/regulatory-compliance-resources/consumer-compliance-regulatory-resources",
    "https://ncua.gov/regulation-supervision/manuals-guides/federal-consumer-financial-protection-guide",
]


HOST_LIMITS = {
    "mycreditunion.gov": MAX_MYCU_PAGES,
    "www.mycreditunion.gov": MAX_MYCU_PAGES,
}


def host_key(url: str) -> str:
    netloc = urlparse(url).netloc.lower()
    return netloc[4:] if netloc.startswith("www.") else netloc


def is_ncua_consumer(url: str) -> bool:
    if not url.startswith(("https://ncua.gov", "https://www.ncua.gov")):
        return False
    if any(rx.search(url) for rx in EXCLUDE):
        return False
    lower = url.lower()
    if lower.startswith("https://ncua.gov/consumers"):
        return True
    return "consumer" in lower


def crawl_ncua_pages(seeds, cap: int) -> list:
    queue = deque(seeds)
    seen = set(seeds)
    collected = []
    while queue and len(collected) < cap:
        current = queue.popleft()
        html = get_text(current)
        if not html:
            continue
        if is_ncua_consumer(current) and current not in collected:
            collected.append(current)
        try:
            soup = BeautifulSoup(html, "html.parser", parse_only=SoupStrainer("a"))
        except Exception:
            if os.environ.get("DEBUG_NCUA"):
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
            if target in seen:
                continue
            if not target.startswith(("https://ncua.gov", "https://www.ncua.gov")):
                continue
            if not is_ncua_consumer(target):
                continue
            seen.add(target)
            queue.append(target)
        time.sleep(0.05)
    return collected[:cap]

def main():
    sitemap_urls = fetch_urls_from_sitemaps(SITEMAPS, INCLUDE, EXCLUDE, cap=MAX_PAGES)
    crawl_cap = max(0, MAX_PAGES - len(sitemap_urls))
    crawled_urls = crawl_ncua_pages(CRAWL_SEEDS, cap=crawl_cap) if crawl_cap else []

    seen = set()
    urls = []
    host_counts = defaultdict(int)
    for source in (sitemap_urls, crawled_urls):
        for url in source:
            if url in seen:
                continue
            host = host_key(url)
            limit = HOST_LIMITS.get(host)
            if limit and host_counts[host] >= limit:
                continue
            seen.add(url)
            urls.append(url)
            host_counts[host] += 1
            if len(urls) >= MAX_PAGES:
                break
        if len(urls) >= MAX_PAGES:
            break

    if os.environ.get("DEBUG_NCUA"):
        per_host = Counter(host_key(u) for u in urls)
        print(f"Collected {len(urls)} URLs")
        print("Host distribution:")
        for host, count in per_host.most_common():
            print(f"  {host}: {count}")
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
    for written in write_batches(docs, OUTPUT_DIR, stem="ncua", batch_size=BATCH_SIZE):
        print("Wrote", written)


if __name__ == "__main__":
    main()
