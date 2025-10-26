#!/usr/bin/env python3
# Common push utilities (wraps the same 3-step Push flow as coveo_push_batch.py)
import os, json, glob, time, pathlib, requests
from typing import Dict, List
from dotenv import load_dotenv

load_dotenv()

ORG_ID = os.environ.get("COVEO_ORG_ID", "").strip()
REGION_HOST = os.environ.get("COVEO_REGION_HOST", "api.cloud.coveo.com").strip()
OUTPUT_DIR = os.environ.get("OUTPUT_DIR", "output").strip()
SLEEP_BETWEEN_BATCHES = float(os.environ.get("SLEEP_BETWEEN_BATCHES", "0.25"))
RETRIES = int(os.environ.get("RETRIES", "3"))

def _session(push_api_key_env: str | None = None):
    s = requests.Session()
    key = (os.environ.get(push_api_key_env or "") or
           os.environ.get("COVEO_PUSH_API_KEY") or
           os.environ.get("COVEO_API_KEY") or "").strip()
    if not key:
        raise SystemExit("Please set a Push API key (e.g., INVESTOR_PUSH_API_KEY) or COVEO_PUSH_API_KEY / COVEO_API_KEY.")
    s.headers.update({"Authorization": f"Bearer {key}"})
    return s

def _create_file_container(session: requests.Session):
    url = f"https://{REGION_HOST}/push/v1/organizations/{ORG_ID}/files?useVirtualHostedStyleUrl=true"
    for attempt in range(RETRIES):
        resp = session.post(url, json={})
        if resp.status_code in (200, 201):
            return resp.json()
        time.sleep(0.5 * (attempt + 1))
    resp.raise_for_status()

def _upload_batch_to_s3(upload_uri: str, required_headers: Dict, body: Dict):
    headers = dict(required_headers)
    headers.setdefault("Content-Type", "application/octet-stream")
    payload = json.dumps(body).encode("utf-8")
    for attempt in range(RETRIES):
        resp = requests.put(upload_uri, headers=headers, data=payload)
        if resp.status_code in (200, 201):
            return
        time.sleep(0.5 * (attempt + 1))
    resp.raise_for_status()

def _push_file_container(session: requests.Session, source_id: str, file_id: str):
    url = f"https://{REGION_HOST}/push/v1/organizations/{ORG_ID}/sources/{source_id}/documents/batch"
    for attempt in range(RETRIES):
        resp = session.put(url, params={"fileId": file_id}, json={})
        if resp.status_code in (200, 202):
            return
        if os.environ.get("DEBUG_PUSH"):
            print(f"Push attempt {attempt + 1} failed with {resp.status_code}: {resp.text.strip()}")
        time.sleep(0.5 * (attempt + 1))
    try:
        resp.raise_for_status()
    except requests.HTTPError as exc:
        detail = resp.text.strip()
        msg = f"Push API error ({resp.status_code}) for fileId {file_id}: {detail or 'no response body'}"
        raise requests.HTTPError(msg, response=resp) from exc

def _record_to_addorupdate(rec: Dict) -> Dict:
    doc_id = rec.get("clickableuri") or rec.get("permanentid")
    title = rec.get("title") or rec.get("section_heading") or "Untitled"
    summary = rec.get("summary") or ""
    body = rec.get("body") or ""
    html_doc = (
        "<!doctype html><html><head><meta charset='utf-8'><title>" + title + "</title></head>"
        "<body><h1>" + title + "</h1><p>" + summary + "</p><article><pre style='white-space:pre-wrap'>"
        + body[:180000] + "</pre></article></body></html>"
    )
    metadata = {k: v for k, v in rec.items() if k != "body"}
    item = {
        "documentId": doc_id,
        "title": title,
        "date": rec.get("date"),
        "fileExtension": ".html",
        "data": html_doc,
        **metadata,
    }
    if rec.get("parent_id"):
        item["parentId"] = rec["parent_id"]
    return item

def _make_addorupdate_payload(records: List[Dict]) -> Dict:
    return {"addOrUpdate": [_record_to_addorupdate(r) for r in records], "delete": []}

def push_batches_for_source(file_glob: str, source_id_env: str, output_dir: str | None = None, push_api_key_env: str | None = None):
    source_id = os.environ.get(source_id_env, "").strip() or os.environ.get("WIKI_SOURCE_ID", "").strip()
    if not source_id:
        raise SystemExit(f"Set {source_id_env} (or WIKI_SOURCE_ID).")

    desired_dir = pathlib.Path(output_dir) if output_dir else pathlib.Path(OUTPUT_DIR)
    base_dir = pathlib.Path(OUTPUT_DIR)
    prefix = file_glob.split("*", 1)[0].rstrip("_-")

    search_dirs = []
    seen_dirs = set()

    def add_candidate(path: pathlib.Path):
        norm = str(path)
        if norm not in seen_dirs:
            seen_dirs.add(norm)
            search_dirs.append(path)

    add_candidate(desired_dir)
    if prefix:
        add_candidate(base_dir / prefix)
    add_candidate(base_dir)

    json_files: List[str] = []
    chosen_dir = None
    for candidate in search_dirs:
        pattern = candidate / file_glob
        matches = sorted(glob.glob(str(pattern)))
        if matches:
            json_files = matches
            chosen_dir = candidate
            break

    if not json_files:
        search_text = ", ".join(str(p) for p in search_dirs)
        raise SystemExit(f"No files matched pattern '{file_glob}' in [{search_text}]")

    if os.environ.get("DEBUG_PUSH"):
        print(f"Found {len(json_files)} batch files in {chosen_dir}")
    session = _session(push_api_key_env)
    for path in json_files:
        with open(path, "r", encoding="utf-8") as handle:
            records = json.load(handle)
        key_label = push_api_key_env if push_api_key_env else "default API key"
        print(f"Pushing {len(records)} items from {path} to source {source_id} using {key_label}...")
        container = _create_file_container(session)
        payload = _make_addorupdate_payload(records)
        _upload_batch_to_s3(container["uploadUri"], container["requiredHeaders"], payload)
        _push_file_container(session, source_id, container["fileId"])
        time.sleep(SLEEP_BETWEEN_BATCHES)
    print("All batches enqueued.")
