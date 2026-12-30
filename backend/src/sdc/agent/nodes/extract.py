"""Field extraction. TODO(Sprint 2): Textract / Bedrock extraction from confirmation PDFs."""

from __future__ import annotations

import re

from sdc.agent.deps import AgentDeps
from sdc.agent.state import AgentState

BIC_RE = re.compile(r"\b[A-Z]{6}[A-Z0-9]{2}(?:[A-Z0-9]{3})?\b")


def extract(state: AgentState, deps: AgentDeps) -> AgentState:
    t = state["ticket"]
    text = f"{t.get('description', '')}\n{state.get('email_body') or ''}"
    extracted = {
        "trade_id": t.get("trade_id"),
        "counterparty_id": t.get("counterparty_id"),
        "our_value": t.get("our_value"),
        "their_value": t.get("their_value"),
        "bics_mentioned": sorted(set(BIC_RE.findall(text))),
    }
    return {"extracted": extracted, "audit": [{"node": "extract"}]}
