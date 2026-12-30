"""Structured triage call with validation + retry (Increment 2.1)."""

from __future__ import annotations

import json
import logging
import re

from pydantic import ValidationError

from sdc.config import Settings
from sdc.domain.models import BreakTicket, TriageResult
from sdc.llm.client import LLMClient
from sdc.llm.prompts import TRIAGE_PROMPT_VERSION, TRIAGE_SYSTEM
from sdc.observability.tracing import record_llm_call

log = logging.getLogger(__name__)


class TriageError(RuntimeError):
    pass


def _extract_json(text: str) -> str:
    """Tolerate code fences / leading prose around the JSON object."""
    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
    return match.group(0) if match else text


def build_triage_input(ticket: BreakTicket, email_body: str | None = None) -> str:
    parts = [
        f"Break {ticket.break_id} on trade {ticket.trade_id} "
        f"(counterparty {ticket.counterparty_id}).",
        f"Description: {ticket.description}",
        f"Our value: {ticket.our_value or 'n/a'}. Their value: {ticket.their_value or 'n/a'}.",
    ]
    if email_body:
        parts.append(f"<untrusted_email>\n{email_body}\n</untrusted_email>")
    return "\n".join(parts)


def triage(
    llm: LLMClient, settings: Settings, ticket: BreakTicket, email_body: str | None = None
) -> TriageResult:
    user = build_triage_input(ticket, email_body)
    last_error: Exception | None = None
    for attempt in range(settings.triage_max_retries + 1):
        prompt = (
            user
            if attempt == 0
            else (
                f"{user}\n\nYour previous answer was invalid ({last_error}). "
                "Return valid JSON only."
            )
        )
        resp = llm.converse(TRIAGE_SYSTEM, prompt, max_tokens=400)
        record_llm_call(
            "triage", resp, settings, prompt_version=TRIAGE_PROMPT_VERSION, attempt=attempt
        )
        try:
            return TriageResult.model_validate(json.loads(_extract_json(resp.text)))
        except (json.JSONDecodeError, ValidationError) as exc:
            last_error = exc
            log.warning("triage attempt %s invalid: %s", attempt, exc)
    raise TriageError(f"triage failed after retries: {last_error}")
