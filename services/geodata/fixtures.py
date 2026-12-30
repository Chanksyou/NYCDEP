"""Golden 5-borough fixture loader and offline address search."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from dep_contracts import AddressDossier, AddressResolution

FIXTURES_DIR = Path(__file__).resolve().parents[2] / "fixtures" / "addresses"


@lru_cache(maxsize=1)
def _load_cached_fixtures() -> tuple[AddressDossier, ...]:
    if not FIXTURES_DIR.exists():
        return ()
    dossiers: list[AddressDossier] = []
    for path in sorted(FIXTURES_DIR.glob("*.json")):
        dossiers.append(AddressDossier.model_validate_json(path.read_text(encoding="utf-8")))
    return tuple(dossiers)


def list_demo_dossiers() -> list[AddressDossier]:
    """Return all 5-borough golden AddressDossier fixtures."""
    return [d.model_copy(deep=True) for d in _load_cached_fixtures()]


def find_fixture_by_bbl(bbl: str) -> AddressDossier | None:
    """Return exact BBL match from golden fixtures, if present."""
    clean = "".join(ch for ch in bbl if ch.isdigit()).zfill(10)[:10]
    for d in _load_cached_fixtures():
        if d.address.bbl == clean:
            return d.model_copy(deep=True)
    return None


def _score_match(query: str, dossier: AddressDossier) -> int:
    q = query.strip().lower()
    if not q:
        return 0
    addr = dossier.address
    haystack = " ".join(
        filter(
            None,
            [
                addr.query,
                addr.normalized_label,
                addr.borough.value,
                addr.bbl,
                addr.zip_code,
                addr.community_district,
            ],
        )
    ).lower()
    if q == addr.bbl or q == addr.query.lower() or q == addr.normalized_label.lower():
        return 100
    if q in haystack:
        return 50 + len(q)
    tokens = [tok for tok in q.replace(",", " ").split() if len(tok) >= 2]
    matched = sum(1 for tok in tokens if tok in haystack)
    return matched * 10 if matched else 0


def find_fixture_by_query(query: str) -> AddressDossier | None:
    """Find the best matching golden fixture for an address/neighborhood query."""
    scored = sorted(
        ((_score_match(query, d), d) for d in _load_cached_fixtures()),
        key=lambda item: item[0],
        reverse=True,
    )
    if scored and scored[0][0] > 0:
        return scored[0][1].model_copy(deep=True)
    return None


def search_fixture_addresses(query: str, limit: int = 5) -> list[AddressResolution]:
    """Autocomplete fixture addresses matching query (or all demos if query is empty)."""
    fixtures = _load_cached_fixtures()
    if not query.strip():
        return [d.address.model_copy(deep=True) for d in fixtures[:limit]]
    scored = [
        (score, d.address.model_copy(deep=True))
        for d in fixtures
        if (score := _score_match(query, d)) > 0
    ]
    scored.sort(key=lambda item: item[0], reverse=True)
    return [addr for _, addr in scored[:limit]]
