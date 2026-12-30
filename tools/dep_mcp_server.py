#!/usr/bin/env python3
"""Lightweight stdio JSON-RPC 2.0 / MCP tool bridge for MyBlock DEP."""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "packages/contracts/python") not in sys.path:
    sys.path.insert(0, str(ROOT / "packages/contracts/python"))

from dep_contracts import (  # noqa: E402
    AddressDossier,
    AsbestosInput,
    AskDEPRequest,
    HWAPInput,
    LanguageCode,
    Triage311Input,
    USWRInput,
)

from services.geodata import AddressNotFoundError, GeoDataClient  # noqa: E402
from services.knowledge_ai import DEPSynthesizer  # noqa: E402
from services.rules_engine import (  # noqa: E402
    evaluate_asbestos,
    evaluate_hwap,
    evaluate_uswr,
    triage_311,
)

SERVER_INFO = {"name": "myblock-dep-mcp", "version": "0.1.0"}
PROTOCOL_VERSION = "2024-11-05"

TOOLS_SPEC: list[dict[str, Any]] = [
    {
        "name": "get_address_dossier",
        "description": "Retrieve NYC DEP address dossier (LSL, water quality, FloodNet, 311).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "NYC street address"},
                "bbl": {"type": "string", "description": "10-digit NYC BBL"},
            },
        },
    },
    {
        "name": "check_hwap",
        "description": "Deterministic NYC DEP Home Water Assistance Program (HWAP) calculator.",
        "inputSchema": HWAPInput.model_json_schema(),
    },
    {
        "name": "check_asbestos",
        "description": "Deterministic NYC DEP ACP-5 vs. ACP-7 asbestos threshold calculator.",
        "inputSchema": AsbestosInput.model_json_schema(),
    },
    {
        "name": "check_uswr",
        "description": "Deterministic NYC Unified Stormwater Rule (USWR) threshold calculator.",
        "inputSchema": USWRInput.model_json_schema(),
    },
    {
        "name": "triage_311",
        "description": "Deterministic NYC 311 / DEP vs. NYPD / Citizens Air routing calculator.",
        "inputSchema": Triage311Input.model_json_schema(),
    },
    {
        "name": "ask_dep",
        "description": "Citation-locked, rule-first NYC DEP Q&A with Anti-MyCity guardrails.",
        "inputSchema": AskDEPRequest.model_json_schema(),
    },
]


class DEPMCPBridge:
    """In-process JSON-RPC / MCP dispatcher backed by MyBlock DEP domain services."""

    def __init__(
        self,
        geodata: GeoDataClient | None = None,
        synthesizer: DEPSynthesizer | None = None,
    ) -> None:
        self.geodata = geodata if geodata is not None else GeoDataClient()
        self.synthesizer = synthesizer if synthesizer is not None else DEPSynthesizer()

    def _call_tool(self, name: str, args: dict[str, Any]) -> dict[str, Any]:
        if name == "get_address_dossier":
            dossier = asyncio.run(
                self.geodata.get_dossier(query=args.get("query"), bbl=args.get("bbl"))
            )
            return dossier.model_dump(mode="json")
        if name == "check_hwap":
            return evaluate_hwap(HWAPInput.model_validate(args)).model_dump(mode="json")
        if name == "check_asbestos":
            return evaluate_asbestos(AsbestosInput.model_validate(args)).model_dump(mode="json")
        if name == "check_uswr":
            return evaluate_uswr(USWRInput.model_validate(args)).model_dump(mode="json")
        if name == "triage_311":
            return triage_311(Triage311Input.model_validate(args)).model_dump(mode="json")
        if name == "ask_dep":
            req = AskDEPRequest(
                question=str(args["question"]),
                bbl=args.get("bbl"),
                language=LanguageCode(args.get("language", "en")),
            )
            ask_dossier: AddressDossier | None = None
            if req.bbl:
                try:
                    ask_dossier = asyncio.run(self.geodata.get_dossier(bbl=req.bbl))
                except (AddressNotFoundError, ValueError):
                    ask_dossier = None
            return self.synthesizer.answer(req, dossier=ask_dossier).model_dump(mode="json")
        raise KeyError(f"Unknown MCP tool: {name}")

    def handle_request(self, msg: dict[str, Any]) -> dict[str, Any] | None:
        req_id = msg.get("id")
        method = str(msg.get("method") or "")
        params = msg.get("params") or {}

        if method == "notifications/initialized":
            return None
        if method == "ping":
            return {"jsonrpc": "2.0", "id": req_id, "result": {}}
        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": PROTOCOL_VERSION,
                    "capabilities": {"tools": {}},
                    "serverInfo": SERVER_INFO,
                },
            }
        if method == "tools/list":
            return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS_SPEC}}
        if method == "tools/call":
            tool_name = str(params.get("name") or "")
            tool_args = params.get("arguments") or {}
            try:
                output = self._call_tool(tool_name, tool_args)
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": json.dumps(output)}],
                        "structuredContent": output,
                        "isError": False,
                    },
                }
            except Exception as exc:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": f"Error: {exc}"}],
                        "isError": True,
                    },
                }

        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32601, "message": f"Method not found: {method}"},
        }


def run_stdio_server() -> int:
    """Run line-delimited JSON-RPC 2.0 MCP server over stdin/stdout."""
    bridge = DEPMCPBridge()
    for line in sys.stdin:
        raw = line.strip()
        if not raw:
            continue
        try:
            msg = json.loads(raw)
        except json.JSONDecodeError as exc:
            resp: dict[str, Any] | None = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": f"Parse error: {exc}"},
            }
        else:
            resp = bridge.handle_request(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(run_stdio_server())
