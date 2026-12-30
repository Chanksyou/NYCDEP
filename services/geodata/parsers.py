"""Verified parsers for NYC GeoSearch v2 and NYC Open Data Socrata SODA payloads."""

from __future__ import annotations

import math
from typing import Any

from dep_contracts import (
    AddressResolution,
    Borough,
    BuildingContext,
    CatchBasinPoint,
    CatchBasinSummary,
    Complaint311Summary,
    Coordinates,
    FloodNetSensorSummary,
    GreenInfraAsset,
    LeadServiceLineStatus,
    LeadStatus,
    OutfallSummary,
    PermitRecord,
    WaterQualityReading,
    WaterQualitySummary,
)

ACTIVE_LSL_ZONES: dict[str, str] = {
    "Bronx": (
        "Active/expanding DEP free LSL replacement outreach (Bronx / CB12; postcard required)."
    ),
    "Queens": "Expanding to Flushing, Queens in 2026 (postcard required for non-dig parcels).",
    "Brooklyn": "Expanding to Borough Park, Brooklyn in late 2026 (postcard required).",
}


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Compute surface distance in meters between two WGS84 points."""
    radius = 6_371_000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(2 * radius * math.asin(math.sqrt(a)), 1)


def normalize_bbl(raw: str | int | None) -> str:
    """Normalize NYC BBL to a 10-digit numeric string."""
    digits = "".join(ch for ch in str(raw or "").split(".")[0] if ch.isdigit())
    return digits.zfill(10)[:10]


def normalize_lead_status(raw: str | None) -> LeadStatus:
    """Normalize DEP jqfp-uff7 material strings safely (checks 'Non-Lead' before 'lead'!)."""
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


def parse_geosearch_feature(query: str, feature: dict[str, Any]) -> AddressResolution | None:
    """Parse a single GeoSearch v2 GeoJSON feature into AddressResolution."""
    props = feature.get("properties") or {}
    coords = (feature.get("geometry") or {}).get("coordinates") or []
    if len(coords) < 2:
        return None
    borough_raw = props.get("borough")
    try:
        borough = Borough(str(borough_raw))
    except ValueError:
        return None
    pad = (props.get("addendum") or {}).get("pad") or {}
    bbl = normalize_bbl(props.get("pad_bbl") or pad.get("bbl"))
    if len(bbl) != 10 or bbl == "0000000000":
        return None
    pad_bin = props.get("pad_bin") or pad.get("bin")
    return AddressResolution(
        query=query,
        normalized_label=str(props.get("label") or query),
        borough=borough,
        bbl=bbl,
        bin=str(pad_bin) if pad_bin else None,
        zip_code=props.get("postalcode"),
        community_district=props.get("neighbourhood"),
        coordinates=Coordinates(lat=round(float(coords[1]), 6), lon=round(float(coords[0]), 6)),
    )


def parse_pluto(rows: list[dict[str, Any]], ej_flag: bool | None = None) -> BuildingContext:
    """Parse NYC PLUTO (64uk-42ks) building context and pre-1961 lead era flag."""
    if not rows:
        return BuildingContext(ejnyc_priority_area=ej_flag)
    r = rows[0]
    yb = int(float(r["yearbuilt"])) if r.get("yearbuilt") else None
    valid_yb = yb if yb and yb > 1700 else None
    units = int(float(r["unitsres"])) if r.get("unitsres") is not None else None
    return BuildingContext(
        year_built=valid_yb,
        pre_1961_lead_era=(valid_yb < 1961) if valid_yb is not None else None,
        building_class=r.get("bldgclass"),
        units_residential=units,
        ejnyc_priority_area=ej_flag,
    )


def parse_lsl(rows: list[dict[str, Any]], borough: Borough) -> LeadServiceLineStatus:
    """Parse DEP Lead Service Line Coordinates (jqfp-uff7) rows."""
    in_zone = borough == Borough.BRONX
    zone_note = ACTIVE_LSL_ZONES.get(borough.value)
    if not rows:
        return LeadServiceLineStatus(
            status=LeadStatus.UNKNOWN,
            in_active_free_replacement_zone=in_zone,
            replacement_zone_note=zone_note,
        )
    r = rows[0]
    co = str(r.get("city_owned", "")).strip().lower()
    return LeadServiceLineStatus(
        status=normalize_lead_status(r.get("material")),
        raw_material=r.get("material"),
        record_type=r.get("record_ty"),
        city_owned=(co in ("true", "yes", "y", "1")) if co else None,
        in_active_free_replacement_zone=in_zone,
        replacement_zone_note=zone_note,
    )


def parse_water_quality(rows: list[dict[str, Any]], max_readings: int = 5) -> WaterQualitySummary:
    """Parse tidy DEP Distribution Water Quality (bkwf-xfky) analyte/final rows."""
    seen: set[str] = set()
    readings: list[WaterQualityReading] = []
    for r in rows:
        analyte = r.get("analyte")
        if analyte and str(analyte) not in seen:
            seen.add(str(analyte))
            readings.append(
                WaterQualityReading(
                    analyte=str(analyte),
                    value=str(r.get("final", "")),
                    units=r.get("units"),
                    sample_datetime=str(r.get("sampledatetime", "")),
                    site_station=str(r.get("sitestation") or r.get("site") or "DEP Station"),
                    system=r.get("system"),
                )
            )
            if len(readings) >= max_readings:
                break
    return WaterQualitySummary(
        nearest_station=readings[0].site_station if readings else None,
        supply_system=readings[0].system if readings else None,
        latest_readings=readings,
    )


def parse_catch_basins(rows: list[dict[str, Any]], lat: float, lon: float) -> CatchBasinSummary:
    """Parse NYCDEP Citywide Catch Basins (2w2g-fk3i) within 250m with coordinates."""
    points = sorted(
        [
            CatchBasinPoint(
                unit_id=str(r.get("unitid") or "BASIN"),
                distance_meters=haversine_m(lat, lon, float(r["latitude"]), float(r["longitude"])),
                coordinates=Coordinates(
                    lat=round(float(r["latitude"]), 6), lon=round(float(r["longitude"]), 6)
                ),
            )
            for r in rows
            if r.get("latitude") and r.get("longitude")
        ],
        key=lambda p: p.distance_meters,
    )
    return CatchBasinSummary(
        nearby_count_250m=len(rows),
        nearest_unit_id=points[0].unit_id if points else None,
        nearest_distance_meters=points[0].distance_meters if points else None,
        nearby_points=points[:30],
    )


def parse_green_infra(
    rows: list[dict[str, Any]], lat: float, lon: float, limit: int = 15
) -> list[GreenInfraAsset]:
    """Parse DEP Green Infrastructure Point Layer (df32-vzax)."""
    assets: list[GreenInfraAsset] = []
    for r in rows:
        geom = r.get("the_geom")
        if not isinstance(geom, dict):
            continue
        coords = geom.get("coordinates") or []
        if len(coords) < 2:
            continue
        alat, alon = float(coords[1]), float(coords[0])
        assets.append(
            GreenInfraAsset(
                asset_id=str(r.get("asset_id") or r.get("gi_id") or "GI"),
                asset_type=str(r.get("asset_type") or "Green Infrastructure"),
                status=str(r.get("status") or "Unknown"),
                sewer_type=r.get("sewer_type"),
                project_name=r.get("project_na"),
                distance_meters=haversine_m(lat, lon, alat, alon),
                coordinates=Coordinates(lat=round(alat, 6), lon=round(alon, 6)),
            )
        )
    return sorted(assets, key=lambda a: a.distance_meters)[:limit]


def parse_outfall(rows: list[dict[str, Any]], lat: float, lon: float) -> OutfallSummary | None:
    """Parse nearest DEP Citywide Outfall (8rjn-kpsh) with real coordinates."""
    outfalls = [
        OutfallSummary(
            unit_id=str(r.get("unitid") or "OUTFALL"),
            outfall_type=r.get("outfall_ty"),
            receiving_water=r.get("receiving_"),
            treatment_plant=r.get("treatment_"),
            distance_meters=haversine_m(lat, lon, float(r["latitude"]), float(r["longitude"])),
            coordinates=Coordinates(
                lat=round(float(r["latitude"]), 6), lon=round(float(r["longitude"]), 6)
            ),
        )
        for r in rows
        if r.get("latitude") and r.get("longitude")
    ]
    if not outfalls:
        return None
    return min(outfalls, key=lambda o: o.distance_meters)


def parse_permits(rows: list[dict[str, Any]]) -> list[PermitRecord]:
    """Parse DEP Water & Sewer Permits (hphy-6g7m)."""
    return [
        PermitRecord(
            permit_number=str(r.get("permitnumber") or "N/A"),
            application_type=str(r.get("applicationtype") or "Permit"),
            request_status=str(r.get("requeststatus") or "Unknown"),
            issuance_date=r.get("issuancedate"),
        )
        for r in rows
    ]


def parse_complaints_311(rows: list[dict[str, Any]]) -> Complaint311Summary:
    """Parse NYC 311 DEP Service Requests (erm2-nwe9)."""
    counts: dict[str, int] = {}
    for r in rows:
        ct = str(r.get("complaint_type") or "Other")
        counts[ct] = counts.get(ct, 0) + 1
    top = dict(sorted(counts.items(), key=lambda kv: kv[1], reverse=True)[:5])
    return Complaint311Summary(total_90d_within_400m=len(rows), top_complaint_types=top)


def parse_flood_sensors(
    rows: list[dict[str, Any]],
    lat: float,
    lon: float,
    max_distance_m: float = 1500.0,
    events_rows: list[dict[str, Any]] | None = None,
) -> list[FloodNetSensorSummary]:
    """Parse FloodNet sensors (kb2e-tjy3) and join real flood events (aq7i-eu5q)."""
    events_by_sensor: dict[str, list[dict[str, Any]]] = {}
    for ev in events_rows or []:
        sid = str(ev.get("sensor_id") or "")
        if sid:
            events_by_sensor.setdefault(sid, []).append(ev)

    sensors: list[FloodNetSensorSummary] = []
    for r in rows:
        rlat = r.get("latitude") or r.get("lat")
        rlon = r.get("longitude") or r.get("lon")
        if rlat is None or rlon is None:
            continue
        slat, slon = float(rlat), float(rlon)
        dist = haversine_m(lat, lon, slat, slon)
        if dist > max_distance_m:
            continue
        sid = str(r.get("sensor_id") or r.get("deployment_id") or "FN-SENSOR")
        ev_list = events_by_sensor.get(sid, [])
        depths = [
            float(ev["max_depth_inches"])
            for ev in ev_list
            if ev.get("max_depth_inches") not in (None, "")
        ]
        dates = sorted(
            (str(ev["flood_start_time"])[:10] for ev in ev_list if ev.get("flood_start_time")),
            reverse=True,
        )
        delta_raw = r.get("lowest_point_height_delta_inches")
        offset_note = (
            f"Sensor sits {float(delta_raw):.1f} in above nearby street low point; "
            "street pooling may run deeper."
            if delta_raw is not None and str(delta_raw).strip() != ""
            else "FloodNet measures depth directly under sensor; low points may pool deeper."
        )
        sensors.append(
            FloodNetSensorSummary(
                deployment_id=sid,
                sensor_name=str(
                    r.get("sensor_name") or r.get("street_address") or "FloodNet Sensor"
                ),
                distance_meters=dist,
                recent_event_count=len(ev_list),
                max_depth_inches=round(max(depths), 2) if depths else None,
                last_event_date=dates[0] if dates else None,
                elevation_offset_note=offset_note,
                coordinates=Coordinates(lat=round(slat, 6), lon=round(slon, 6)),
            )
        )
    return sorted(sensors, key=lambda s: s.distance_meters)[:3]
