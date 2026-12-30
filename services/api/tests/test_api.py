"""FastAPI TestClient & MCP bridge tests covering every endpoint and zero-PII logging."""

from __future__ import annotations

import logging
from pathlib import Path

from dep_contracts import EvalCategoryScore, EvalSummary
from fastapi.testclient import TestClient

from services.geodata import GeoDataClient, SQLiteCacheStore
from services.knowledge_ai import DEPSynthesizer
from tools.dep_mcp_server import DEPMCPBridge

from .. import create_app


def _make_client(eval_summary_path: Path | None = None) -> TestClient:
    geodata = GeoDataClient(mode="fixture", cache=SQLiteCacheStore(":memory:"))
    synth = DEPSynthesizer()
    app = create_app(
        geodata_client=geodata,
        synthesizer=synth,
        eval_summary_path=eval_summary_path,
    )
    return TestClient(app)


def test_healthz_and_cors() -> None:
    client = _make_client()
    resp = client.get("/healthz", headers={"Origin": "http://localhost:3000"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["geodata_mode"] == "fixture"
    assert body["corpus_docs"] == 9
    assert resp.headers.get("access-control-allow-origin") == "http://localhost:3000"
    assert "x-request-id" in resp.headers


def test_demo_search_and_dossier_endpoints() -> None:
    client = _make_client()

    demo = client.get("/api/v1/addresses/demo")
    assert demo.status_code == 200
    dossiers = demo.json()
    assert len(dossiers) == 5

    search = client.get("/api/v1/addresses/search", params={"q": "Bronx"})
    assert search.status_code == 200
    assert search.json()[0]["borough"] == "Bronx"

    by_bbl = client.get("/api/v1/dossier", params={"bbl": "2048240001"})
    assert by_bbl.status_code == 200
    assert by_bbl.json()["address"]["borough"] == "Bronx"

    by_query = client.get("/api/v1/dossier", params={"query": "Gowanus"})
    assert by_query.status_code == 200
    assert by_query.json()["address"]["borough"] == "Brooklyn"

    bad = client.get("/api/v1/dossier")
    assert bad.status_code == 400

    missing = client.get("/api/v1/dossier", params={"bbl": "9999999999"})
    assert missing.status_code == 404


def test_all_deterministic_rules_endpoints() -> None:
    client = _make_client()

    hwap = client.post(
        "/api/v1/rules/hwap",
        json={
            "residential_units": 2,
            "owner_occupied_or_homeowner": True,
            "has_heap_benefit": True,
        },
    )
    assert hwap.status_code == 200
    assert hwap.json()["outcome"] == "likely_eligible"

    leak = client.post(
        "/api/v1/rules/leak-forgiveness",
        json={
            "sudden_unexpected_leak": True,
            "leak_repaired_with_proof": True,
            "bill_exceeds_normal_usage": True,
        },
    )
    assert leak.status_code == 200
    assert leak.json()["rule_id"] == "DEP-LEAK-2026-VERIFY"
    assert leak.json()["outcome"] == "needs_verification"

    asbestos = client.post(
        "/api/v1/rules/asbestos",
        json={
            "building_built_before_1987": True,
            "will_disturb_acm": True,
            "disturbed_linear_feet": 25.1,
            "disturbed_square_feet": 0.0,
        },
    )
    assert asbestos.status_code == 200
    assert asbestos.json()["rule_id"] == "DEP-ASBESTOS-ACP7-REQUIRED"

    uswr = client.post(
        "/api/v1/rules/uswr",
        json={"soil_disturbance_sqft": 20000, "new_impervious_sqft": 0},
    )
    assert uswr.status_code == 200
    assert uswr.json()["rule_id"] == "DEP-USWR-PERMIT-REQUIRED"

    triage = client.post(
        "/api/v1/rules/triage-311",
        json={"issue_category": "Delivery truck idling near elementary school"},
    )
    assert triage.status_code == 200
    assert triage.json()["rule_id"] == "DEP-311-CITIZENS-AIR-IDLING"


def test_ask_endpoint_grounded_refusal_and_multilingual() -> None:
    client = _make_client()

    ok = client.post(
        "/api/v1/ask",
        json={
            "question": "What is my lead service line status and free test kit info?",
            "bbl": "2048240001",
            "language": "es",
        },
    )
    assert ok.status_code == 200
    data = ok.json()
    assert data["refusal_triggered"] is False
    assert data["language"] == "es"
    assert data["verified_citations_only"] is True
    assert any(c["citation_id"] == "DATA:jqfp-uff7" for c in data["citations"])

    refusal = client.post(
        "/api/v1/ask",
        json={"question": "Can my landlord raise my rent stabilized lease?"},
    )
    assert refusal.status_code == 200
    assert refusal.json()["refusal_triggered"] is True


def test_trust_ll35_enriches_eval_summary_and_cache(tmp_path: Path) -> None:
    eval_file = tmp_path / "eval_summary.json"
    sample_eval = EvalSummary(
        run_id="eval-2026-12-30",
        evaluated_at_utc="2026-12-30T15:00:00Z",
        evaluator_model="cross-model-evaluator",
        total_cases=52,
        passed_cases=52,
        overall_pass_rate=1.0,
        categories=[EvalCategoryScore(category="anti_mycity", passed=52, total=52, pass_rate=1.0)],
    )
    eval_file.write_text(sample_eval.model_dump_json(), encoding="utf-8")

    client = _make_client(eval_summary_path=eval_file)
    resp = client.get("/api/v1/trust/ll35")
    assert resp.status_code == 200
    card = resp.json()
    assert card["pii_stored"] is False
    assert card["open_weight_compatible"] is True
    assert "ADR-002" in card["computational_architecture"]
    assert card["latest_eval_summary"]["total_cases"] == 52
    assert card["latest_eval_summary"]["overall_pass_rate"] == 1.0


def test_zero_pii_logging_never_emits_queries_or_questions() -> None:
    records: list[str] = []

    class _CaptureHandler(logging.Handler):
        def emit(self, record: logging.LogRecord) -> None:
            records.append(self.format(record))

    logger = logging.getLogger("myblock_dep.api")
    cap = _CaptureHandler()
    if logger.handlers:
        cap.setFormatter(logger.handlers[0].formatter)
    logger.addHandler(cap)
    try:
        client = _make_client()
        client.get("/api/v1/dossier", params={"query": "PRIVATE_ADDRESS_42_SECRET"})
        client.post(
            "/api/v1/ask",
            json={"question": "PRIVATE_RESIDENT_QUESTION_999 about HWAP"},
        )
    finally:
        logger.removeHandler(cap)

    joined = "\n".join(records)
    assert "PRIVATE_ADDRESS_42_SECRET" not in joined
    assert "PRIVATE_RESIDENT_QUESTION_999" not in joined
    assert "/api/v1/dossier" in joined
    assert "/api/v1/ask" in joined


def test_dep_mcp_server_bridge_tools() -> None:
    bridge = DEPMCPBridge(
        geodata=GeoDataClient(mode="fixture", cache=SQLiteCacheStore(":memory:")),
        synthesizer=DEPSynthesizer(),
    )
    init = bridge.handle_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
    assert init is not None and init["result"]["serverInfo"]["name"] == "myblock-dep-mcp"

    listed = bridge.handle_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    assert listed is not None
    names = {t["name"] for t in listed["result"]["tools"]}
    assert names == {
        "get_address_dossier",
        "check_hwap",
        "check_asbestos",
        "check_uswr",
        "triage_311",
        "ask_dep",
    }

    hwap_call = bridge.handle_request(
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "check_hwap",
                "arguments": {
                    "residential_units": 5,
                    "owner_occupied_or_homeowner": True,
                    "has_heap_benefit": True,
                },
            },
        }
    )
    assert hwap_call is not None
    assert hwap_call["result"]["isError"] is False
    assert hwap_call["result"]["structuredContent"]["outcome"] == "not_eligible"

    ask_call = bridge.handle_request(
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {
                "name": "ask_dep",
                "arguments": {"question": "Do I need ACP-7 for 30 linear feet of asbestos?"},
            },
        }
    )
    assert ask_call is not None
    assert ask_call["result"]["structuredContent"]["refusal_triggered"] is False
