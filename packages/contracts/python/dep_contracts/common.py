"""Shared primitives and governance types across all MyBlock DEP lanes."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, Field


class Borough(StrEnum):
    MANHATTAN = "Manhattan"
    BRONX = "Bronx"
    BROOKLYN = "Brooklyn"
    QUEENS = "Queens"
    STATEN_ISLAND = "Staten Island"


class LanguageCode(StrEnum):
    """NYC Local Law 30 designated citywide languages plus English."""

    EN = "en"
    ES = "es"
    ZH_HANS = "zh-Hans"
    RU = "ru"
    BN = "bn"
    HT = "ht"
    KO = "ko"
    AR = "ar"
    UR = "ur"
    FR = "fr"
    PL = "pl"


class SourceStatus(StrEnum):
    LIVE = "live"
    FIXTURE = "fixture"
    DEGRADED = "degraded"
    UNAVAILABLE = "unavailable"


class CitationType(StrEnum):
    DATA = "DATA"
    RULE = "RULE"
    DOC = "DOC"


class Coordinates(BaseModel):
    lat: float = Field(..., ge=40.45, le=40.95)
    lon: float = Field(..., ge=-74.30, le=-73.65)


class SourceFreshness(BaseModel):
    source_id: str = Field(..., description="Dataset ID (e.g., jqfp-uff7) or upstream identifier")
    source_name: str
    status: SourceStatus
    fetched_at_utc: str = Field(..., description="ISO-8601 UTC timestamp")
    record_count: int = Field(default=0, ge=0)
    note: str | None = None


class Citation(BaseModel):
    citation_id: str = Field(..., description="Unique tag such as DOC:hwap-2026#eligibility")
    citation_type: CitationType
    title: str
    url: str
    section: str | None = None
    verified_date: str = Field(
        ..., description="YYYY-MM-DD date last verified against official DEP"
    )
    excerpt: str | None = None
