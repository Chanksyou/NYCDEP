"""Pure-Python thread-safe in-memory cache fallback when libsqlite3 is absent."""

from __future__ import annotations

import threading
import time
from typing import Any


class MemoryCacheBackend:
    """Drop-in fallback for SQLiteCacheStore on minimal runtimes lacking libsqlite3."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._entries: dict[str, tuple[str, Any, float, int, int]] = {}
        self._meta: dict[str, tuple[int, float]] = {}
        self._hits = 0
        self._misses = 0
        self._stale_hits = 0

    def close(self) -> None:
        return None

    def get(
        self, key: str, now: float | None = None
    ) -> tuple[str, Any, float, int, int, bool] | None:
        ts = time.time() if now is None else now
        with self._lock:
            row = self._entries.get(key)
            if row is None:
                self._misses += 1
                return None
            source_id, payload, fetched_at, soft_ttl, hard_ttl = row
            age = ts - fetched_at
            if age > float(hard_ttl):
                self._misses += 1
                return None
            is_stale = age > float(soft_ttl)
            if is_stale:
                self._stale_hits += 1
            else:
                self._hits += 1
            return (source_id, payload, fetched_at, soft_ttl, hard_ttl, is_stale)

    def get_stale_fallback(self, key: str) -> tuple[str, Any, float, int, int] | None:
        with self._lock:
            row = self._entries.get(key)
            if row is None:
                return None
            self._stale_hits += 1
            return row

    def set(
        self, key: str, source_id: str, payload: Any, ts: float, soft: int, hard: int
    ) -> None:
        with self._lock:
            self._entries[key] = (source_id, payload, ts, soft, hard)

    def get_dataset_updated_at(self, dataset_id: str) -> int | None:
        with self._lock:
            meta = self._meta.get(dataset_id)
            return meta[0] if meta is not None else None

    def set_dataset_updated_at(self, dataset_id: str, rows_updated_at: int, ts: float) -> None:
        with self._lock:
            self._meta[dataset_id] = (rows_updated_at, ts)

    def stats(self) -> dict[str, Any]:
        with self._lock:
            counts: dict[str, int] = {}
            for row in self._entries.values():
                counts[row[0]] = counts.get(row[0], 0) + 1
            total_entries = len(self._entries)
        total_lookups = self._hits + self._misses + self._stale_hits
        hit_rate = (
            round((self._hits + self._stale_hits) / total_lookups, 4) if total_lookups else 0.0
        )
        return {
            "backend": "memory-fallback",
            "journal_mode": "memory",
            "total_entries": total_entries,
            "hits": self._hits,
            "stale_hits": self._stale_hits,
            "misses": self._misses,
            "hit_rate": hit_rate,
            "sources_cached": counts,
        }
