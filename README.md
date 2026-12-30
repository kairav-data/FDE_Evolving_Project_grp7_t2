# Settlement Desk Copilot (SDC) - Group 7 / Team 2

AI copilot for **Northbridge Securities**' settlement operations desk: it triages trade breaks,
grounds answers in SOPs (cited), looks up trades/SSIs via MCP tools, drafts counterparty
messages and **waits for human (four-eyes) approval** before anything is sent or written.
Brief: [`docs/Evolving_Project_Settlement_Desk_Copilot.pdf`](docs/Evolving_Project_Settlement_Desk_Copilot.pdf).

## Team and roles (rotate every sprint, nobody repeats a role)

| Member | Sprint 1 | Sprint 2 | Sprint 3 | Sprint 4 |
|---|---|---|---|---|
| Akshay Bukka | Client Lead | Trust & Eval | Platform | Builder |
| Rahul Kawadkar  | Architect | Client Lead | Trust & Eval | Platform |
| Kairav Vishwakarma | Builder | Architect | Client Lead | Trust & Eval |
| M4 | Platform | Builder | Architect | Client Lead |
| Vinod Zilpe | Trust & Eval | Platform | Builder | Architect |

## Layout

```
backend/                 Python 3.12, uv, ruff, pytest
  src/sdc/
    api/                 FastAPI app + routes (/api/breaks, /api/agent/runs, /api/sop/ask)
    agent/               LangGraph: state.py, graph.py, runner.py, tools.py, nodes/
    rag/                 ingest.py (Markdown -> cited chunks), retriever.py (BM25 local | Bedrock KB)
    mcp_servers/         trade_lookup/, ssi_lookup/  (read-only FastMCP servers)
    integrations/        settlement_batch.py (legacy Settlement Core flat file + mock core)
    guardrails/          PII masking, prompt-injection screen
    observability/       token/cost/latency logging (Langfuse in Sprint 4)
    llm/                 Bedrock Converse client + offline StubLLM, versioned prompts
    services/            triage (JSON + retry), SOP Q&A
  evals/                 golden_qa_v0.jsonl, golden_set.jsonl, run_evals.py (CI gate)
  scripts/               generate_synthetic_data.py
  tests/                 unit/ (offline) + integration/ (MCP stdio, live Bedrock)
frontend/                React 19 + Vite + TypeScript, Vitest + Testing Library, ESLint
data/                    synthetic data pack + SOPs + policies + training set (see data/README.md)
docs/                    01-discovery ... 07-runbook, role logs, handover template
infra/                   CDK/Terraform (Sprint 3-4)
.github/workflows/ci.yml lint + tests + eval gate for backend and frontend
```

## Quick start

```bash
make setup            # uv sync + npm install
make test             # backend pytest + frontend vitest (no AWS needed)
make backend          # http://localhost:8000/docs
make frontend         # http://localhost:5173  (proxies /api to :8000)
make evals            # offline eval report (GATE=1 to enforce thresholds)
```

Without `make`:
```bash
cd backend  && uv sync && uv run pytest && uv run uvicorn sdc.api.main:app --reload
cd frontend && npm install && npm test && npm run dev
```

### Using Amazon Bedrock instead of the offline stub
```bash
cp backend/.env.example backend/.env
# set SDC_LLM_PROVIDER=bedrock, SDC_BEDROCK_MODEL_ID=..., optionally SDC_BEDROCK_KB_ID / guardrail
SDC_RUN_BEDROCK=1 uv run --project backend pytest -m integration   # Increment 1.0 first Converse call
```
By default everything runs on `StubLLM` + local BM25 retrieval, so tests and the UI work offline
and CI needs no credentials.

## Where each increment lands

| Increment | Code |
|---|---|
| 2.1 Structured triage | `services/triage.py`, `llm/prompts.py` |
| 2.2 / 2.7 Tools -> MCP | `agent/tools.py`, `mcp_servers/*` |
| 2.3 / 2.4 SOP KB, RAG | `rag/*`, `services/sop_qa.py` |
| 2.5 / 4.1 / 4.2 Evals | `backend/evals/` |
| 2.6 / 2.8 Agent + approval | `agent/graph.py`, `agent/nodes/approve.py` |
| 3.4 Legacy batch | `integrations/settlement_batch.py` |
| 3.7 Guardrails | `guardrails/pii.py` + Bedrock Guardrail via `SDC_BEDROCK_GUARDRAIL_ID` |
| 4.3 Observability | `observability/tracing.py` |
| 4.6 CI/CD + eval gate | `.github/workflows/ci.yml`, `infra/` |

## Conventions
* Small PRs, one per increment, reviewed by someone in a **different role**.
* Disclose AI-assisted commits in the PR description (template provided).
* No real client data, no secrets, no account numbers in code, notebooks, logs or traces.
* PRs touching prompts or retrieval run `make evals` before merge.
