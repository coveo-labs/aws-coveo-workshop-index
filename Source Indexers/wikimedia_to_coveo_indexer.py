#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Wikimedia → Coveo indexer (scaled-up content)
- Pulls content from Wikipedia, Wikibooks, Wikinews, Wikiquote (+ related Wikidata entities)
- Multi-language via PROJECT_LANGS (comma-separated, e.g., "en,fr,de")
- Writes Coveo-ready JSON batches of BATCH_SIZE to OUTPUT_DIR, trimmed to TARGET_TOTAL docs
- No schema changes; only more content + configurability

Requirements:
  pip install requests beautifulsoup4 python-dotenv
"""

import json
import os
import re
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ------------------------- Configuration -------------------------

# You can override any of these via environment variables.
USER_AGENT = os.environ.get("USER_AGENT", "Coveo-Demo-Indexer/3.0 (+https://example.com; contact@example.com)")

OUTPUT_DIR = os.environ.get("OUTPUT_DIR", "output")
BATCH_SIZE = int(os.environ.get("BATCH_SIZE", "100"))

# Much higher default target for “even more” content
TARGET_TOTAL = int(os.environ.get("TARGET_TOTAL", "10000"))

# Per-project page caps (sections/passages increase total doc count)
# Increased well beyond previous suggestion.
MAX_WIKIPEDIA_PAGES   = int(os.environ.get("MAX_WIKIPEDIA_PAGES", "1200"))
MAX_WIKIBOOKS_PAGES   = int(os.environ.get("MAX_WIKIBOOKS_PAGES", "500"))
MAX_WIKINEWS_PAGES    = int(os.environ.get("MAX_WIKINEWS_PAGES", "400"))
MAX_WIKIQUOTE_PAGES   = int(os.environ.get("MAX_WIKIQUOTE_PAGES", "500"))
MAX_WIKIDATA_ENTITIES = int(os.environ.get("MAX_WIKIDATA_ENTITIES", "300"))

# Smaller chunks => more section docs
MAX_CHARS_PER_CHUNK = int(os.environ.get("MAX_CHARS_PER_CHUNK", "3500"))

# Multi-language (comma-separated codes). Default only English; add more like "en,fr,de".
PROJECT_LANGS = [lang.strip() for lang in os.environ.get("PROJECT_LANGS", "en").split(",") if lang.strip()]

def _splitcsv_to_list(env_name: str, default: List[str]) -> List[str]:
    raw = os.environ.get(env_name, "").strip()
    if not raw:
        return default
    return [x.strip() for x in raw.split(",") if x.strip()]

# Expanded default categories/pages for broader crawl. You can override via env.
WIKIPEDIA_CATEGORIES = _splitcsv_to_list("WIKIPEDIA_CATEGORIES", [
    # Core finance/payments/security
    "Category:Banking",
    "Category:Payment systems",
    "Category:Financial regulation",
    "Category:Anti-money laundering",
    "Category:Fraud",
    "Category:Authentication_methods",
    "Category:Credit_cards",
    "Category:Cryptocurrencies",
    "Category:Economic_indicators",
    # Adjacent/high-quality coverage
    "Category:Open_banking",
    "Category:Digital_wallets",
    "Category:Financial_technology",
    "Category:Information_security",
    "Category:Cryptography",
    "Category:Identity_theft",
    "Category:Risk_management",
    "Category:Central_banks",
    "Category:Stock_exchanges",
    "Category:Financial_services_companies",
])

WIKIBOOKS_CATEGORIES = _splitcsv_to_list("WIKIBOOKS_CATEGORIES", [
    "Category:Book:Finance_for_non-financial_managers",
    "Category:Book:Economics",
    "Category:Book:Statistics",
    "Category:Subject:Business",
    "Category:Subject:Computer_security",
    "Category:Subject:Data_science",
])

WIKINEWS_CATEGORIES = _splitcsv_to_list("WIKINEWS_CATEGORIES", [
    "Category:Business_and_economy",
    "Category:Technology",
    "Category:Finance",
    "Category:Banking",
    "Category:Cybersecurity",
])

WIKIQUOTE_PAGES = _splitcsv_to_list("WIKIQUOTE_PAGES", [
    "Warren_Buffett", "Benjamin_Graham", "Peter_Lynch", "Charlie_Munger",
    "John_Maynard_Keynes", "Paul_Krugman", "Milton_Friedman", "Nassim_Nicholas_Taleb",
    "Ray_Dalio", "Jack_Bogle", "George_Soros", "Aswath_Damodaran",
    "Elinor_Ostrom", "Joseph_Stiglitz", "Janet_Yellen", "Ben_Bernanke",
])

session = requests.Session()
session.headers.update({"User-Agent": USER_AGENT})

# ------------------------- HTTP helpers -------------------------

def get_json(url: str, params: Optional[Dict]=None, retries: int=3, sleep: float=0.25) -> Optional[Dict]:
    for i in range(retries):
        try:
            r = session.get(url, params=params, timeout=25)
            if r.status_code == 200:
                return r.json()
            if r.status_code in (403, 404):
                return None
        except Exception:
            pass
        time.sleep(sleep * (i + 1))
    return None

def get_text(url: str, params: Optional[Dict]=None, retries: int=3, sleep: float=0.25) -> Optional[str]:
    for i in range(retries):
        try:
            r = session.get(url, params=params, timeout=25)
            if r.status_code == 200:
                return r.text
            if r.status_code in (403, 404):
                return None
        except Exception:
            pass
        time.sleep(sleep * (i + 1))
    return None

# ------------------------- Parsing helpers -------------------------

def slugify(text: str) -> str:
    if not text:
        return ""
    s = re.sub(r"\s+", "-", text.strip().lower())
    s = re.sub(r"[^a-z0-9\-]", "", s)
    s = re.sub(r"-+", "-", s).strip("-")
    return s

def strip_html_to_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for sel in ["nav", "script", "style"]:
        for el in soup.select(sel):
            el.decompose()
    text = soup.get_text("\n", strip=True)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text

def split_into_sections(mobile_html: str) -> List[Tuple[str, str, str]]:
    """Return (section_heading, section_anchor, section_text) by parsing H2/H3 boundaries."""
    soup = BeautifulSoup(mobile_html, "html.parser")
    sections: List[Tuple[str,str,str]] = []
    current_heading, current_anchor = None, None
    buf: List[str] = []

    def flush():
        nonlocal sections, current_heading, current_anchor, buf
        if current_heading and buf:
            body = "\n".join(buf).strip()
            if body:
                sections.append((current_heading, current_anchor or slugify(current_heading), body))
        buf = []

    for el in soup.find_all(["h2","h3","p","ul","ol","table","blockquote","pre","dl"]):
        name = el.name.lower()
        if name in ("h2","h3"):
            flush()
            heading_text = el.get_text(" ", strip=True)
            anchor = el.get("id") or slugify(heading_text)
            current_heading, current_anchor = heading_text, anchor
        else:
            t = el.get_text(" ", strip=True)
            if t:
                buf.append(t)
    flush()
    return sections

def chunk_text(body: str, max_chars: int=MAX_CHARS_PER_CHUNK) -> List[str]:
    if not body:
        return []
    paras = [p.strip() for p in body.split("\n") if p.strip()]
    chunks, cur, cur_len = [], [], 0
    for p in paras:
        if cur_len + len(p) + 1 > max_chars:
            if cur:
                chunks.append("\n".join(cur))
            cur, cur_len = [p], len(p) + 1
        else:
            cur.append(p); cur_len += len(p) + 1
    if cur:
        chunks.append("\n".join(cur))
    return chunks

# ------------------------- API bases -------------------------

def wikipedia_api_base(lang="en") -> str:  return f"https://{lang}.wikipedia.org"
def wikibooks_api_base(lang="en") -> str:  return f"https://{lang}.wikibooks.org"
def wikinews_api_base(lang="en") -> str:   return f"https://{lang}.wikinews.org"
def wikiquote_api_base(lang="en") -> str:  return f"https://{lang}.wikiquote.org"
def wikidata_api_base() -> str:            return "https://www.wikidata.org"

# ------------------------- Category listing + per-page categories -------------------------

def list_category_members(domain_base: str, category: str, limit: int=50) -> List[str]:
    """MediaWiki action API to list titles in a category."""
    titles: List[str] = []
    api = f"{domain_base}/w/api.php"
    cmcontinue = None
    while len(titles) < limit:
        params = {
            "action":"query","list":"categorymembers","format":"json",
            "cmtitle":category,"cmtype":"page","cmlimit":min(200, limit-len(titles))
        }
        if cmcontinue:
            params["cmcontinue"] = cmcontinue
        j = get_json(api, params)
        if not j:
            break
        for m in j.get("query",{}).get("categorymembers",[]):
            t = m.get("title")
            if not t or t.startswith("Category:") or (":" in t and not t.startswith(("Book:","Portal:"))):
                continue
            titles.append(t.replace(" ", "_"))
            if len(titles) >= limit:
                break
        cmcontinue = j.get("continue",{}).get("cmcontinue")
        if not cmcontinue:
            break
    return titles

def fetch_visible_categories(domain_base: str, title: str) -> List[str]:
    """Fetch non-hidden categories for a given page."""
    api = f"{domain_base}/w/api.php"
    params = {
        "action":"query","prop":"categories","format":"json",
        "clshow":"!hidden","cllimit":"max","titles":title.replace("_"," ")
    }
    j = get_json(api, params)
    cats: List[str] = []
    try:
        pages = j["query"]["pages"]
        for _, page in pages.items():
            for c in page.get("categories", []):
                name = c.get("title", "")
                if name.startswith("Category:"):
                    cats.append(name[len("Category:"):])
    except Exception:
        pass
    # unique & cap
    seen, out = set(), []
    for c in cats:
        if c not in seen:
            seen.add(c); out.append(c)
    return out[:30]

# ------------------------- Page fetchers -------------------------

def fetch_page_rest(project: str, title: str, lang="en") -> Optional[Dict]:
    base_map = {
        "wikipedia": wikipedia_api_base,
        "wikibooks":  wikibooks_api_base,
        "wikinews":   wikinews_api_base,
        "wikiquote":  wikiquote_api_base,
    }
    base_fn = base_map.get(project)
    if not base_fn:
        return None
    base = base_fn(lang)
    summary = get_json(f"{base}/api/rest_v1/page/summary/{title}")
    html    = get_text(f"{base}/api/rest_v1/page/mobile-html/{title}")
    if not summary:
        return None
    page = {"summary": summary, "mobile_html": html or "", "base": base}
    try:
        page["categories"] = fetch_visible_categories(base, title)
    except Exception:
        page["categories"] = []
    return page

def fetch_wikidata_entity(qid: str) -> Optional[Dict]:
    base = wikidata_api_base()
    return get_json(f"{base}/wiki/Special:EntityData/{qid}.json")

# ------------------------- Mapping to documents -------------------------

@dataclass
class ParentDoc:
    title: str
    clickableuri: str
    permanentid: str
    date: Optional[str]
    body: str
    summary: Optional[str]
    documenttype: str
    project: str
    language: str
    source: str
    categories: List[str]
    infobox_type: Optional[str]
    images: List[str]
    has_image: str         # "true"/"false" to match STRING field facet
    license: str
    license_url: str
    rev_uri: Optional[str]
    wikidata_id: Optional[str]
    geo_lat: Optional[float]
    geo_lon: Optional[float]

@dataclass
class SectionDoc:
    title: str
    parent_id: str
    section_heading: str
    clickableuri: str
    permanentid: str
    body: str
    position: int
    documenttype: str
    project: str
    language: str
    source: str
    license: str
    license_url: str

def _extract_infobox_type(mobile_html: str) -> Optional[str]:
    try:
        soup = BeautifulSoup(mobile_html, "html.parser")
        tbl = soup.find("table", class_=re.compile(r"\binfobox\b"))
        if not tbl:
            return None
        cap = tbl.find("caption")
        if cap and cap.get_text(strip=True):
            return cap.get_text(" ", strip=True)[:120]
        th = tbl.find("th")
        if th and th.get_text(strip=True):
            return th.get_text(" ", strip=True)[:120]
    except Exception:
        return None
    return None

def _extract_geo(mobile_html: str) -> Tuple[Optional[float], Optional[float]]:
    try:
        soup = BeautifulSoup(mobile_html, "html.parser")
        g = soup.find("span", class_=re.compile(r"\bgeo\b"))
        if not g:
            return None, None
        txt = g.get_text(" ", strip=True)
        m = re.match(r"\s*([\-0-9\.]+)[;,]\s*([\-0-9\.]+)", txt)
        if m:
            return float(m.group(1)), float(m.group(2))
    except Exception:
        pass
    return None, None

def build_parent_and_sections(project: str, lang: str, page: Dict) -> Tuple[Optional[ParentDoc], List[SectionDoc]]:
    s    = page.get("summary") or {}
    html = page.get("mobile_html") or ""
    base = page.get("base") or ""

    title = s.get("title") or ""
    url = s.get("content_urls",{}).get("desktop",{}).get("page") or s.get("content_urls",{}).get("mobile",{}).get("page") or f"{base}/wiki/{title.replace(' ', '_')}"
    lastmod = s.get("timestamp") or s.get("lastmodified")
    rev_id  = s.get("revision") or s.get("rev") or ""
    cats    = page.get("categories", []) or []

    # License
    if project == "wikidata":
        license_name = "CC0 1.0"
        license_url  = "https://creativecommons.org/publicdomain/zero/1.0/"
    else:
        license_name = "CC BY-SA 4.0"
        license_url  = "https://creativecommons.org/licenses/by-sa/4.0/"

    images = []
    thumb = s.get("thumbnail",{}).get("source")
    if thumb:
        images.append(thumb)

    infobox_type = _extract_infobox_type(html) if html else None
    geo_lat, geo_lon = _extract_geo(html) if html else (None, None)

    pageid = s.get("pageid") or s.get("id") or slugify(title)
    parent_id = f"{project}:{lang}:{pageid}:{rev_id or 'latest'}"

    body_text    = strip_html_to_text(html) if html else (s.get("extract") or "")
    summary_text = s.get("extract") or None

    rev_uri = url  # canonical link

    parent = ParentDoc(
        title=title,
        clickableuri=url,
        permanentid=parent_id,
        date=lastmod,
        body=body_text,
        summary=summary_text,
        documenttype={
            "wikipedia": "article",
            "wikibooks": "howto_book",
            "wikinews": "news",
            "wikiquote": "quote_set",
            "wikidata": "entity",
        }.get(project, "article"),
        project=project,
        language=lang,
        source=project,
        categories=cats[:30],
        infobox_type=infobox_type,
        images=images,
        has_image="true" if images else "false",
        license=license_name,
        license_url=license_url,
        rev_uri=rev_uri,
        wikidata_id=s.get("wikibase_item"),
        geo_lat=geo_lat,
        geo_lon=geo_lon
    )

    section_docs: List[SectionDoc] = []
    if project != "wikidata":
        sections = split_into_sections(html) if html else []
        pos = 0
        for (heading, anchor, text) in sections:
            if not text or len(text) < 200:
                continue
            pos += 1
            for i, chunk in enumerate(chunk_text(text, max_chars=MAX_CHARS_PER_CHUNK), start=1):
                section_anchor = f"{anchor}-{i}" if i > 1 else anchor
                sec = SectionDoc(
                    title=f"{title} — {heading}",
                    parent_id=parent_id,
                    section_heading=heading,
                    clickableuri=f"{url}#{section_anchor}",
                    permanentid=f"{parent_id}#{section_anchor}",
                    body=chunk,
                    position=pos,
                    documenttype={
                        "wikipedia": "article_section",
                        "wikibooks": "howto_section",
                        "wikinews": "news_section",
                        "wikiquote": "quote",
                        "wikidata": "entity",
                    }.get(project, "article_section"),
                    project=project,
                    language=lang,
                    source=project,
                    license=license_name,
                    license_url=license_url
                )
                section_docs.append(sec)
    else:
        desc = s.get("description") or ""
        if desc:
            section_docs.append(SectionDoc(
                title=f"{title} — Description",
                parent_id=parent_id,
                section_heading="Description",
                clickableuri=url,
                permanentid=f"{parent_id}#description",
                body=desc,
                position=1,
                documenttype="entity",
                project=project,
                language=lang,
                source=project,
                license=license_name,
                license_url=license_url
            ))

    return parent, section_docs

# ------------------------- Project runners -------------------------

def pick_titles_round_robin(domain_base: str, categories: List[str], max_pages: int) -> List[str]:
    """Diverse coverage: round-robin across categories with de-dup and top-up."""
    titles, seen = [], set()
    per_cat = max(1, max_pages // max(1, len(categories)))
    # first pass
    for cat in categories:
        batch = list_category_members(domain_base, cat, limit=per_cat)
        for t in batch:
            if t in seen:
                continue
            seen.add(t); titles.append(t)
            if len(titles) >= max_pages:
                return titles
    # top-up pass if needed
    idx = 0
    while len(titles) < max_pages and idx < len(categories):
        extra = list_category_members(domain_base, categories[idx], limit=50)
        for t in extra:
            if t in seen:
                continue
            seen.add(t); titles.append(t)
            if len(titles) >= max_pages:
                break
        idx += 1
    return titles[:max_pages]

def run_project(project: str, categories: List[str], lang="en", max_pages: int=50) -> List[Tuple[ParentDoc, List[SectionDoc]]]:
    base_map = {
        "wikipedia": wikipedia_api_base,
        "wikibooks":  wikibooks_api_base,
        "wikinews":   wikinews_api_base,
    }
    domain_base = base_map[project](lang)
    titles = pick_titles_round_robin(domain_base, categories, max_pages)
    results = []
    for t in titles:
        page = fetch_page_rest(project, t, lang=lang)
        if not page:
            continue
        parent, sections = build_parent_and_sections(project, lang, page)
        results.append((parent, sections))
        time.sleep(0.12)  # be nice to the APIs
    return results

def run_wikiquote(lang="en") -> List[Tuple[ParentDoc, List[SectionDoc]]]:
    titles = WIKIQUOTE_PAGES[:MAX_WIKIQUOTE_PAGES]
    results = []
    for t in titles:
        page = fetch_page_rest("wikiquote", t, lang=lang)
        if not page:
            continue
        parent, sections = build_parent_and_sections("wikiquote", lang, page)
        results.append((parent, sections))
        time.sleep(0.12)
    return results

def run_wikidata(wikipedia_parents: List[ParentDoc]) -> List[Tuple[ParentDoc, List[SectionDoc]]]:
    qids, seen = [], set()
    for p in wikipedia_parents:
        if p.wikidata_id and p.wikidata_id not in seen:
            seen.add(p.wikidata_id); qids.append(p.wikidata_id)
            if len(qids) >= MAX_WIKIDATA_ENTITIES:
                break
    results = []
    for qid in qids:
        j = fetch_wikidata_entity(qid)
        if not j:
            continue
        entity = j.get("entities",{}).get(qid,{})
        label = entity.get("labels",{}).get("en",{}).get("value") or qid
        desc  = entity.get("descriptions",{}).get("en",{}).get("value")
        s = {
            "title": label,
            "extract": desc,
            "wikibase_item": qid,
            "pageid": qid,
            "content_urls": {"desktop":{"page": f"https://www.wikidata.org/wiki/{qid}"}},
            "timestamp": entity.get("modified")
        }
        page = {"summary": s, "mobile_html": "", "base": wikidata_api_base()}
        parent, sections = build_parent_and_sections("wikidata", "en", page)
        results.append((parent, sections))
        time.sleep(0.08)
    return results

# ------------------------- Output -------------------------

def to_dict_parent(p: ParentDoc) -> Dict:
    return {
        "title": p.title,
        "clickableuri": p.clickableuri,
        "permanentid": p.permanentid,
        "date": p.date,
        "body": p.body,
        "summary": p.summary,
        "documenttype": p.documenttype,
        "project": p.project,
        "language": p.language,
        "source": p.source,
        "categories": p.categories,
        "infobox_type": p.infobox_type,
        "images": p.images,
        "has_image": p.has_image,   # "true"/"false" for STRING facet
        "license": p.license,
        "license_url": p.license_url,
        "rev_uri": p.rev_uri,
        "wikidata_id": p.wikidata_id,
        "geo_lat": p.geo_lat,
        "geo_lon": p.geo_lon,
        "filetype": "html",
        "author": p.project
    }

def to_dict_section(s: SectionDoc) -> Dict:
    return {
        "title": s.title,
        "parent_id": s.parent_id,
        "section_heading": s.section_heading,
        "clickableuri": s.clickableuri,
        "permanentid": s.permanentid,
        "body": s.body,
        "position": s.position,
        "documenttype": s.documenttype,
        "project": s.project,
        "language": s.language,
        "source": s.source,
        "license": s.license,
        "license_url": s.license_url,
        "filetype": "html",
        "author": s.project
    }

def write_batches(all_docs: List[Dict], out_dir: str, stem: str="wikimedia") -> List[str]:
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    written = []
    for i in range(0, len(all_docs), BATCH_SIZE):
        chunk = all_docs[i:i+BATCH_SIZE]
        path = Path(out_dir) / f"{stem}_{i//BATCH_SIZE+1:03d}.json"
        with open(path, "w", encoding="utf-8") as f:
            json.dump(chunk, f, ensure_ascii=False, indent=2)
        written.append(str(path))
    return written

# ------------------------- Orchestration -------------------------

def main():
    print("Starting Wikimedia → Coveo indexing (scaled)...")
    all_pairs: List[Tuple[ParentDoc, List[SectionDoc]]] = []

    for lang in PROJECT_LANGS:
        print(f"Language: {lang} — Fetching Wikipedia...")
        wiki_pairs   = run_project("wikipedia",  WIKIPEDIA_CATEGORIES,  lang, MAX_WIKIPEDIA_PAGES)
        all_pairs.extend(wiki_pairs)

        print(f"Language: {lang} — Fetching Wikibooks...")
        book_pairs   = run_project("wikibooks",   WIKIBOOKS_CATEGORIES,  lang, MAX_WIKIBOOKS_PAGES)
        all_pairs.extend(book_pairs)

        print(f"Language: {lang} — Fetching Wikinews...")
        news_pairs   = run_project("wikinews",    WIKINEWS_CATEGORIES,   lang, MAX_WIKINEWS_PAGES)
        all_pairs.extend(news_pairs)

        print(f"Language: {lang} — Fetching Wikiquote...")
        quote_pairs  = run_wikiquote(lang)
        all_pairs.extend(quote_pairs)

        print(f"Language: {lang} — Fetching Wikidata entities related to Wikipedia pages...")
        wikipedia_parents = [p for (p, _) in wiki_pairs]
        entity_pairs = run_wikidata(wikipedia_parents)
        all_pairs.extend(entity_pairs)

    parent_docs  = [to_dict_parent(p) for (p, _) in all_pairs]
    section_docs = [to_dict_section(s) for (_, secs) in all_pairs for s in secs]
    all_docs     = parent_docs + section_docs

    print(f"Prepared {len(parent_docs)} parent docs and {len(section_docs)} section docs → total {len(all_docs)} docs.")
    if len(all_docs) > TARGET_TOTAL:
        all_docs = all_docs[:TARGET_TOTAL]
        print(f"Trimmed to TARGET_TOTAL = {TARGET_TOTAL} docs.")

    written = write_batches(all_docs, OUTPUT_DIR, stem="wikimedia")
    print("Wrote batches:")
    for w in written:
        print(" -", w)
    print("Done.")

if __name__ == "__main__":
    main()
