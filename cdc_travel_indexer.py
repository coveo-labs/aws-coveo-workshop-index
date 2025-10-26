#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Scraper for CDC travel + FAA travel → writes Coveo-ready JSON batches (schema identical to Wikimedia indexer)."""
import os, re, time
from common_scraper_lib import fetch_urls_from_sitemaps, parse_page_common, write_batches

OUTPUT_DIR = os.environ.get("OUTPUT_DIR", "output/cdc_travel")
BATCH_SIZE = int(os.environ.get("BATCH_SIZE", "100"))
MAX_PAGES  = int(os.environ.get("MAX_CDC_PAGES", "500"))  # Increased for additional FAA content
MAX_CHARS_PER_CHUNK = int(os.environ.get("MAX_CHARS_PER_CHUNK", "3500"))

PROJECT = "cdc_travel"
LICENSE_NAME = "Public Domain (US Government)"
LICENSE_URL  = "https://www.cdc.gov/other/agencymaterials.html"

SITEMAPS = [
    'https://wwwnc.cdc.gov/sitemap.xml',
    'https://wwwnc.cdc.gov/travel/sitemap.xml',
    'https://www.faa.gov/sitemap.xml?page=3',
    'https://www.faa.gov/sitemap.xml?page=4',
    'https://www.faa.gov/sitemap.xml?page=5',
    'https://www.faa.gov/sitemap.xml?page=6',
    'https://www.faa.gov/sitemap.xml?page=7',
    'https://www.faa.gov/sitemap.xml?page=8'
]

# Manual FAA travel URLs to supplement sitemap content
MANUAL_FAA_URLS = [
    'https://www.faa.gov/travelers',
    'https://www.faa.gov/travelers/airline_passengers',
    'https://www.faa.gov/travelers/passenger_travel',
    'https://www.faa.gov/travelers/airline_passengers/fly_rights',
    'https://www.faa.gov/travelers/security',
    'https://www.faa.gov/hazmat/safecargo',
    'https://www.faa.gov/travelers/airline_passengers/carry_on',
    'https://www.faa.gov/about/office_org/headquarters_offices/ato/service_units/operations/airports_security'
]
INCLUDE = [
    re.compile(r'^https://wwwnc\.cdc\.gov/travel/destinations/.*'),
    re.compile(r'^https://wwwnc\.cdc\.gov/travel/page/.*'),
    re.compile(r'^https://www\.faa\.gov/travelers/.*'),
    re.compile(r'^https://www\.faa\.gov/travel/.*'),
    re.compile(r'^https://www\.faa\.gov/.*passenger.*'),
    re.compile(r'^https://www\.faa\.gov/.*safety.*travel.*'),
    re.compile(r'^https://www\.faa\.gov/.*airport.*passenger.*')
]
EXCLUDE = [
    re.compile(r'.*\.(pdf|doc|docx|xls|xlsx|ppt|pptx)$', re.IGNORECASE),
    re.compile(r'.*/search.*'),
    re.compile(r'.*/print.*'),
    re.compile(r'.*\.faa\.gov/.*media.*\.pdf.*', re.IGNORECASE)
]

def main():
    print(f"Starting CDC Travel + FAA indexer...")
    print(f"MAX_PAGES: {MAX_PAGES}")
    print(f"OUTPUT_DIR: {OUTPUT_DIR}")
    print(f"Fetching URLs from CDC and FAA sitemaps...")
    urls = fetch_urls_from_sitemaps(SITEMAPS, INCLUDE, EXCLUDE, cap=MAX_PAGES - len(MANUAL_FAA_URLS))
    
    # Add manual FAA URLs
    print(f"Adding {len(MANUAL_FAA_URLS)} manual FAA travel URLs...")
    urls.extend(MANUAL_FAA_URLS)
    print(f"Found {len(urls)} total URLs to process")
    
    # Show breakdown by domain
    cdc_urls = [u for u in urls if 'cdc.gov' in u]
    faa_urls = [u for u in urls if 'faa.gov' in u]
    print(f"  CDC URLs: {len(cdc_urls)}")
    print(f"  FAA URLs: {len(faa_urls)}")
    
    docs = []
    for i, u in enumerate(urls):
        print(f"Processing {i+1}/{len(urls)}: {u}")
        parent, sections = parse_page_common(PROJECT, u, LICENSE_NAME, LICENSE_URL, max_chars_per_chunk=MAX_CHARS_PER_CHUNK)
        if not parent:
            print(f"  -> No content extracted")
            continue
        docs.append(parent); docs.extend(sections)
        print(f"  -> Added {1 + len(sections)} documents (total: {len(docs)})")
        if len(docs) >= MAX_PAGES * 4:
            break
        time.sleep(0.1)
    
    print(f"\nCompleted processing {len(urls)} URLs")
    print(f"Total documents created: {len(docs)}")
    written = write_batches(docs, OUTPUT_DIR, stem="cdc_travel", batch_size=BATCH_SIZE)
    for w in written:
        print("Wrote", w)

if __name__ == "__main__":
    main()
