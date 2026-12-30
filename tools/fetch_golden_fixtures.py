#!/usr/bin/env python3
"""Fetch trimmed, schema-valid 5-borough golden AddressDossier fixtures from live NYC APIs."""

from __future__ import annotations

import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "packages/contracts/python"))
sys.path.insert(0, str(ROOT / "tools"))

from _fixture_helpers import (  # noqa: E402
    ACTIVE_LSL_ZONES,
    haversine_m,
    normalize_lead_status,
    resolve_address,
    safe_fetch,
    socrata_get,
)
from dep_contracts import (  # noqa: E402
    AddressDossier,
    Borough,
    BuildingContext,
    CatchBasinSummary,
    Complaint311Summary,
    Coordinates,
    FloodNetSensorSummary,
    GreenInfraAsset,
    LeadServiceLineStatus,
    LeadStatus,
    OutfallSummary,
    PermitRecord,
    SourceFreshness,
    WaterQualityReading,
    WaterQualitySummary,
)

GOLDEN_TARGETS: list[tuple[str, str, bool]] = [
    ("queens_dep_hq.json", "59-17 Junction Blvd, Queens, NY", False),
    ("bronx_cb12_lsl.json", "3915 White Plains Rd, Bronx, NY", True),
    ("brooklyn_gowanus_flood.json", "450 Union St, Brooklyn, NY", True),
    ("manhattan_harlem_brownstone.json", "215 W 125th St, Manhattan, NY", True),
    ("staten_island_midland_beach.json", "500 Father Capodanno Blvd, Staten Island, NY", False),
]


def build_fixture(query: str, ej_flag: bool) -> AddressDossier:
    now = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    sources: list[SourceFreshness] = []
    addr = resolve_address(query, sources, now)
    lat, lon, bbl, boro = addr.coordinates.lat, addr.coordinates.lon, addr.bbl, addr.borough

    pluto_rows = safe_fetch(
        sources,
        now,
        "64uk-42ks",
        "NYC PLUTO",
        lambda: socrata_get("64uk-42ks", {"bbl": f"{bbl}.00000000", "$limit": 1}),
    )
    bldg = BuildingContext(ejnyc_priority_area=ej_flag)
    if pluto_rows:
        r = pluto_rows[0]
        yb = int(float(r["yearbuilt"])) if r.get("yearbuilt") else None
        bldg = BuildingContext(
            year_built=yb if yb and yb > 1700 else None,
            pre_1961_lead_era=(yb < 1961) if (yb and yb > 1700) else None,
            building_class=r.get("bldgclass"),
            units_residential=int(float(r["unitsres"])) if r.get("unitsres") else None,
            ejnyc_priority_area=ej_flag,
        )

    lsl_rows = safe_fetch(
        sources,
        now,
        "jqfp-uff7",
        "DEP Lead Service Line Coordinates",
        lambda: socrata_get("jqfp-uff7", {"tbbl": bbl, "$limit": 2}),
    )
    lsl = LeadServiceLineStatus(
        status=LeadStatus.UNKNOWN,
        in_active_free_replacement_zone=(boro == Borough.BRONX),
        replacement_zone_note=ACTIVE_LSL_ZONES.get(boro.value),
    )
    if lsl_rows:
        r = lsl_rows[0]
        co = str(r.get("city_owned", "")).lower()
        lsl = LeadServiceLineStatus(
            status=normalize_lead_status(r.get("material")),
            raw_material=r.get("material"),
            record_type=r.get("record_ty"),
            city_owned=(co in ("true", "yes", "y", "1")) if co else None,
            in_active_free_replacement_zone=(boro == Borough.BRONX),
            replacement_zone_note=ACTIVE_LSL_ZONES.get(boro.value),
        )

    wq_rows = safe_fetch(
        sources,
        now,
        "bkwf-xfky",
        "DEP Distribution Water Quality",
        lambda: socrata_get(
            "bkwf-xfky",
            {
                "$where": f"upper(borough)='{boro.value.upper()}'",
                "$order": "sampledatetime DESC",
                "$limit": 25,
            },
        ),
    )
    seen: set[str] = set()
    readings: list[WaterQualityReading] = []
    for r in wq_rows:
        an = r.get("analyte")
        if an and an not in seen:
            seen.add(an)
            readings.append(
                WaterQualityReading(
                    analyte=str(an),
                    value=str(r.get("final", "")),
                    units=r.get("units"),
                    sample_datetime=str(r.get("sampledatetime", "")),
                    site_station=str(r.get("sitestation") or r.get("site") or "DEP Station"),
                    system=r.get("system"),
                )
            )
            if len(readings) >= 5:
                break
    wq = WaterQualitySummary(
        nearest_station=readings[0].site_station if readings else None,
        supply_system=readings[0].system if readings else None,
        latest_readings=readings,
    )

    cb_rows = safe_fetch(
        sources,
        now,
        "2w2g-fk3i",
        "NYCDEP Citywide Catch Basins",
        lambda: socrata_get(
            "2w2g-fk3i", {"$where": f"within_circle(the_geom, {lat}, {lon}, 250)", "$limit": 50}
        ),
    )
    cb_dists = sorted(
        (haversine_m(lat, lon, float(r["latitude"]), float(r["longitude"])), r.get("unitid"))
        for r in cb_rows
        if r.get("latitude") and r.get("longitude")
    )
    basins = CatchBasinSummary(
        nearby_count_250m=len(cb_rows),
        nearest_unit_id=cb_dists[0][1] if cb_dists else None,
        nearest_distance_meters=cb_dists[0][0] if cb_dists else None,
    )

    gi_rows = safe_fetch(
        sources,
        now,
        "df32-vzax",
        "DEP Green Infrastructure (Point Layer)",
        lambda: socrata_get(
            "df32-vzax", {"$where": f"within_circle(the_geom, {lat}, {lon}, 500)", "$limit": 10}
        ),
    )
    gi_assets = sorted(
        [
            GreenInfraAsset(
                asset_id=str(r.get("asset_id") or r.get("gi_id") or "GI"),
                asset_type=str(r.get("asset_type") or "Green Infrastructure"),
                status=str(r.get("status") or "Unknown"),
                sewer_type=r.get("sewer_type"),
                project_name=r.get("project_na"),
                distance_meters=haversine_m(
                    lat,
                    lon,
                    float(r["the_geom"]["coordinates"][1]),
                    float(r["the_geom"]["coordinates"][0]),
                ),
                coordinates=Coordinates(
                    lat=round(float(r["the_geom"]["coordinates"][1]), 6),
                    lon=round(float(r["the_geom"]["coordinates"][0]), 6),
                ),
            )
            for r in gi_rows
            if isinstance(r.get("the_geom"), dict)
            and len(r["the_geom"].get("coordinates", [])) >= 2
        ],
        key=lambda a: a.distance_meters,
    )

    of_rows = safe_fetch(
        sources,
        now,
        "8rjn-kpsh",
        "DEP Citywide Outfalls",
        lambda: socrata_get(
            "8rjn-kpsh", {"$where": f"within_circle(the_geom, {lat}, {lon}, 3000)", "$limit": 10}
        ),
    )
    outfalls = sorted(
        [
            OutfallSummary(
                unit_id=str(r.get("unitid") or "OUTFALL"),
                outfall_type=r.get("outfall_ty"),
                receiving_water=r.get("receiving_"),
                treatment_plant=r.get("treatment_"),
                distance_meters=haversine_m(lat, lon, float(r["latitude"]), float(r["longitude"])),
            )
            for r in of_rows
            if r.get("latitude") and r.get("longitude")
        ],
        key=lambda o: o.distance_meters,
    )

    p_rows = safe_fetch(
        sources,
        now,
        "hphy-6g7m",
        "DEP Water & Sewer Permits",
        lambda: socrata_get(
            "hphy-6g7m",
            {"propertyblock": str(int(bbl[1:6])), "propertylot": str(int(bbl[6:10])), "$limit": 5},
        ),
    )
    permits = [
        PermitRecord(
            permit_number=str(r.get("permitnumber") or "N/A"),
            application_type=str(r.get("applicationtype") or "Permit"),
            request_status=str(r.get("requeststatus") or "Unknown"),
            issuance_date=r.get("issuancedate"),
        )
        for r in p_rows
    ]

    c_rows = safe_fetch(
        sources,
        now,
        "erm2-nwe9",
        "NYC 311 Service Requests (DEP)",
        lambda: socrata_get(
            "erm2-nwe9",
            {
                "$where": (
                    "agency='DEP' AND created_date >= '2026-10-01T00:00:00' "
                    f"AND within_circle(location, {lat}, {lon}, 400)"
                ),
                "$limit": 100,
            },
        ),
    )
    counts: dict[str, int] = {}
    for r in c_rows:
        ct = str(r.get("complaint_type") or "Other")
        counts[ct] = counts.get(ct, 0) + 1
    top_311 = dict(sorted(counts.items(), key=lambda kv: kv[1], reverse=True)[:5])

    fn_rows = safe_fetch(
        sources,
        now,
        "kb2e-tjy3",
        "FloodNet Sensor Deployment Metadata",
        lambda: socrata_get("kb2e-tjy3", {"$limit": 500}),
    )
    sensors = sorted(
        [
            FloodNetSensorSummary(
                deployment_id=str(r.get("deployment_id") or r.get("sensor_id") or "FN-SENSOR"),
                sensor_name=str(
                    r.get("sensor_name") or r.get("street_address") or "FloodNet Sensor"
                ),
                distance_meters=haversine_m(
                    lat,
                    lon,
                    float(r.get("latitude") or r["lat"]),
                    float(r.get("longitude") or r["lon"]),
                ),
                elevation_offset_note=(
                    "FloodNet measures depth under sensor; low points may pool deeper."
                ),
            )
            for r in fn_rows
            if (r.get("latitude") or r.get("lat")) and (r.get("longitude") or r.get("lon"))
        ],
        key=lambda s: s.distance_meters,
    )
    sensors = [s for s in sensors if s.distance_meters <= 1500][:3]

    return AddressDossier(
        address=addr,
        building=bldg,
        lead_service_line=lsl,
        water_quality=wq,
        flood_sensors=sensors,
        catch_basins=basins,
        green_infrastructure=gi_assets[:5],
        nearest_outfall=outfalls[0] if outfalls else None,
        recent_permits=permits,
        complaints_311=Complaint311Summary(
            total_90d_within_400m=len(c_rows), top_complaint_types=top_311
        ),
        sources=sources,
    )


def main() -> int:
    out_dir = ROOT / "fixtures/addresses"
    out_dir.mkdir(parents=True, exist_ok=True)
    for filename, query, ej_flag in GOLDEN_TARGETS:
        dossier = build_fixture(query, ej_flag)
        (out_dir / filename).write_text(dossier.model_dump_json(indent=2) + "\n", encoding="utf-8")
        print(f"Saved {filename}: {dossier.address.borough.value} BBL={dossier.address.bbl}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
