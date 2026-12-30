"""Unit tests for ADR-002 SQLite WAL cache, parsers, fixtures, and live/degraded connectors."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import httpx
import pytest
from dep_contracts import Borough, LeadStatus, SourceStatus

from .. import (
    AddressNotFoundError,
    GeoDataClient,
    SQLiteCacheStore,
    list_demo_dossiers,
    normalize_lead_status,
)
from ..parsers import parse_water_quality


class TestSQLiteCacheStore:
    def test_wal_mode_hit_miss_swr_and_hard_expiry(self, tmp_path: Path) -> None:
        db = tmp_path / "test_cache.sqlite"
        store = SQLiteCacheStore(db)
        try:
            assert store.get("missing-key", now=1000.0) is None
            store.set(
                "lsl:2048240001",
                "jqfp-uff7",
                [{"tbbl": "2048240001", "material": "Non-Lead"}],
                soft_ttl_seconds=60,
                hard_ttl_seconds=180,
                now=1000.0,
            )

            fresh = store.get("lsl:2048240001", now=1030.0)
            assert fresh is not None
            assert fresh.is_stale is False
            assert fresh.payload[0]["material"] == "Non-Lead"

            stale = store.get("lsl:2048240001", now=1100.0)
            assert stale is not None
            assert stale.is_stale is True

            expired = store.get("lsl:2048240001", now=1250.0)
            assert expired is None

            fallback = store.get_stale_fallback("lsl:2048240001")
            assert fallback is not None
            assert fallback.is_stale is True

            stats = store.stats()
            assert stats["backend"] == "sqlite-wal"
            assert stats["journal_mode"].lower() == "wal"
            assert stats["total_entries"] == 1
            assert stats["hits"] == 1
            assert stats["stale_hits"] >= 1
            assert stats["misses"] == 2
        finally:
            store.close()

    def test_dataset_rows_updated_at_tracking(self) -> None:
        store = SQLiteCacheStore(":memory:")
        try:
            assert store.get_dataset_updated_at("kb2e-tjy3") is None
            store.set_dataset_updated_at("kb2e-tjy3", 1735500000)
            assert store.get_dataset_updated_at("kb2e-tjy3") == 1735500000
        finally:
            store.close()


class TestParsers:
    @pytest.mark.parametrize(
        ("raw", "expected"),
        [
            ("Non-Lead", LeadStatus.NOT_LEAD),
            ("non lead", LeadStatus.NOT_LEAD),
            ("Copper", LeadStatus.NOT_LEAD),
            ("Lead", LeadStatus.LEAD),
            ("Lead Service Line", LeadStatus.LEAD),
            ("Potential Lead", LeadStatus.POTENTIAL_LEAD),
            ("Galvanized", LeadStatus.GALVANIZED_REQUIRING_REPLACEMENT),
            ("Non-Applicable", LeadStatus.UNKNOWN),
            (None, LeadStatus.UNKNOWN),
        ],
    )
    def test_non_lead_and_material_normalization(
        self, raw: str | None, expected: LeadStatus
    ) -> None:
        assert normalize_lead_status(raw) == expected

    def test_water_quality_tidy_parser(self) -> None:
        rows = [
            {
                "analyte": "Field pH",
                "final": "7.35",
                "units": "pH",
                "sampledatetime": "2026-12-14T11:31:00.000",
                "sitestation": "15300RG",
                "system": "Distribution",
            },
            {
                "analyte": "Field pH",
                "final": "7.30",
                "units": "pH",
                "sampledatetime": "2026-12-13T11:31:00.000",
                "sitestation": "15300RG",
                "system": "Distribution",
            },
            {
                "analyte": "Turbidity",
                "final": "0.25",
                "units": "NTU",
                "sampledatetime": "2026-12-14T11:31:00.000",
                "sitestation": "15300RG",
                "system": "Distribution",
            },
        ]
        summary = parse_water_quality(rows)
        assert summary.nearest_station == "15300RG"
        assert len(summary.latest_readings) == 2
        assert {r.analyte for r in summary.latest_readings} == {"Field pH", "Turbidity"}


class TestFixturesAndLiveDegradation:
    def test_five_borough_golden_fixtures_load(self) -> None:
        dossiers = list_demo_dossiers()
        assert len(dossiers) == 5
        boroughs = {d.address.borough for d in dossiers}
        assert boroughs == {
            Borough.MANHATTAN,
            Borough.BRONX,
            Borough.BROOKLYN,
            Borough.QUEENS,
            Borough.STATEN_ISLAND,
        }

    @pytest.mark.asyncio
    async def test_fixture_mode_search_and_lookup(self) -> None:
        client = GeoDataClient(mode="fixture", cache=SQLiteCacheStore(":memory:"))
        matches = await client.search_addresses("Gowanus")
        assert len(matches) >= 1
        assert matches[0].borough == Borough.BROOKLYN

        dossier = await client.get_dossier(bbl="2048240001")
        assert dossier.address.borough == Borough.BRONX
        assert dossier.lead_service_line.status == LeadStatus.NOT_LEAD

        with pytest.raises(AddressNotFoundError):
            await client.get_dossier(bbl="9999999999")

    @pytest.mark.asyncio
    async def test_live_mode_select_projections_cache_and_partial_degradation(self) -> None:
        calls: list[tuple[str, dict[str, str]]] = []

        def handler(request: httpx.Request) -> httpx.Response:
            url = str(request.url)
            params = dict(request.url.params)
            calls.append((url, params))

            if "geosearch.planninglabs.nyc" in url:
                return httpx.Response(
                    200,
                    json={
                        "features": [
                            {
                                "geometry": {"coordinates": [-73.8617, 40.8863]},
                                "properties": {
                                    "label": "3915 WHITE PLAINS RD, Bronx, NY",
                                    "borough": "Bronx",
                                    "pad_bbl": "2048240001",
                                    "pad_bin": "2062885",
                                    "postalcode": "10466",
                                    "neighbourhood": "Wakefield",
                                },
                            }
                        ]
                    },
                )
            if "/api/views/kb2e-tjy3.json" in url:
                return httpx.Response(200, json={"rowsUpdatedAt": 1735600000})
            if "jqfp-uff7" in url:
                assert "$select" in params
                assert params.get("tbbl") == "2048240001"
                return httpx.Response(
                    200,
                    json=[{"tbbl": "2048240001", "material": "Non-Lead", "record_ty": "Records"}],
                )
            if "erm2-nwe9" in url:
                # Simulate upstream 429 rate-limit failure on 311 only
                return httpx.Response(429, json={"error": "rate_limited"})
            if "64uk-42ks" in url:
                return httpx.Response(
                    200, json=[{"yearbuilt": "1950", "bldgclass": "B1", "unitsres": "2"}]
                )
            return httpx.Response(200, json=[])

        cache = SQLiteCacheStore(":memory:")
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as http_client:
            client = GeoDataClient(mode="live", cache=cache, http_client=http_client)
            updated = await client.check_dataset_updated("kb2e-tjy3")
            assert updated is True
            assert await client.check_dataset_updated("kb2e-tjy3") is False

            dossier = await client.get_dossier(query="3915 White Plains Rd, Bronx, NY")
            assert dossier.address.bbl == "2048240001"
            assert dossier.building.pre_1961_lead_era is True
            assert dossier.lead_service_line.status == LeadStatus.NOT_LEAD

            by_id: dict[str, Any] = {s.source_id: s for s in dossier.sources}
            assert by_id["jqfp-uff7"].status == SourceStatus.LIVE
            assert by_id["erm2-nwe9"].status == SourceStatus.DEGRADED

            # Second call should serve non-failed datasets directly from SQLite cache
            calls_before = len(calls)
            dossier_2 = await client.get_dossier(query="3915 White Plains Rd, Bronx, NY")
            assert dossier_2.address.bbl == "2048240001"
            # Only the previously failed 311 endpoint should be retried on warm cache
            assert len(calls) - calls_before == 1
        cache.close()


def test_parse_flood_sensors_joins_events_and_elevation_delta() -> None:
    from ..parsers import parse_flood_sensors

    sensors = [
        {
            "sensor_id": "BK-union-st-1",
            "sensor_name": "BK - Union St/Nevins St",
            "latitude": "40.6775",
            "longitude": "-73.9875",
            "lowest_point_height_delta_inches": "7.09",
        }
    ]
    events = [
        {
            "sensor_id": "BK-union-st-1",
            "flood_start_time": "2026-10-30T14:20:00.000",
            "max_depth_inches": "9.57",
        },
        {
            "sensor_id": "BK-union-st-1",
            "flood_start_time": "2026-08-19T11:05:00.000",
            "max_depth_inches": "3.12",
        },
    ]
    parsed = parse_flood_sensors(sensors, 40.6774, -73.9874, events_rows=events)
    assert len(parsed) == 1
    assert parsed[0].deployment_id == "BK-union-st-1"
    assert parsed[0].recent_event_count == 2
    assert parsed[0].max_depth_inches == 9.57
    assert parsed[0].last_event_date == "2026-10-30"
    assert parsed[0].elevation_offset_note is not None
    assert "7.1 in" in parsed[0].elevation_offset_note
