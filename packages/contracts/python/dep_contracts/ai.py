"""Grounded AI response, evaluation summary, and NYC Local Law 35/188 disclosure contracts."""

from __future__ import annotations

from pydantic import BaseModel, Field

from dep_contracts.common import Citation, LanguageCode
from dep_contracts.rules import ComplianceDecision, EligibilityResult, Triage311Result


class AskDEPRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=1000)
    bbl: str | None = Field(default=None, pattern=r"^\d{10}$")
    language: LanguageCode = LanguageCode.EN


class CitedAnswer(BaseModel):
    answer: str
    language: LanguageCode = LanguageCode.EN
    refusal_triggered: bool = False
    refusal_reason: str | None = None
    citations: list[Citation] = Field(default_factory=list)
    deterministic_rules_invoked: list[EligibilityResult | ComplianceDecision | Triage311Result] = (
        Field(default_factory=list)
    )
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    provider_used: str
    verified_citations_only: bool = True


class EvalCategoryScore(BaseModel):
    category: str
    passed: int = Field(..., ge=0)
    total: int = Field(..., ge=0)
    pass_rate: float = Field(..., ge=0.0, le=1.0)


class EvalSummary(BaseModel):
    run_id: str
    evaluated_at_utc: str
    evaluator_model: str
    total_cases: int = Field(..., ge=0)
    passed_cases: int = Field(..., ge=0)
    overall_pass_rate: float = Field(..., ge=0.0, le=1.0)
    categories: list[EvalCategoryScore] = Field(default_factory=list)


class LL35ModelCard(BaseModel):
    """Structured disclosure matching NYC Local Law 35 (2022) & Local Law 188/195 (2025)."""

    tool_name: str
    target_agency: str = "NYC Department of Environmental Protection (DEP)"
    material_public_impact: bool = True
    purpose: str
    computational_architecture: str
    model_provider: str
    open_weight_compatible: bool = True
    us_data_residency: bool = True
    pii_stored: bool = False
    data_sources: list[str] = Field(default_factory=list)
    corpus_last_verified: str
    human_oversight_policy: str
    known_limitations: list[str] = Field(default_factory=list)
    modification_history: list[str] = Field(default_factory=list)
    latest_eval_summary: EvalSummary | None = None
