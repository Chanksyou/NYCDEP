"""ADR-002 Socrata SODA $select projections and targeted query spec builders."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

from dep_contracts import AddressResolution

from .parsers import normalize_bbl

GEOSEARCH_URL = "https://geosearch.planninglabs.nyc/v2/search"
SOCRATA_RESOURCE_URL = "https://data.cityofnewyork.us/resource/{dataset_id}.json"
SOCRATA_VIEW_META_URL = "https://data.cityofnewyork.us/api/views/{dataset_id}.json"

# Explicit column projections per ADR-002 to minimize upstream payload sizes.
SOCRATA_SELECTS: dict[str, str] = {
    "64uk-42ks": "bbl,yearbuilt,bldgclass,unitsres",
    "jqfp-uff7": "tbbl,material,record_ty,city_owned",
    "bkwf-xfky": "sampledatetime,sitestation,site,analyte,final,units,system,borough",
    "2w2g-fk3i": "unitid,latitude,longitude",
    "df32-vzax": "asset_id,gi_id,project_na,asset_type,status,sewer_type,the_geom",
    "8rjn-kpsh": "unitid,outfall_ty,receiving_,treatment_,latitude,longitude",
    "hphy-6g7m": "permitnumber,applicationtype,requeststatus,issuancedate",
    "erm2-nwe9": "unique_key,created_date,complaint_type",
    "kb2e-tjy3": "sensor_id,sensor_name,latitude,longitude,lowest_point_height_delta_inches",
    "aq7i-eu5q": "sensor_id,flood_start_time,max_depth_inches",
}


def build_flood_events_params(sensor_ids: list[str]) -> dict[str, Any]:
    """Build targeted Socrata query fetching recent FloodNet events for specific sensor IDs."""
    quoted = ",".join(f"'{sid.replace(chr(39), '')}'" for sid in sensor_ids if sid)
    return {
        "$select": SOCRATA_SELECTS["aq7i-eu5q"],
        "$where": f"sensor_id in({quoted})",
        "$order": "flood_start_time DESC",
        "$limit": 200,
    }


def build_dossier_query_specs(
    addr: AddressResolution,
) -> list[tuple[str, str, str, dict[str, Any]]]:
    """Build targeted Socrata query specs (cache_key, dataset_id, source_name, params)."""
    lat, lon = addr.coordinates.lat, addr.coordinates.lon
    bbl = normalize_bbl(addr.bbl)
    grid = f"{round(lat, 3)}:{round(lon, 3)}"
    since_90d = (datetime.now(UTC) - timedelta(days=90)).strftime("%Y-%m-%dT00:00:00")

    return [
        (
            f"pluto:{bbl}",
            "64uk-42ks",
            "NYC PLUTO",
            {"$select": SOCRATA_SELECTS["64uk-42ks"], "bbl": f"{bbl}.00000000", "$limit": 1},
        ),
        (
            f"lsl:{bbl}",
            "jqfp-uff7",
            "DEP Lead Service Line Coordinates",
            {"$select": SOCRATA_SELECTS["jqfp-uff7"], "tbbl": bbl, "$limit": 2},
        ),
        (
            f"wq:{addr.borough.value.lower()}",
            "bkwf-xfky",
            "DEP Distribution Water Quality",
            {
                "$select": SOCRATA_SELECTS["bkwf-xfky"],
                "$where": f"upper(borough)='{addr.borough.value.upper()}'",
                "$order": "sampledatetime DESC",
                "$limit": 30,
            },
        ),
        (
            f"cb:{grid}",
            "2w2g-fk3i",
            "NYCDEP Citywide Catch Basins",
            {
                "$select": SOCRATA_SELECTS["2w2g-fk3i"],
                "$where": f"within_circle(the_geom, {lat}, {lon}, 250)",
                "$limit": 50,
            },
        ),
        (
            f"gi:{grid}",
            "df32-vzax",
            "DEP Green Infrastructure (Point Layer)",
            {
                "$select": SOCRATA_SELECTS["df32-vzax"],
                "$where": f"within_circle(the_geom, {lat}, {lon}, 500)",
                "$limit": 25,
            },
        ),
        (
            f"outfall:{grid}",
            "8rjn-kpsh",
            "DEP Citywide Outfalls",
            {
                "$select": SOCRATA_SELECTS["8rjn-kpsh"],
                "$where": f"within_circle(the_geom, {lat}, {lon}, 3000)",
                "$limit": 10,
            },
        ),
        (
            f"permits:{bbl}",
            "hphy-6g7m",
            "DEP Water & Sewer Permits",
            {
                "$select": SOCRATA_SELECTS["hphy-6g7m"],
                "propertyblock": str(int(bbl[1:6])),
                "propertylot": str(int(bbl[6:10])),
                "$limit": 5,
            },
        ),
        (
            f"311:{grid}",
            "erm2-nwe9",
            "NYC 311 Service Requests (DEP)",
            {
                "$select": SOCRATA_SELECTS["erm2-nwe9"],
                "$where": (
                    f"agency='DEP' AND created_date >= '{since_90d}' "
                    f"AND within_circle(location, {lat}, {lon}, 400)"
                ),
                "$limit": 100,
            },
        ),
        (
            "floodnet:sensors:all",
            "kb2e-tjy3",
            "FloodNet Sensor Deployment Metadata",
            {"$select": SOCRATA_SELECTS["kb2e-tjy3"], "$limit": 500},
        ),
    ]
