#!/usr/bin/env python3
"""
coveo_push_batch.py (scaled)
Reads ./output/wikimedia/*.json produced by wikimedia_to_coveo_indexer.py and pushes them
to a Coveo Push source in batches using the 3-step flow.

Configuration via env:
  COVEO_ORG_ID, WIKI_SOURCE_ID, WIKI_PUSH_API_KEY (or COVEO_API_KEY), COVEO_REGION_HOST
    OUTPUT_DIR (default: output/wikimedia)
  FILE_GLOB (default: wikimedia_*.json)  # pattern for batch files
  SLEEP_BETWEEN_BATCHES (seconds, default: 0.25)
  RETRIES (default: 3)

Requirements:
  pip install requests python-dotenv
"""

import os
import json
import glob
import time
import pathlib
from typing import Dict, List

import requests
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

ORG_ID = os.environ.get("COVEO_ORG_ID", "").strip()
SOURCE_ID = os.environ.get("WIKI_SOURCE_ID", "").strip()
# Accept either name for convenience
WIKI_PUSH_API_KEY = (os.environ.get("WIKI_PUSH_API_KEY") or os.environ.get("COVEO_API_KEY") or "").strip()
REGION_HOST = os.environ.get("COVEO_REGION_HOST", "api.cloud.coveo.com").strip()
OUTPUT_DIR = os.environ.get("OUTPUT_DIR", "output/wikimedia").strip()
FILE_GLOB = os.environ.get("FILE_GLOB", "wikimedia_*.json").strip()
SLEEP_BETWEEN_BATCHES = float(os.environ.get("SLEEP_BETWEEN_BATCHES", "0.25"))
RETRIES = int(os.environ.get("RETRIES", "3"))

OUT_DIR = pathlib.Path(OUTPUT_DIR)

if not ORG_ID or not SOURCE_ID or not WIKI_PUSH_API_KEY:
    raise SystemExit("Please set COVEO_ORG_ID, WIKI_SOURCE_ID, and WIKI_PUSH_API_KEY (or COVEO_API_KEY).")

S = requests.Session()
S.headers.update({"Authorization": f"Bearer {WIKI_PUSH_API_KEY}"})


def create_file_container() -> Dict:
    url = f"https://{REGION_HOST}/push/v1/organizations/{ORG_ID}/files?useVirtualHostedStyleUrl=true"
    for attempt in range(RETRIES):
        r = S.post(url, json={})
        if r.status_code in (200, 201):
            return r.json()
        time.sleep(0.5 * (attempt + 1))
    r.raise_for_status()
    return {}


def upload_batch_to_s3(upload_uri: str, required_headers: Dict, body: Dict):
    headers = dict(required_headers)
    headers.setdefault("Content-Type", "application/octet-stream")
    payload = json.dumps(body).encode("utf-8")
    for attempt in range(RETRIES):
        rr = requests.put(upload_uri, headers=headers, data=payload)
        if rr.status_code in (200, 201):
            return
        time.sleep(0.5 * (attempt + 1))
    rr.raise_for_status()


def push_file_container(file_id: str):
    url = f"https://{REGION_HOST}/push/v1/organizations/{ORG_ID}/sources/{SOURCE_ID}/documents/batch"
    for attempt in range(RETRIES):
        r = S.put(url, params={"fileId": file_id}, json={})
        if r.status_code in (200, 202):
            return
        time.sleep(0.5 * (attempt + 1))
    r.raise_for_status()


def record_to_addorupdate(rec: Dict) -> Dict:
    """
    Convert a wikimedia record to a Push 'addOrUpdate' item.
    We set documentId to clickableuri when available so it’s clickable by default.
    """
    docid = rec.get("clickableuri") or rec.get("permanentid")
    title = rec.get("title") or rec.get("section_heading") or "Untitled"
    summary = rec.get("summary") or ""
    body = rec.get("body") or ""
    html_doc = f"""<!doctype html><html><head><meta charset="utf-8"><title>{title}</title></head>
<body>
<h1>{title}</h1>
<p>{summary}</p>
<article><pre style="white-space:pre-wrap">{body[:180000]}</pre></article>
</body></html>"""

    # Keep body in 'data' (HTML) and also keep metadata as-is.
    metadata = {k: v for k, v in rec.items() if k not in {"body"}}

    item = {
        "documentId": docid,
        "title": title,
        "date": rec.get("date"),
        "fileExtension": ".html",
        "data": html_doc,
        **metadata
    }
    if rec.get("parent_id"):
        item["parentId"] = rec["parent_id"]
    return item


def make_addorupdate_payload(records: List[Dict]) -> Dict:
    return {"addOrUpdate": [record_to_addorupdate(r) for r in records], "delete": []}


def _discover_json_files(base_dir: pathlib.Path, pattern: str) -> List[str]:
    if not base_dir.exists():
        return []

    needs_recursive = not any(sep in pattern for sep in ("/", "\\")) and not pattern.startswith("**")
    if needs_recursive:
        search_pattern = base_dir / "**" / pattern
    else:
        search_pattern = base_dir / pattern

    files = sorted(pathlib.Path(p).as_posix() for p in glob.glob(str(search_pattern), recursive=True))
    if not files and needs_recursive:
        # fall back to direct match in case recursive glob behaved unexpectedly
        files = sorted(pathlib.Path(p).as_posix() for p in glob.glob(str(base_dir / pattern)))
    return files


def main():
    search_dirs = [OUT_DIR]
    for fallback in (pathlib.Path("output/wikimedia"), pathlib.Path("output")):
        if fallback not in search_dirs:
            search_dirs.append(fallback)

    json_files: List[str] = []
    used_dir = None
    for directory in search_dirs:
        json_files = _discover_json_files(directory, FILE_GLOB)
        if json_files:
            used_dir = directory
            break

    if not json_files:
        raise SystemExit(
            f"No batches matched '{FILE_GLOB}' under any of: {[str(d) for d in search_dirs]}. "
            "Run wikimedia_to_coveo_indexer.py first."
        )

    if os.environ.get("DEBUG_PUSH"):
        preview = json_files[:3]
        suffix = "..." if len(json_files) > 3 else ""
        print(f"Discovered {len(json_files)} batch files in {used_dir}: {preview}{suffix}")

    for path in json_files:
        with open(path, "r", encoding="utf-8") as f:
            records = json.load(f)

        print(f"Pushing {len(records)} items from {path}...")
        fc = create_file_container()
        payload = make_addorupdate_payload(records)
        upload_batch_to_s3(fc["uploadUri"], fc["requiredHeaders"], payload)
        push_file_container(fc["fileId"])
        time.sleep(SLEEP_BETWEEN_BATCHES)

    print("All batches enqueued.")


if __name__ == "__main__":
    main()
