#!/usr/bin/env python3
"""Mechanical architectural & harness boundary linter with agent-readable remediation hints.

Enforces OpenAI/Anthropic 2026 harness principles:
1. Strict cross-lane import boundaries (AST-verified).
2. Zero LLM or network imports inside services/rules_engine.
3. Modular file-size discipline (< 320 LOC in Python source modules).
4. Cross-vendor AGENTS.md / CLAUDE.md / GEMINI.md symlink & size integrity.
5. Compact fixture discipline (no multi-MB raw dumps).
"""

from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

LLM_AND_NET_MODULES = {
    "openai",
    "anthropic",
    "google",
    "litellm",
    "langchain",
    "httpx",
    "requests",
    "aiohttp",
    "urllib",
}

FORBIDDEN_IMPORTS: dict[str, set[str]] = {
    "packages/contracts/python": {"services", "apps", "evals"},
    "services/geodata": {
        "services.rules_engine",
        "services.knowledge_ai",
        "services.api",
        "openai",
        "anthropic",
        "litellm",
    },
    "services/rules_engine": {
        "services.geodata",
        "services.knowledge_ai",
        "services.api",
        *LLM_AND_NET_MODULES,
    },
    "services/knowledge_ai": {"services.api"},
}

MAX_PYTHON_LOC = 320
MAX_ROOT_AGENTS_LINES = 100
MAX_FIXTURE_BYTES = 512_000  # 500 KB max per fixture file


@dataclass
class Violation:
    path: str
    rule: str
    message: str
    remediation: str


def extract_imports(py_file: Path) -> list[str]:
    tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
    found: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                found.append(alias.name)
        elif isinstance(node, ast.ImportFrom) and node.module:
            found.append(node.module)
    return found


def check_imports(violations: list[Violation]) -> None:
    for lane_rel, banned in FORBIDDEN_IMPORTS.items():
        lane_dir = ROOT / lane_rel
        if not lane_dir.exists():
            continue
        for py_file in sorted(lane_dir.rglob("*.py")):
            if "tests" in py_file.parts:
                continue
            rel = str(py_file.relative_to(ROOT))
            for mod in extract_imports(py_file):
                for bad in banned:
                    if mod == bad or mod.startswith(f"{bad}."):
                        violations.append(
                            Violation(
                                path=rel,
                                rule="ARCH-IMPORT-BOUNDARY",
                                message=f"Forbidden import '{mod}' inside '{lane_rel}'.",
                                remediation=(
                                    "Move shared data models into packages/contracts/python/"
                                    "dep_contracts/ and keep cross-lane wiring inside "
                                    "services/api/. Rules engine must stay 100% deterministic."
                                ),
                            )
                        )


def check_file_sizes(violations: list[Violation]) -> None:
    for base in ("packages/contracts/python", "services", "tools"):
        base_dir = ROOT / base
        if not base_dir.exists():
            continue
        for py_file in sorted(base_dir.rglob("*.py")):
            if "tests" in py_file.parts:
                continue
            line_count = len(py_file.read_text(encoding="utf-8").splitlines())
            if line_count > MAX_PYTHON_LOC:
                violations.append(
                    Violation(
                        path=str(py_file.relative_to(ROOT)),
                        rule="HARNESS-FILE-SIZE",
                        message=f"File has {line_count} LOC (limit: {MAX_PYTHON_LOC}).",
                        remediation=(
                            "Split into cohesive sub-modules < 300 LOC for token efficiency."
                        ),
                    )
                )


def check_cross_vendor_agents(violations: list[Violation]) -> None:
    agents = ROOT / "AGENTS.md"
    if not agents.exists():
        violations.append(
            Violation(
                path="AGENTS.md",
                rule="HARNESS-AGENTS-MAP",
                message="Missing canonical root AGENTS.md.",
                remediation="Create AGENTS.md (<100 lines) at repository root.",
            )
        )
        return
    lines = len(agents.read_text(encoding="utf-8").splitlines())
    if lines > MAX_ROOT_AGENTS_LINES:
        violations.append(
            Violation(
                path="AGENTS.md",
                rule="HARNESS-AGENTS-BLOAT",
                message=f"Root AGENTS.md has {lines} lines (limit: {MAX_ROOT_AGENTS_LINES}).",
                remediation=(
                    "Move detailed guidance into .agents/skills/*/SKILL.md or lane AGENTS.md."
                ),
            )
        )
    for alias in ("CLAUDE.md", "GEMINI.md"):
        p = ROOT / alias
        if not p.is_symlink() or p.resolve() != agents.resolve():
            violations.append(
                Violation(
                    path=alias,
                    rule="HARNESS-CROSS-VENDOR",
                    message=f"{alias} must symlink to AGENTS.md for cross-model truth.",
                    remediation=f"Run `ln -sf AGENTS.md {alias}` at repository root.",
                )
            )


def check_fixtures_hygiene(violations: list[Violation]) -> None:
    fixtures_dir = ROOT / "fixtures"
    if not fixtures_dir.exists():
        return
    for f in sorted(fixtures_dir.rglob("*")):
        if f.is_file() and f.stat().st_size > MAX_FIXTURE_BYTES:
            violations.append(
                Violation(
                    path=str(f.relative_to(ROOT)),
                    rule="HARNESS-FIXTURE-SIZE",
                    message=f"Fixture exceeds {MAX_FIXTURE_BYTES} bytes ({f.stat().st_size}).",
                    remediation=(
                        "Trim fixture to representative records so agents do not waste tokens."
                    ),
                )
            )


def main() -> int:
    violations: list[Violation] = []
    check_imports(violations)
    check_file_sizes(violations)
    check_cross_vendor_agents(violations)
    check_fixtures_hygiene(violations)

    if violations:
        print(f"arch_lint: FAILED ({len(violations)} violation(s))")
        for v in violations:
            print(f"  [{v.rule}] {v.path}: {v.message}")
            print(f"    REMEDIATION: {v.remediation}")
        return 1

    print("arch_lint: OK (all boundary, symlink, and token-hygiene checks passed)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
