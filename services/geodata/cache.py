"""ADR-002 3-tier persistent SQLite WAL cache with Stale-While-Revalidate (SWR)."""

from __future__ import annotations

import json
import os
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

from ._mem_cache import MemoryCacheBackend

try:
    import sqlite3
except ImportError:  # Cloud Run minimal python313 base image omits libsqlite3.so.0
    sqlite3 = None  # type: ignore[assignment]

TTL_30_DAYS = 30 * 24 * 60 * 60
TTL_24_HOURS = 24 * 60 * 60
TTL_30_MINUTES = 30 * 60

SOURCE_TTLS: dict[str, int] = {
    "geosearch-v2": TTL_30_DAYS,
    "64uk-42ks": TTL_30_DAYS,
    "jqfp-uff7": TTL_30_DAYS,
    "2w2g-fk3i": TTL_30_DAYS,
    "df32-vzax": TTL_30_DAYS,
    "8rjn-kpsh": TTL_30_DAYS,
    "kb2e-tjy3": TTL_30_DAYS,
    "hphy-6g7m": TTL_24_HOURS,
    "bkwf-xfky": TTL_24_HOURS,
    "erm2-nwe9": TTL_30_MINUTES,
    "aq7i-eu5q": TTL_30_MINUTES,
}

DEFAULT_CACHE_PATH = Path(__file__).resolve().parents[2] / "data" / "cache" / "myblock_dep.sqlite"


@dataclass(frozen=True)
class CacheEntry:
    key: str
    source_id: str
    payload: Any
    fetched_at: float
    soft_ttl_seconds: int
    hard_ttl_seconds: int
    is_stale: bool


class CacheStore(Protocol):
    """Swappable cache contract (SQLite WAL locally; Postgres/Redis in cloud)."""

    def get(self, key: str, now: float | None = None) -> CacheEntry | None: ...

    def get_stale_fallback(self, key: str) -> CacheEntry | None: ...

    def set(
        self,
        key: str,
        source_id: str,
        payload: Any,
        soft_ttl_seconds: int | None = None,
        hard_ttl_seconds: int | None = None,
        now: float | None = None,
    ) -> None: ...

    def get_dataset_updated_at(self, dataset_id: str) -> int | None: ...

    def set_dataset_updated_at(
        self, dataset_id: str, rows_updated_at: int, now: float | None = None
    ) -> None: ...

    def stats(self) -> dict[str, Any]: ...


class SQLiteCacheStore:
    """Persistent SQLite WAL cache implementing tiered TTLs and SWR."""

    def __init__(self, db_path: str | Path | None = None) -> None:
        env_path = os.getenv("GEODATA_CACHE_PATH")
        resolved = Path(db_path) if db_path is not None else Path(env_path or DEFAULT_CACHE_PATH)
        self._is_memory = str(db_path) == ":memory:"
        self._db_path = ":memory:" if self._is_memory else str(resolved)
        self._lock = threading.RLock()
        self._hits = 0
        self._misses = 0
        self._stale_hits = 0
        self._mem: MemoryCacheBackend | None = None
        self._conn: Any = None
        if sqlite3 is None:
            self._mem = MemoryCacheBackend()
            return
        if not self._is_memory:
            resolved.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(self._db_path, check_same_thread=False)
        self._init_db()

    def _init_db(self) -> None:
        with self._lock:
            cur = self._conn.cursor()
            if not self._is_memory:
                cur.execute("PRAGMA journal_mode=WAL;")
                cur.execute("PRAGMA synchronous=NORMAL;")
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS cache_entries (
                    cache_key TEXT PRIMARY KEY,
                    source_id TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    fetched_at REAL NOT NULL,
                    soft_ttl_seconds INTEGER NOT NULL,
                    hard_ttl_seconds INTEGER NOT NULL
                )
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS dataset_meta (
                    dataset_id TEXT PRIMARY KEY,
                    rows_updated_at INTEGER NOT NULL,
                    checked_at REAL NOT NULL
                )
                """
            )
            self._conn.commit()

    def close(self) -> None:
        if self._mem is not None:
            self._mem.close()
            return
        with self._lock:
            self._conn.close()

    def get(self, key: str, now: float | None = None) -> CacheEntry | None:
        if self._mem is not None:
            hit = self._mem.get(key, now=now)
            if hit is None:
                return None
            return CacheEntry(key=key, source_id=hit[0], payload=hit[1], fetched_at=hit[2],
                              soft_ttl_seconds=hit[3], hard_ttl_seconds=hit[4], is_stale=hit[5])
        ts = time.time() if now is None else now
        with self._lock:
            row = self._conn.execute(
                """
                SELECT source_id, payload_json, fetched_at, soft_ttl_seconds, hard_ttl_seconds
                FROM cache_entries WHERE cache_key = ?
                """,
                (key,),
            ).fetchone()
            if row is None:
                self._misses += 1
                return None
            source_id, payload_json, fetched_at, soft_ttl, hard_ttl = row
            age = ts - float(fetched_at)
            if age > float(hard_ttl):
                self._misses += 1
                return None
            is_stale = age > float(soft_ttl)
            if is_stale:
                self._stale_hits += 1
            else:
                self._hits += 1
            return CacheEntry(
                key=key,
                source_id=str(source_id),
                payload=json.loads(str(payload_json)),
                fetched_at=float(fetched_at),
                soft_ttl_seconds=int(soft_ttl),
                hard_ttl_seconds=int(hard_ttl),
                is_stale=is_stale,
            )

    def get_stale_fallback(self, key: str) -> CacheEntry | None:
        """Return even hard-expired cached data for graceful degradation on upstream outage."""
        if self._mem is not None:
            hit = self._mem.get_stale_fallback(key)
            if hit is None:
                return None
            return CacheEntry(key=key, source_id=hit[0], payload=hit[1], fetched_at=hit[2],
                              soft_ttl_seconds=hit[3], hard_ttl_seconds=hit[4], is_stale=True)
        with self._lock:
            row = self._conn.execute(
                """
                SELECT source_id, payload_json, fetched_at, soft_ttl_seconds, hard_ttl_seconds
                FROM cache_entries WHERE cache_key = ?
                """,
                (key,),
            ).fetchone()
            if row is None:
                return None
            source_id, payload_json, fetched_at, soft_ttl, hard_ttl = row
            self._stale_hits += 1
            return CacheEntry(
                key=key,
                source_id=str(source_id),
                payload=json.loads(str(payload_json)),
                fetched_at=float(fetched_at),
                soft_ttl_seconds=int(soft_ttl),
                hard_ttl_seconds=int(hard_ttl),
                is_stale=True,
            )

    def set(
        self,
        key: str,
        source_id: str,
        payload: Any,
        soft_ttl_seconds: int | None = None,
        hard_ttl_seconds: int | None = None,
        now: float | None = None,
    ) -> None:
        ts = time.time() if now is None else now
        soft = (
            soft_ttl_seconds
            if soft_ttl_seconds is not None
            else SOURCE_TTLS.get(source_id, TTL_24_HOURS)
        )
        hard = hard_ttl_seconds if hard_ttl_seconds is not None else soft * 4
        if self._mem is not None:
            self._mem.set(key, source_id, payload, ts, soft, hard)
            return
        with self._lock:
            self._conn.execute(
                """
                INSERT INTO cache_entries (
                    cache_key, source_id, payload_json, fetched_at,
                    soft_ttl_seconds, hard_ttl_seconds
                )
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(cache_key) DO UPDATE SET
                    source_id = excluded.source_id,
                    payload_json = excluded.payload_json,
                    fetched_at = excluded.fetched_at,
                    soft_ttl_seconds = excluded.soft_ttl_seconds,
                    hard_ttl_seconds = excluded.hard_ttl_seconds
                """,
                (key, source_id, json.dumps(payload), ts, soft, hard),
            )
            self._conn.commit()

    def get_dataset_updated_at(self, dataset_id: str) -> int | None:
        if self._mem is not None:
            return self._mem.get_dataset_updated_at(dataset_id)
        with self._lock:
            row = self._conn.execute(
                "SELECT rows_updated_at FROM dataset_meta WHERE dataset_id = ?",
                (dataset_id,),
            ).fetchone()
            return int(row[0]) if row is not None else None

    def set_dataset_updated_at(
        self, dataset_id: str, rows_updated_at: int, now: float | None = None
    ) -> None:
        ts = time.time() if now is None else now
        if self._mem is not None:
            self._mem.set_dataset_updated_at(dataset_id, rows_updated_at, ts)
            return
        with self._lock:
            self._conn.execute(
                """
                INSERT INTO dataset_meta (dataset_id, rows_updated_at, checked_at)
                VALUES (?, ?, ?)
                ON CONFLICT(dataset_id) DO UPDATE SET
                    rows_updated_at = excluded.rows_updated_at,
                    checked_at = excluded.checked_at
                """,
                (dataset_id, rows_updated_at, ts),
            )
            self._conn.commit()

    def stats(self) -> dict[str, Any]:
        """Return compact cache telemetry for /healthz and the LL35 Trust Drawer."""
        if self._mem is not None:
            return self._mem.stats()
        with self._lock:
            total_row = self._conn.execute("SELECT COUNT(*) FROM cache_entries").fetchone()
            src_rows = self._conn.execute(
                "SELECT source_id, COUNT(*) FROM cache_entries GROUP BY source_id"
            ).fetchall()
            journal_row = self._conn.execute("PRAGMA journal_mode;").fetchone()
        total_lookups = self._hits + self._misses + self._stale_hits
        hit_rate = (
            round((self._hits + self._stale_hits) / total_lookups, 4) if total_lookups else 0.0
        )
        return {
            "backend": "sqlite-wal" if not self._is_memory else "sqlite-memory",
            "journal_mode": str(journal_row[0]) if journal_row else "unknown",
            "total_entries": int(total_row[0]) if total_row else 0,
            "hits": self._hits,
            "stale_hits": self._stale_hits,
            "misses": self._misses,
            "hit_rate": hit_rate,
            "sources_cached": {str(r[0]): int(r[1]) for r in src_rows},
        }
