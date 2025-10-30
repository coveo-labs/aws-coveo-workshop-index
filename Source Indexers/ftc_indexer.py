#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Scraper for FTC Consumer Advice content → writes Coveo-ready JSON batches."""
import os
import re
import time
from collections import Counter, defaultdict, deque
from typing import Iterable
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup
from bs4 import SoupStrainer

from common_scraper_lib import (
    fetch_urls_from_sitemaps,
    get_text,
    parse_page_common,
    write_batches,
)

OUTPUT_DIR = os.environ.get("OUTPUT_DIR", "output/ftc")
BATCH_SIZE = int(os.environ.get("BATCH_SIZE", "100"))
MAX_PAGES = int(os.environ.get("MAX_FTC_PAGES", "600"))
MAX_CHARS_PER_CHUNK = int(os.environ.get("MAX_CHARS_PER_CHUNK", "3500"))
SITEMAP_MULTIPLIER = int(os.environ.get("FTC_SITEMAP_MULTIPLIER", "5"))
SITEMAP_CAP = min(MAX_PAGES * max(SITEMAP_MULTIPLIER, 1), 2500)

MAX_ALERTS = int(os.environ.get("MAX_FTC_ALERTS", "250"))
MAX_ARTICLES = int(os.environ.get("MAX_FTC_ARTICLES", "200"))
MAX_FEATURES = int(os.environ.get("MAX_FTC_FEATURES", "120"))

PROJECT = "ftc"
LICENSE_NAME = "Public Domain (US Government)"
LICENSE_URL = "https://www.ftc.gov/site-information/open-government"

CONSUMER_DOMAIN = "https://consumer.ftc.gov"

SITEMAPS = [
    f"{CONSUMER_DOMAIN}/sitemap.xml",
]

PRIMARY_SEGMENTS = [
    "articles",
    "consumer-alerts",
    "features",
    "credit-loans-and-debt",
    "credit-loans-debt",
    "identity-theft-and-online-security",
    "identity-theft-online-security",
    "jobs-and-making-money",
    "jobs-making-money",
    "shopping-and-donating",
    "scams",
    "all-scams",
    "phone-scams",
    "gift-card-scams",
    "government-business-impersonators",
    "media",
]

INCLUDE = [
    re.compile(r"^https://consumer\.ftc\.gov/(articles|consumer-alerts|features)(/|$)", re.IGNORECASE),
    re.compile(r"^https://consumer\.ftc\.gov/(credit-loans-and-debt|credit-loans-debt)(/|$)", re.IGNORECASE),
    re.compile(r"^https://consumer\.ftc\.gov/(identity-theft-and-online-security|identity-theft-online-security)(/|$)", re.IGNORECASE),
    re.compile(r"^https://consumer\.ftc\.gov/(jobs-and-making-money|jobs-making-money)(/|$)", re.IGNORECASE),
    re.compile(r"^https://consumer\.ftc\.gov/shopping-and-donating(/|$)", re.IGNORECASE),
    re.compile(r"^https://consumer\.ftc\.gov/(scams|all-scams|phone-scams|gift-card-scams|government-business-impersonators)(/|$)", re.IGNORECASE),
    re.compile(r"^https://consumer\.ftc\.gov/media(/|$)", re.IGNORECASE),
]

EXCLUDE = [
    re.compile(r"/(alertas-para-consumidores|articulos|destacado)(/|$)", re.IGNORECASE),
    re.compile(r"[?&#](share|utm_|fbclid)=", re.IGNORECASE),
    re.compile(r"/search(/|$)", re.IGNORECASE),
    re.compile(r"/rss$", re.IGNORECASE),
    re.compile(r"\.pdf($|[?#])", re.IGNORECASE),
]

CRAWL_SEEDS = [
    f"{CONSUMER_DOMAIN}/",
    f"{CONSUMER_DOMAIN}/articles",
    f"{CONSUMER_DOMAIN}/consumer-alerts",
    f"{CONSUMER_DOMAIN}/features",
    f"{CONSUMER_DOMAIN}/credit-loans-and-debt",
    f"{CONSUMER_DOMAIN}/identity-theft-and-online-security",
    f"{CONSUMER_DOMAIN}/jobs-and-making-money",
    f"{CONSUMER_DOMAIN}/shopping-and-donating",
    f"{CONSUMER_DOMAIN}/scams",
    f"{CONSUMER_DOMAIN}/media",
]

SECTION_LIMITS = {
    "consumer-alerts": MAX_ALERTS,
    "articles": MAX_ARTICLES,
    "features": MAX_FEATURES,
}

NAV_SEGMENTS = set(PRIMARY_SEGMENTS + [""])


def section_key(url: str) -> str:
    parsed = urlparse(url)
    parts = [p for p in parsed.path.split("/") if p]
    return parts[0].lower() if parts else "root"


def is_candidate(url: str) -> bool:
    if not url.startswith(CONSUMER_DOMAIN):
        return False
    if any(rx.search(url) for rx in EXCLUDE):
        return False
    return any(rx.search(url) for rx in INCLUDE)


def should_queue(url: str) -> bool:
    if not url.startswith(CONSUMER_DOMAIN):
        return False
    if any(rx.search(url) for rx in EXCLUDE):
        return False
    key = section_key(url)
    return key in NAV_SEGMENTS or is_candidate(url)


def crawl_ftc_pages(seeds: Iterable[str], cap: int) -> list[str]:
    queue = deque(seeds)
    seen = set(seeds)
    collected: list[str] = []
    strainer = SoupStrainer("a")
    while queue and len(collected) < cap:
        current = queue.popleft()
        html = get_text(current)
        if not html:
            continue
        if is_candidate(current) and current not in collected:
            collected.append(current)
        try:
            soup = BeautifulSoup(html, "html.parser", parse_only=strainer)
        except Exception:
            if os.environ.get("DEBUG_FTC"):
                print(f"Skipping unparsable page: {current}")
            continue
        for anchor in soup.select("a[href]"):
            href = anchor.get("href", "").strip()
            if not href or href.startswith("#"):
                continue
            target = urljoin(current, href)
            if target in seen:
                continue
            if not should_queue(target):
                continue
            seen.add(target)
            queue.append(target)
        time.sleep(0.05)
    return collected[:cap]


def main() -> None:
    sitemap_urls = fetch_urls_from_sitemaps(
        SITEMAPS,
        INCLUDE,
        EXCLUDE,
        cap=SITEMAP_CAP,
    )
    crawl_cap = max(0, MAX_PAGES * 2 - len(sitemap_urls))
    crawled_urls = crawl_ftc_pages(CRAWL_SEEDS, cap=crawl_cap) if crawl_cap else []

    urls: list[str] = []
    seen = set()
    section_counts = defaultdict(int)

    def consider(source: Iterable[str]) -> None:
        for url in source:
            if url in seen:
                continue
            if not is_candidate(url):
                continue
            key = section_key(url)
            limit = SECTION_LIMITS.get(key)
            if limit is not None and section_counts[key] >= limit:
                continue
            seen.add(url)
            section_counts[key] += 1
            urls.append(url)
            if len(urls) >= MAX_PAGES:
                break

    for bucket in (sitemap_urls, crawled_urls):
        consider(bucket)
        if len(urls) >= MAX_PAGES:
            break

    if os.environ.get("DEBUG_FTC"):
        per_section = Counter(section_key(u) for u in urls)
        print(f"Collected {len(urls)} FTC URLs")
        for section, count in per_section.most_common():
            print(f"  {section}: {count}")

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

    for written in write_batches(docs, OUTPUT_DIR, stem="ftc", batch_size=BATCH_SIZE):
        print("Wrote", written)


if __name__ == "__main__":
    main()
