.PHONY: setup data data-v2 backend frontend test lint fmt evals mcp-trade mcp-ssi

setup:            ## install backend (uv) + frontend (npm) deps
	cd backend && uv sync
	cd frontend && npm install

data:             ## regenerate the synthetic data pack (deterministic, seed 42)
	cd backend && uv run python scripts/generate_synthetic_data.py

data-v2:          ## build data/synthetic_v2: ~40k trades, ~1.2k breaks profiled from data/ (seed 2026)
	cd backend && uv run python scripts/generate_synthetic_v2.py

backend:          ## run FastAPI on :8000
	cd backend && uv run uvicorn sdc.api.main:app --reload --port 8000

frontend:         ## run Vite dev server on :5173 (proxies /api -> :8000)
	cd frontend && npm run dev

test:             ## all unit tests (no AWS needed)
	cd backend && uv run pytest -m "not integration"
	cd frontend && npm test

lint:
	cd backend && uv run ruff check . && uv run ruff format --check .
	cd frontend && npm run lint && npm run typecheck

fmt:
	cd backend && uv run ruff check --fix . && uv run ruff format .

evals:            ## offline evals; add GATE=1 to fail below thresholds
	cd backend && uv run python evals/run_evals.py $(if $(GATE),--gate,) --out evals/results/latest.json

mcp-trade:
	cd backend && uv run sdc-trade-mcp

mcp-ssi:
	cd backend && uv run sdc-ssi-mcp
