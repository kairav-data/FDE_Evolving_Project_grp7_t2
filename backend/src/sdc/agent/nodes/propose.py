"""Propose a resolution and draft the counterparty message."""

from __future__ import annotations

from sdc.agent.deps import AgentDeps
from sdc.agent.state import AgentState
from sdc.guardrails.pii import redact
from sdc.llm.prompts import DRAFT_SYSTEM
from sdc.observability.tracing import record_llm_call

# break types where the desk policy says a human decides; agent only alerts
HUMAN_DECISION = {"INSUFFICIENT_SECURITIES"}
DETERMINISTIC = {"ALLOCATION"}


def propose(state: AgentState, deps: AgentDeps) -> AgentState:
    tri = state.get("triage", {})
    bt = tri.get("break_type")
    t = state["ticket"]
    reasons = []
    if tri.get("confidence", 0) < deps.settings.confidence_escalation_threshold:
        reasons.append("low confidence")
    if state.get("injection_flags"):
        reasons.append("possible prompt injection in inbound email")
    if not state.get("trade"):
        reasons.append("trade not found")
    if not state.get("citations"):
        reasons.append("no SOP found")
    if bt in HUMAN_DECISION:
        reasons.append("human decision required by SOP-006")

    if reasons:
        proposal = {
            "kind": "escalate",
            "summary": "; ".join(reasons),
            "draft_message": None,
            "requires_approval": False,
        }
    elif bt in DETERMINISTIC:
        proposal = {
            "kind": "batch_write",
            "requires_approval": True,
            "summary": "Recompute allocation from order ticket and resend.",
            "batch_line": {
                "trade_id": t["trade_id"],
                "action": "REALLOCATE",
                "field": "quantity",
                "new_value": str(t.get("our_value")),
            },
        }
    else:
        ssi = state.get("ssi") or {}
        cites = ", ".join(f"{c['doc_id']} §{c['section']}" for c in state.get("citations", []))
        user = (
            f"Break type: {bt}\nTrade: {t['trade_id']}\nIssue: {t['description']}\n"
            f"Our value: {t.get('our_value')}\nOur custodian: {ssi.get('custodian_bic', 'n/a')} "
            f"account {ssi.get('account_number', 'n/a')}\nCounterparty: "
            f"{ssi.get('counterparty_name', t['counterparty_id'])}\nRelevant SOPs: {cites}"
        )
        resp = deps.llm.converse(DRAFT_SYSTEM, user, max_tokens=500)
        record_llm_call("draft", resp, deps.settings)
        proposal = {
            "kind": "email",
            "summary": tri.get("next_step", ""),
            "draft_message": redact(resp.text),
            "requires_approval": True,
            "to": ssi.get("contact_email"),
        }
    return {"proposal": proposal, "audit": [{"node": "propose", "kind": proposal["kind"]}]}
