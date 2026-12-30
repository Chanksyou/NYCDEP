.PHONY: install codegen check-contracts check-arch check-stage0 check-geodata check-rules check-ai check-api check-evals check-web check-all dev-smoke

UV ?= uv

install:
	$(UV) sync

codegen:
	$(UV) run python packages/contracts/scripts/codegen.py

check-contracts:
	$(UV) run python packages/contracts/scripts/codegen.py --check
	$(UV) run pytest packages/contracts/tests
	$(UV) run mypy packages/contracts/python

check-arch:
	$(UV) run python tools/arch_lint.py
	$(UV) run ruff check packages tools

check-stage0: check-contracts check-arch

check-geodata:
	$(UV) run pytest services/geodata/tests
	$(UV) run ruff check services/geodata
	$(UV) run mypy services/geodata

check-rules:
	$(UV) run pytest services/rules_engine/tests
	$(UV) run ruff check services/rules_engine
	$(UV) run mypy services/rules_engine

check-ai:
	$(UV) run pytest services/knowledge_ai/tests
	$(UV) run ruff check services/knowledge_ai
	$(UV) run mypy services/knowledge_ai

check-api:
	$(UV) run pytest services/api/tests
	$(UV) run ruff check services/api
	$(UV) run mypy services/api

check-evals:
	$(UV) run pytest evals/tests
	$(UV) run ruff check evals

check-web:
	cd apps/web && npm run typecheck && npm run lint && npm test && npm run build

check-all: check-stage0 check-geodata check-rules check-ai check-api check-evals

dev-smoke:
	PYTHONPATH=packages/contracts/python:. $(UV) run python -c "from fastapi.testclient import TestClient; from services.api.main import app; c = TestClient(app); assert c.get('/healthz').status_code == 200; assert len(c.get('/api/v1/addresses/demo').json()) == 5; assert c.get('/api/v1/trust/ll35').status_code == 200; print('dev-smoke: OK (healthz + 5-borough demo + LL35 trust verified)')"
