"""Compact NYC Open Data HTTP and geocoding helpers for golden fixture generation."""

from __future__ import annotations

import json
import math
import urllib.parse
import urllib.request
from typing import Any

from dep_contracts import (
    AddressResolution,
    Borough,
    Coordinates,
    LeadStatus,
    SourceFreshness,
    SourceStatus,
)

ACTIVE_LSL_ZONES: dict[str, str] = {
    "Bronx": (
        "Active/expanding DEP free LSL replacement outreach (Bronx / CB12; postcard required)."
    ),
    "Queens": "Expanding to Flushing, Queens in 2026 (postcard required for non-dig parcels).",
    "Brooklyn": "Expanding to Borough Park, Brooklyn in late 2026 (postcard required).",
}


def fetch_json(url: str, timeout: int = 12) -> Any:
    req = urllib.request.Request(url, headers={"User-Agent": "MyBlockDEP-FixtureGen/0.1"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def socrata_get(dataset_id: str, params: dict[str, Any]) -> Any:
    qs = urllib.parse.urlencode(params)
    return fetch_json(f"https://data.cityofnewyork.us/resource/{dataset_id}.json?{qs}")


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6_371_000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(2 * r * math.asin(math.sqrt(a)), 1)


def normalize_lead_status(raw: str | None) -> LeadStatus:
    """Normalize raw DEP jqfp-uff7 material strings safely (handles 'Non-Lead'!)."""
    text = (raw or "").strip().lower()
    if any(tok in text for tok in ("non-lead", "non lead", "not lead", "copper", "ductile")):
        return LeadStatus.NOT_LEAD
    if "galvanized" in text:
        return LeadStatus.GALVANIZED_REQUIRING_REPLACEMENT
    if "potential" in text or "possible" in text:
        return LeadStatus.POTENTIAL_LEAD
    if text == "lead" or text.startswith("lead "):
        return LeadStatus.LEAD
    return LeadStatus.UNKNOWN


def safe_fetch(sources: list[SourceFreshness], now: str, source_id: str, name: str, fn: Any) -> Any:
    try:
        rows = fn()
        count = len(rows) if isinstance(rows, list) else (1 if rows else 0)
        sources.append(
            SourceFreshness(
                source_id=source_id,
                source_name=name,
                status=SourceStatus.FIXTURE,
                fetched_at_utc=now,
                record_count=count,
            )
        )
        return rows
    except Exception as exc:
        sources.append(
            SourceFreshness(
                source_id=source_id,
                source_name=name,
                status=SourceStatus.DEGRADED,
                fetched_at_utc=now,
                note=str(exc)[:120],
            )
        )
        return []


def resolve_address(query: str, sources: list[SourceFreshness], now: str) -> AddressResolution:
    geo = fetch_json(
        "https://geosearch.planninglabs.nyc/v2/search?"
        + urllib.parse.urlencode({"text": query, "size": 1})
    )
    feat = geo["features"][0]
    props = feat["properties"]
    lon, lat = feat["geometry"]["coordinates"]
    pad = props.get("addendum", {}).get("pad", {})
    bbl = str(props.get("pad_bbl") or pad.get("bbl", "")).zfill(10)[:10]
    pad_bin = props.get("pad_bin") or pad.get("bin")
    sources.append(
        SourceFreshness(
            source_id="geosearch-v2",
            source_name="NYC Planning GeoSearch v2",
            status=SourceStatus.FIXTURE,
            fetched_at_utc=now,
            record_count=1,
        )
    )
    return AddressResolution(
        query=query,
        normalized_label=props["label"],
        borough=Borough(props["borough"]),
        bbl=bbl,
        bin=str(pad_bin) if pad_bin else None,
        zip_code=props.get("postalcode"),
        community_district=props.get("neighbourhood"),
        coordinates=Coordinates(lat=round(lat, 6), lon=round(lon, 6)),
    )


def fetch_floodnet_with_events(
    lat: float, lon: float, sources: list[SourceFreshness], now: str
) -> list[Any]:
    """Fetch nearby FloodNet sensors (kb2e-tjy3) and join real storm events (aq7i-eu5q)."""
    from dep_contracts import FloodNetSensorSummary

    fn_rows = safe_fetch(
        sources,
        now,
        "kb2e-tjy3",
        "FloodNet Sensor Deployment Metadata",
        lambda: socrata_get("kb2e-tjy3", {"$limit": 500}),
    )
    near_raw = sorted(
        [
            (
                haversine_m(
                    lat,
                    lon,
                    float(r.get("latitude") or r["lat"]),
                    float(r.get("longitude") or r["lon"]),
                ),
                r,
            )
            for r in fn_rows
            if (r.get("latitude") or r.get("lat")) and (r.get("longitude") or r.get("lon"))
        ],
        key=lambda t: t[0],
    )
    near_raw = [(d, r) for d, r in near_raw if d <= 1500][:3]
    sids = [str(r.get("sensor_id") or r.get("deployment_id") or "") for _, r in near_raw if r]
    ev_by_sid: dict[str, list[dict[str, Any]]] = {}
    if sids:
        quoted = ",".join(f"'{s}'" for s in sids if s)
        ev_rows = safe_fetch(
            sources,
            now,
            "aq7i-eu5q",
            "FloodNet Street Flooding Events",
            lambda: socrata_get(
                "aq7i-eu5q",
                {
                    "$select": "sensor_id,flood_start_time,max_depth_inches",
                    "$where": f"sensor_id in({quoted})",
                    "$order": "flood_start_time DESC",
                    "$limit": 200,
                },
            ),
        )
        for ev in ev_rows:
            ev_by_sid.setdefault(str(ev.get("sensor_id") or ""), []).append(ev)

    out: list[FloodNetSensorSummary] = []
    for dist, r in near_raw:
        sid = str(r.get("sensor_id") or r.get("deployment_id") or "FN-SENSOR")
        evs = ev_by_sid.get(sid, [])
        depths = [float(e["max_depth_inches"]) for e in evs if e.get("max_depth_inches")]
        dates = sorted(
            (str(e["flood_start_time"])[:10] for e in evs if e.get("flood_start_time")),
            reverse=True,
        )
        delta = r.get("lowest_point_height_delta_inches")
        note = (
            f"Sensor sits {float(delta):.1f} in above nearby street low point; "
            "pooling may run deeper."
            if delta not in (None, "")
            else "FloodNet measures depth under sensor; low points may pool deeper."
        )
        out.append(
            FloodNetSensorSummary(
                deployment_id=sid,
                sensor_name=str(r.get("sensor_name") or "FloodNet Sensor"),
                distance_meters=dist,
                recent_event_count=len(evs),
                max_depth_inches=round(max(depths), 2) if depths else None,
                last_event_date=dates[0] if dates else None,
                elevation_offset_note=note,
                coordinates=Coordinates(
                    lat=round(float(r.get("latitude") or r["lat"]), 6),
                    lon=round(float(r.get("longitude") or r["lon"]), 6),
                ),
            )
        )
    return out
