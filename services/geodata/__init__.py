"""Lane 1: NYC GeoSearch v2, Socrata SODA connectors, golden fixtures, and SQLite WAL cache."""

from .cache import (
    SOURCE_TTLS,
    TTL_24_HOURS,
    TTL_30_DAYS,
    TTL_30_MINUTES,
    CacheEntry,
    CacheStore,
    SQLiteCacheStore,
)
from .client import (
    SOCRATA_SELECTS,
    AddressNotFoundError,
    GeoDataClient,
    get_default_client,
    search_addresses,
)
from .fixtures import (
    find_fixture_by_bbl,
    find_fixture_by_query,
    list_demo_dossiers,
    search_fixture_addresses,
)
from .parsers import normalize_bbl, normalize_lead_status

__all__ = [
    "AddressNotFoundError",
    "CacheEntry",
    "CacheStore",
    "GeoDataClient",
    "SOCRATA_SELECTS",
    "SOURCE_TTLS",
    "SQLiteCacheStore",
    "TTL_24_HOURS",
    "TTL_30_DAYS",
    "TTL_30_MINUTES",
    "find_fixture_by_bbl",
    "find_fixture_by_query",
    "get_default_client",
    "list_demo_dossiers",
    "normalize_bbl",
    "normalize_lead_status",
    "search_addresses",
    "search_fixture_addresses",
]
