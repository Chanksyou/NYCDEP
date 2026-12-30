#!/usr/bin/env python3
"""ADR-002 Zero-Scraping Freshness Monitor.

Checks lightweight metadata ONLY (never downloads multi-MB CSVs or scrapes HTML):
1. HTTP HEAD (ETag / Last-Modified / Content-Length) on corpus/manifest.yaml DEP URLs.
2. Socrata /api/views/<id>.json (~2KB) rowsUpdatedAt timestamps for all 10 DEP/NYC datasets.
"""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import httpx
import yaml

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "corpus/manifest.yaml"
DEFAULT_OUT = ROOT / "governance/freshness_report.json"

SOCRATA_DATASETS: dict[str, str] = {
    "64uk-42ks": "NYC PLUTO",
    "jqfp-uff7": "DEP Lead Service Line Coordinates",
    "bkwf-xfky": "DEP Distribution Water Quality",
    "2w2g-fk3i": "NYCDEP Citywide Catch Basins",
    "df32-vzax": "DEP Green Infrastructure (Point Layer)",
    "8rjn-kpsh": "DEP Citywide Outfalls",
    "hphy-6g7m": "DEP Water & Sewer Permits",
    "erm2-nwe9": "NYC 311 Service Requests (DEP)",
    "kb2e-tjy3": "FloodNet Sensor Deployment Metadata",
    "aq7i-eu5q": "FloodNet Street Flooding Events",
}


def check_corpus_head(client: httpx.Client) -> list[dict[str, Any]]:
    manifest = yaml.safe_load(MANIFEST_PATH.read_text(encoding="utf-8"))
    results: list[dict[str, Any]] = []
    for src in manifest.get("sources", []):
        url = str(src["url"])
        entry: dict[str, Any] = {
            "doc_id": src["doc_id"],
            "url": url,
            "last_verified": src.get("last_verified"),
        }
        try:
            resp = client.head(url, follow_redirects=True)
            entry["status_code"] = resp.status_code
            entry["etag"] = resp.headers.get("etag")
            entry["last_modified"] = resp.headers.get("last-modified")
            entry["content_length"] = resp.headers.get("content-length")
        except Exception as exc:
            entry["status_code"] = None
            entry["error"] = type(exc).__name__
        results.append(entry)
    return results


def check_socrata_metadata(client: httpx.Client) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    for ds_id, name in SOCRATA_DATASETS.items():
        url = f"https://data.cityofnewyork.us/api/views/{ds_id}.json"
        entry: dict[str, Any] = {"dataset_id": ds_id, "name": name}
        try:
            resp = client.get(url)
            resp.raise_for_status()
            meta = resp.json()
            updated_ts = int(meta.get("rowsUpdatedAt") or 0)
            entry["rows_updated_at"] = updated_ts
            entry["rows_updated_iso"] = (
                datetime.fromtimestamp(updated_ts, tz=UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
                if updated_ts
                else None
            )
        except Exception as exc:
            entry["rows_updated_at"] = None
            entry["error"] = type(exc).__name__
        results.append(entry)
    return results


def detect_changes(prev: dict[str, Any] | None, curr: dict[str, Any]) -> list[str]:
    if not prev:
        return []
    changes: list[str] = []
    prev_docs = {d["doc_id"]: d for d in prev.get("corpus_docs", [])}
    for doc in curr.get("corpus_docs", []):
        old = prev_docs.get(doc["doc_id"])
        if old and (
            (doc.get("etag") and doc.get("etag") != old.get("etag"))
            or (doc.get("last_modified") and doc.get("last_modified") != old.get("last_modified"))
        ):
            changes.append(f"CORPUS CHANGED: {doc['doc_id']} ({doc['url']})")

    prev_ds = {d["dataset_id"]: d for d in prev.get("socrata_datasets", [])}
    for ds in curr.get("socrata_datasets", []):
        old = prev_ds.get(ds["dataset_id"])
        if (
            old
            and ds.get("rows_updated_at")
            and ds["rows_updated_at"] != old.get("rows_updated_at")
        ):
            changes.append(
                f"DATASET UPDATED: {ds['dataset_id']} ({ds['name']}) "
                f"-> {ds.get('rows_updated_iso')}"
            )
    return changes


def main() -> int:
    parser = argparse.ArgumentParser(description="Zero-scraping DEP freshness monitor")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    prev = json.loads(args.out.read_text(encoding="utf-8")) if args.out.exists() else None
    headers = {"User-Agent": "MyBlockDEP-FreshnessMonitor/0.2"}
    with httpx.Client(timeout=10.0, headers=headers) as client:
        report: dict[str, Any] = {
            "checked_at_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "strategy": "ADR-002 HTTP HEAD + Socrata rowsUpdatedAt metadata only (zero scraping)",
            "corpus_docs": check_corpus_head(client),
            "socrata_datasets": check_socrata_metadata(client),
        }

    changes = detect_changes(prev, report)
    report["changes_detected"] = changes

    if not args.dry_run:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    ok_docs = sum(1 for d in report["corpus_docs"] if d.get("status_code") in (200, 301, 302))
    ok_ds = sum(1 for d in report["socrata_datasets"] if d.get("rows_updated_at"))
    print(
        f"freshness_monitor: OK (corpus HEAD {ok_docs}/{len(report['corpus_docs'])}, "
        f"Socrata meta {ok_ds}/{len(report['socrata_datasets'])}, changes={len(changes)})"
    )
    for line in changes:
        print(f"  - {line}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
