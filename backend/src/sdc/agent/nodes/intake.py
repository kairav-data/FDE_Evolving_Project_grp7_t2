from __future__ import annotations

from sdc.agent.deps import AgentDeps
from sdc.agent.state import AgentState
from sdc.guardrails.pii import detect_injection


def intake(state: AgentState, deps: AgentDeps) -> AgentState:
    ticket = deps.repo.get_break(state["break_id"])
    if ticket is None:
        return {"status": "ERROR", "error": f"break {state['break_id']} not found"}
    email = state.get("email_body")
    if email is None:
        emails = deps.repo.emails_for_break(ticket.break_id)
        email = emails[-1]["body"] if emails else None
    flags = detect_injection(email or "") + detect_injection(ticket.description)
    return {
        "ticket": ticket.model_dump(mode="json"),
        "email_body": email,
        "injection_flags": flags,
        "status": "RUNNING",
        "audit": [{"node": "intake", "injection_flags": flags}],
    }
