"""Keep live lookups separate from examples and preserve stale record provenance."""

import asyncio
from datetime import UTC, datetime
from time import time

import httpx
import pytest
from dep_contracts import Borough, LeadStatus, SourceStatus

from .. import AddressNotFoundError, GeoDataClient, SQLiteCacheStore, list_demo_dossiers
from ..parsers import parse_lsl, parse_water_quality


def test_every_demo_source_is_identified() -> None:
    for dossier in list_demo_dossiers():
        assert dossier.sources
        assert all(s.status == SourceStatus.FIXTURE for s in dossier.sources)


@pytest.mark.asyncio
@pytest.mark.parametrize("code", [200, 503])
async def test_live_lookup_never_substitutes_a_demo(code: int) -> None:
    transport = httpx.MockTransport(lambda _: httpx.Response(code, json={"features": []}))
    async with httpx.AsyncClient(transport=transport) as http:
        cache = SQLiteCacheStore(":memory:")
        client = GeoDataClient(mode="live", cache=cache, http_client=http)
        query = list_demo_dossiers()[0].address.query
        assert await client.search_addresses(query) == []
        assert await client.search_addresses("") == []
        with pytest.raises(AddressNotFoundError):
            await client.get_dossier(query=query)
        cache.close()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("age", "note"),
    [(60, "stale_while_revalidate"), (600, "served_stale_after_upstream_error")],
)
async def test_delayed_sources_keep_original_retrieval_time(age: int, note: str) -> None:
    cache = SQLiteCacheStore(":memory:")
    original = time() - age
    rows = [{"material": "Lead"}]
    cache.set("key", "jqfp-uff7", rows, soft_ttl_seconds=30, hard_ttl_seconds=300, now=original)
    transport = httpx.MockTransport(lambda _: httpx.Response(503))
    async with httpx.AsyncClient(transport=transport) as http:
        client = GeoDataClient(mode="live", cache=cache, http_client=http)
        result, source = await client._fetch_cached_source(
            "key", "jqfp-uff7", "Lines", "https://example.org", {}, []
        )
        await asyncio.gather(*client._bg_tasks)
        assert result == rows
        assert source.status == SourceStatus.DEGRADED
        assert source.note == note
        assert source.fetched_at_utc == datetime.fromtimestamp(original, UTC).strftime(
            "%Y-%m-%dT%H:%M:%SZ"
        )
    cache.close()


def test_ambiguous_lot_and_borough_do_not_establish_material_or_program_coverage() -> None:
    rows = [{"material": "Non-Lead"}, {"material": "Lead"}]
    assert parse_lsl(rows, Borough.BRONX).status == LeadStatus.UNKNOWN
    assert not parse_lsl(rows[1:], Borough.BRONX).in_active_free_replacement_zone


def test_missing_sample_result_does_not_mask_a_zero_reading() -> None:
    sample = {"analyte": "Turbidity", "sampledatetime": "2026-12-01T00:00:00"}
    water = parse_water_quality([sample, {**sample, "final": 0}])
    assert water.latest_readings[0].value == "0"
