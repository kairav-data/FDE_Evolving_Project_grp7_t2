# SDC backend

```bash
uv sync                                  # create .venv and install (incl. dev group)
uv run pytest                            # all tests (integration MCP test spawns stdio servers)
uv run pytest -m "not integration"       # offline unit tests only
uv run ruff check . && uv run ruff format .
uv run uvicorn sdc.api.main:app --reload # API docs at http://localhost:8000/docs
uv run python evals/run_evals.py         # offline evals
uv run sdc-trade-mcp | sdc-ssi-mcp       # run an MCP server over stdio
uv add <pkg>  /  uv add --dev <pkg>      # manage dependencies
```

Config via env vars prefixed `SDC_` (see `.env.example`). `SDC_LLM_PROVIDER=stub` (default)
needs no AWS; `bedrock` uses the Converse API.

## API
| Method | Path | Purpose |
|---|---|---|
| GET | `/api/health` | liveness |
| GET | `/api/breaks?limit&offset` | break queue |
| GET | `/api/breaks/{id}` | one break |
| POST | `/api/breaks/{id}/triage` | structured triage JSON |
| POST | `/api/agent/runs` `{break_id, email_body?}` | start agent; pauses at approval |
| GET | `/api/agent/runs/{thread_id}` | run state |
| POST | `/api/agent/runs/{thread_id}/decision` `{decision, approver, edited_message?, comment?}` | resume |
| GET | `/api/agent/runs/-/outbox` | approved items awaiting send / EOD batch |
| POST | `/api/sop/ask` `{question}` | cited SOP answer |
