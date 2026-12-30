"""Deterministic policy, financial assistance, compliance, and 311 routing contracts."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, Field

from dep_contracts.common import Borough, Citation


class EligibilityOutcome(StrEnum):
    LIKELY_ELIGIBLE = "likely_eligible"
    NOT_ELIGIBLE = "not_eligible"
    NEEDS_VERIFICATION = "needs_verification"


class HWAPInput(BaseModel):
    residential_units: int = Field(..., ge=1, description="Number of dwelling units (1-4 eligible)")
    owner_occupied_or_homeowner: bool
    has_heap_benefit: bool = False
    has_sche_exemption: bool = False
    has_dhe_exemption: bool = False
    has_veterans_exemption: bool = False


class LeakForgivenessInput(BaseModel):
    sudden_unexpected_leak: bool
    leak_repaired_with_proof: bool
    bill_exceeds_normal_usage: bool


class AsbestosInput(BaseModel):
    building_built_before_1987: bool = True
    will_disturb_acm: bool
    disturbed_linear_feet: float = Field(default=0.0, ge=0.0)
    disturbed_square_feet: float = Field(default=0.0, ge=0.0)
    exempt_activity: bool = False


class USWRInput(BaseModel):
    soil_disturbance_sqft: float = Field(default=0.0, ge=0.0)
    new_impervious_sqft: float = Field(default=0.0, ge=0.0)


class Triage311Input(BaseModel):
    issue_category: str = Field(
        ...,
        description="Free-text or structured description of the environmental/water/noise issue",
    )
    borough: Borough | None = None
    is_emergency_flood_or_main_break: bool = False


class EligibilityResult(BaseModel):
    rule_id: str
    program_name: str
    outcome: EligibilityOutcome
    estimated_benefit: str | None = None
    summary: str
    next_steps: list[str] = Field(default_factory=list)
    citations: list[Citation] = Field(default_factory=list)
    deterministic: bool = True


class ComplianceDecision(BaseModel):
    rule_id: str
    regulation_name: str
    required_filing: str
    summary: str
    thresholds_applied: dict[str, str] = Field(default_factory=dict)
    next_steps: list[str] = Field(default_factory=list)
    citations: list[Citation] = Field(default_factory=list)
    deterministic: bool = True


class Triage311Result(BaseModel):
    rule_id: str
    responsible_agency: str
    dep_bureau: str | None = None
    channel_name: str
    urgency: str
    action_url: str
    summary: str
    citations: list[Citation] = Field(default_factory=list)
    deterministic: bool = True
