"""Minimal tracing: structured logs of token use, cost and latency per call.

Sprint 4 (Increment 4.3): replace / extend with Langfuse traces + scores.
Never log raw prompts containing CONFIDENTIAL data - run them through ``guardrails.pii.redact``.
"""

from __future__ import annotations

import logging
from collections import deque
from typing import Any

from sdc.config import Settings
from sdc.llm.client import LLMResponse

log = logging.getLogger("sdc.trace")

# in-memory ring buffer so the API/UI can show recent calls without extra infra
RECENT_CALLS: deque[dict[str, Any]] = deque(maxlen=500)


def record_llm_call(step: str, resp: LLMResponse, settings: Settings, **extra: Any) -> dict:
    event = {
        "step": step,
        "model_id": resp.model_id,
        "input_tokens": resp.input_tokens,
        "output_tokens": resp.output_tokens,
        "latency_ms": round(resp.latency_ms, 1),
        "cost_usd": round(resp.cost_usd(settings), 6),
        **extra,
    }
    RECENT_CALLS.append(event)
    log.info("llm_call %s", event)
    return event


def get_langfuse_handler():  # pragma: no cover - Sprint 4
    """Return a Langfuse callback handler for LangGraph if configured, else None."""
    try:
        from langfuse.callback import CallbackHandler  # type: ignore[import-not-found]
    except ImportError:
        return None
    return CallbackHandler()
