"""Async NYC GeoSearch v2 + Socrata SODA client with 3-tier cache & graceful degradation."""

from __future__ import annotations

import asyncio
import os
from datetime import UTC, datetime
from typing import Any

import httpx
from dep_contracts import (
    AddressDossier,
    AddressResolution,
    SourceFreshness,
    SourceStatus,
)

from .cache import CacheStore, SQLiteCacheStore
from .fixtures import (
    find_fixture_by_bbl,
    find_fixture_by_query,
    list_demo_dossiers,
    search_fixture_addresses,
)
from .parsers import (
    parse_catch_basins,
    parse_complaints_311,
    parse_flood_sensors,
    parse_geosearch_feature,
    parse_green_infra,
    parse_lsl,
    parse_outfall,
    parse_permits,
    parse_pluto,
    parse_water_quality,
)
from .queries import (
    GEOSEARCH_URL,
    SOCRATA_RESOURCE_URL,
    SOCRATA_SELECTS,
    SOCRATA_VIEW_META_URL,
    build_dossier_query_specs,
    build_flood_events_params,
)


class AddressNotFoundError(LookupError):
    """Raised when an NYC address or BBL cannot be resolved."""


def _utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


class GeoDataClient:
    """Zero-scraping NYC Open Data & GeoSearch client supporting fixture and live modes."""

    def __init__(
        self,
        mode: str | None = None,
        cache: CacheStore | None = None,
        http_client: httpx.AsyncClient | None = None,
        timeout_seconds: float = 10.0,
    ) -> None:
        raw_mode = mode if mode is not None else os.getenv("GEODATA_MODE", "fixture")
        self.mode = raw_mode.strip().lower()
        self.cache: CacheStore = cache if cache is not None else SQLiteCacheStore()
        self._external_http = http_client
        self._timeout = timeout_seconds
        self._app_token = os.getenv("NYC_OPENDATA_APP_TOKEN")
        self._bg_tasks: set[asyncio.Task[None]] = set()

    def _headers(self) -> dict[str, str]:
        headers = {"User-Agent": "MyBlockDEP/0.1 (NYC DEP Civic Intelligence)"}
        if self._app_token:
            headers["X-App-Token"] = self._app_token
        return headers

    async def _http_get_json(self, url: str, params: dict[str, Any]) -> Any:
        if self._external_http is not None:
            resp = await self._external_http.get(url, params=params, headers=self._headers())
            resp.raise_for_status()
            return resp.json()
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            resp = await client.get(url, params=params, headers=self._headers())
            resp.raise_for_status()
            return resp.json()

    async def check_dataset_updated(self, dataset_id: str) -> bool:
        """Check Socrata /api/views/<id>.json rowsUpdatedAt (~2KB) before syncing."""
        meta = await self._http_get_json(SOCRATA_VIEW_META_URL.format(dataset_id=dataset_id), {})
        remote_ts = int(meta.get("rowsUpdatedAt") or 0)
        cached_ts = self.cache.get_dataset_updated_at(dataset_id)
        if remote_ts and cached_ts != remote_ts:
            self.cache.set_dataset_updated_at(dataset_id, remote_ts)
            return True
        return cached_ts is None

    async def _refresh_in_background(
        self, cache_key: str, source_id: str, url: str, params: dict[str, Any]
    ) -> None:
        try:
            payload = await self._http_get_json(url, params)
            self.cache.set(cache_key, source_id, payload)
        except Exception:
            return

    async def _fetch_cached_source(
        self,
        cache_key: str,
        source_id: str,
        source_name: str,
        url: str,
        params: dict[str, Any],
        default_value: Any,
    ) -> tuple[Any, SourceFreshness]:
        now_iso = _utc_now()
        cached = self.cache.get(cache_key)
        if cached is not None:
            note = "cache_hit"
            if cached.is_stale:
                note = "stale_while_revalidate"
                task = asyncio.create_task(
                    self._refresh_in_background(cache_key, source_id, url, params)
                )
                self._bg_tasks.add(task)
                task.add_done_callback(self._bg_tasks.discard)
            count = len(cached.payload) if isinstance(cached.payload, list) else 1
            return cached.payload, SourceFreshness(
                source_id=source_id,
                source_name=source_name,
                status=SourceStatus.LIVE,
                fetched_at_utc=datetime.fromtimestamp(cached.fetched_at, tz=UTC).strftime(
                    "%Y-%m-%dT%H:%M:%SZ"
                ),
                record_count=count,
                note=note,
            )

        try:
            payload = await self._http_get_json(url, params)
            self.cache.set(cache_key, source_id, payload)
            count = len(payload) if isinstance(payload, list) else (1 if payload else 0)
            return payload, SourceFreshness(
                source_id=source_id,
                source_name=source_name,
                status=SourceStatus.LIVE,
                fetched_at_utc=now_iso,
                record_count=count,
            )
        except Exception as exc:
            stale = self.cache.get_stale_fallback(cache_key)
            if stale is not None:
                count = len(stale.payload) if isinstance(stale.payload, list) else 1
                return stale.payload, SourceFreshness(
                    source_id=source_id,
                    source_name=source_name,
                    status=SourceStatus.DEGRADED,
                    fetched_at_utc=datetime.fromtimestamp(stale.fetched_at, tz=UTC).strftime(
                        "%Y-%m-%dT%H:%M:%SZ"
                    ),
                    record_count=count,
                    note="served_stale_after_upstream_error",
                )
            return default_value, SourceFreshness(
                source_id=source_id,
                source_name=source_name,
                status=SourceStatus.DEGRADED,
                fetched_at_utc=now_iso,
                record_count=0,
                note=f"upstream_error:{type(exc).__name__}",
            )

    async def search_addresses(self, query: str, limit: int = 5) -> list[AddressResolution]:
        """Autocomplete NYC addresses via fixtures or live GeoSearch v2."""
        if self.mode == "fixture" or not query.strip():
            return search_fixture_addresses(query, limit=limit)

        cache_key = f"geosearch:search:{query.strip().lower()}:{limit}"
        payload, _ = await self._fetch_cached_source(
            cache_key,
            "geosearch-v2",
            "NYC Planning GeoSearch v2",
            GEOSEARCH_URL,
            {"text": query, "size": limit},
            {"features": []},
        )
        results: list[AddressResolution] = []
        for feat in (payload or {}).get("features", []):
            parsed = parse_geosearch_feature(query, feat)
            if parsed is not None:
                results.append(parsed)
        return results or search_fixture_addresses(query, limit=limit)

    async def get_dossier(self, query: str | None = None, bbl: str | None = None) -> AddressDossier:
        """Assemble an AddressDossier in fixture or live mode with partial degradation."""
        if self.mode == "fixture":
            if bbl:
                found = find_fixture_by_bbl(bbl)
                if found is not None:
                    return found
                raise AddressNotFoundError(f"No fixture dossier found for BBL {bbl}")
            if query:
                found = find_fixture_by_query(query)
                if found is not None:
                    return found
                raise AddressNotFoundError("No fixture dossier matched the requested address")
            raise ValueError("Either query or bbl must be provided")

        if bbl:
            fixture = find_fixture_by_bbl(bbl)
            if fixture is not None and not query:
                query = fixture.address.query
        if not query:
            raise ValueError("query is required in live mode when BBL is not in fixtures")

        geo_payload, geo_src = await self._fetch_cached_source(
            f"geosearch:resolve:{query.strip().lower()}",
            "geosearch-v2",
            "NYC Planning GeoSearch v2",
            GEOSEARCH_URL,
            {"text": query, "size": 1},
            {"features": []},
        )
        features = (geo_payload or {}).get("features") or []
        addr = parse_geosearch_feature(query, features[0]) if features else None
        if addr is None:
            fallback = find_fixture_by_query(query)
            if fallback is not None:
                return fallback
            raise AddressNotFoundError("Could not resolve NYC address via GeoSearch v2")

        return await self._assemble_live_dossier(addr, geo_src)

    async def _assemble_live_dossier(
        self, addr: AddressResolution, geo_src: SourceFreshness
    ) -> AddressDossier:
        lat, lon = addr.coordinates.lat, addr.coordinates.lon
        specs = build_dossier_query_specs(addr)
        fetched = await asyncio.gather(
            *[
                self._fetch_cached_source(
                    key,
                    ds_id,
                    name,
                    SOCRATA_RESOURCE_URL.format(dataset_id=ds_id),
                    params,
                    [],
                )
                for key, ds_id, name, params in specs
            ]
        )
        rows_list = [r for r, _ in fetched]
        sources = [geo_src, *(s for _, s in fetched)]

        nearby_sensors = parse_flood_sensors(rows_list[8], lat, lon)
        if nearby_sensors:
            sids = [s.deployment_id for s in nearby_sensors]
            ev_rows, ev_src = await self._fetch_cached_source(
                f"floodnet:events:{','.join(sorted(sids))}",
                "aq7i-eu5q",
                "FloodNet Street Flooding Events",
                SOCRATA_RESOURCE_URL.format(dataset_id="aq7i-eu5q"),
                build_flood_events_params(sids),
                [],
            )
            sources.append(ev_src)
            nearby_sensors = parse_flood_sensors(rows_list[8], lat, lon, events_rows=ev_rows)

        return AddressDossier(
            address=addr,
            building=parse_pluto(rows_list[0]),
            lead_service_line=parse_lsl(rows_list[1], addr.borough),
            water_quality=parse_water_quality(rows_list[2]),
            catch_basins=parse_catch_basins(rows_list[3], lat, lon),
            green_infrastructure=parse_green_infra(rows_list[4], lat, lon),
            nearest_outfall=parse_outfall(rows_list[5], lat, lon),
            recent_permits=parse_permits(rows_list[6]),
            complaints_311=parse_complaints_311(rows_list[7]),
            flood_sensors=nearby_sensors,
            sources=sources,
        )


_DEFAULT_CLIENT: GeoDataClient | None = None


def get_default_client() -> GeoDataClient:
    """Return a singleton GeoDataClient configured from environment variables."""
    global _DEFAULT_CLIENT
    if _DEFAULT_CLIENT is None:
        _DEFAULT_CLIENT = GeoDataClient()
    return _DEFAULT_CLIENT


async def search_addresses(query: str, limit: int = 5) -> list[AddressResolution]:
    """Convenience helper delegating address autocomplete to the default GeoDataClient."""
    return await get_default_client().search_addresses(query, limit=limit)


__all__ = [
    "AddressNotFoundError",
    "GeoDataClient",
    "SOCRATA_SELECTS",
    "get_default_client",
    "list_demo_dossiers",
    "search_addresses",
]
