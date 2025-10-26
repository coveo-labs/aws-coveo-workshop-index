#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Common helpers for gov/open-site scrapers that emit Coveo-ready JSON
Schema matches wikimedia_to_coveo_indexer.py outputs exactly.
"""
import os, re, time, json, hashlib
from pathlib import Path
from typing import List, Dict, Optional, Tuple
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

USER_AGENT = os.environ.get("USER_AGENT", "Coveo-Gov-Scraper/1.0 (+contact@example.com)")
session = requests.Session()
session.headers.update({"User-Agent": USER_AGENT})

def get_text(url: str, retries: int=3, backoff: float=0.3) -> Optional[str]:
    for i in range(retries):
        try:
            r = session.get(url, timeout=30)
            if r.status_code == 200:
                encoding = r.encoding or "utf-8"
                try:
                    return r.content.decode(encoding, errors="ignore")
                except LookupError:
                    return r.content.decode("utf-8", errors="ignore")
            if r.status_code in (403, 404):
                return None
        except Exception:
            pass
        time.sleep(backoff * (i + 1))
    return None

def get_xml(url: str, retries: int=3, backoff: float=0.3) -> Optional[str]:
    return get_text(url, retries, backoff)

def fetch_urls_from_sitemaps(sitemap_urls: List[str], include: List[re.Pattern],
                             exclude: List[re.Pattern], cap: int=300) -> List[str]:
    urls, seen = [], set()
    def parse_sitemap(xml_text: str):
        soup = BeautifulSoup(xml_text, "xml")
        return [loc.get_text(strip=True) for loc in soup.find_all("loc")]
    q = list(sitemap_urls)
    while q and len(urls) < cap:
        sm = q.pop(0)
        xml = get_xml(sm)
        if not xml:
            continue
        locs = parse_sitemap(xml)
        # If looks like a sitemap index, enqueue children.
        if any(l.endswith(".xml") for l in locs) and len(locs) < 5000:
            for l in locs:
                if l not in seen and l.startswith("http"):
                    seen.add(l); q.append(l)
            continue
        for u in locs:
            if u in seen: 
                continue
            seen.add(u)
            if any(rx.search(u) for rx in include) and not any(rx.search(u) for rx in exclude):
                urls.append(u)
                if len(urls) >= cap:
                    break
    return urls[:cap]

def strip_html_to_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for sel in ["script","style","nav","header","footer","noscript"]:
        for el in soup.select(sel):
            el.decompose()
    main = soup.find(["article","main"]) or soup
    text = main.get_text("\n", strip=True)
    return re.sub(r"\n{3,}", "\n\n", text)

def split_into_sections(html: str) -> List[Tuple[str,str,str]]:
    soup = BeautifulSoup(html, "html.parser")
    root = soup.find(["article","main"]) or soup
    sections = []
    current_head, buf = None, []
    def flush():
        nonlocal sections, current_head, buf
        if current_head and buf:
            body = "\n".join(buf).strip()
            if body:
                anchor = re.sub(r"[^a-z0-9\-]+", "-", current_head.lower()).strip("-")
                sections.append((current_head, anchor, body))
        buf = []
    for el in root.find_all(["h2","h3","p","ul","ol","table","blockquote","pre","dl"]):
        t = el.name.lower()
        if t in ("h2","h3"):
            flush()
            current_head = el.get_text(" ", strip=True)
        else:
            txt = el.get_text(" ", strip=True)
            if txt:
                buf.append(txt)
    flush()
    return sections

def chunk_text(text: str, max_chars: int=3500) -> List[str]:
    if not text:
        return []
    parts = [p.strip() for p in text.split("\n") if p.strip()]
    chunks, cur, n = [], [], 0
    for p in parts:
        if n + len(p) + 1 > max_chars:
            if cur:
                chunks.append("\n".join(cur))
            cur, n = [p], len(p) + 1
        else:
            cur.append(p); n += len(p) + 1
    if cur:
        chunks.append("\n".join(cur))
    return chunks

def extract_meta(soup: BeautifulSoup, names: List[str]) -> Optional[str]:
    for n in names:
        tag = soup.find("meta", attrs={"name": n}) or soup.find("meta", attrs={"property": n})
        if tag and tag.get("content"):
            return tag["content"].strip()
    return None

def parse_page_common(project: str, url: str, license_name: str, license_url: str,
                      max_chars_per_chunk: int=3500) -> Tuple[Dict, List[Dict]]:
    html = get_text(url)
    if not html:
        return None, []
    soup = BeautifulSoup(html, "html.parser")
    title = (soup.title.get_text(strip=True) if soup.title else "") \
            or extract_meta(soup, ["og:title","twitter:title"]) or url
    desc  = extract_meta(soup, ["description","og:description","twitter:description"]) or None
    pub   = extract_meta(soup, ["article:published_time","date","dc.date","dc.Date"])
    ogimg = extract_meta(soup, ["og:image","twitter:image"])

    body_text = strip_html_to_text(html)
    parent_id = f"{project}:en:{hashlib.md5(url.encode('utf-8')).hexdigest()}:{(pub or 'latest')}"

    parent = {
        "title": title,
        "clickableuri": url,
        "permanentid": parent_id,
        "date": pub,
        "body": body_text,
        "summary": desc,
        "documenttype": "article",
        "project": project,
        "language": "en",
        "source": project,
        "categories": [],
        "infobox_type": None,
        "images": [ogimg] if ogimg else [],
        "has_image": "true" if ogimg else "false",
        "license": license_name,
        "license_url": license_url,
        "rev_uri": url,
        "wikidata_id": None,
        "geo_lat": None,
        "geo_lon": None,
        "filetype": "html",
        "author": project
    }

    sections_html = split_into_sections(html)
    sections = []
    pos = 0
    for (heading, anchor, text) in sections_html:
        if not text or len(text) < 200:
            continue
        pos += 1
        for i, ch in enumerate(chunk_text(text, max_chars=max_chars_per_chunk), start=1):
            sec_anchor = f"{anchor}-{i}" if i > 1 else anchor
            sdoc = {
                "title": f"{title} — {heading}",
                "parent_id": parent_id,
                "section_heading": heading,
                "clickableuri": f"{url}#{sec_anchor}",
                "permanentid": f"{parent_id}#{sec_anchor}",
                "body": ch,
                "position": pos,
                "documenttype": "article_section",
                "project": project,
                "language": "en",
                "source": project,
                "license": license_name,
                "license_url": license_url,
                "filetype": "html",
                "author": project
            }
            sections.append(sdoc)

    return parent, sections

def write_batches(all_docs: List[Dict], out_dir: str, stem: str="batch", batch_size: int=100) -> List[str]:
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    files = []
    for i in range(0, len(all_docs), batch_size):
        chunk = all_docs[i:i+batch_size]
        path = out / f"{stem}_{(i//batch_size)+1:03d}.json"
        with open(path, "w", encoding="utf-8") as f:
            json.dump(chunk, f, ensure_ascii=False, indent=2)
        files.append(str(path))
    return files
