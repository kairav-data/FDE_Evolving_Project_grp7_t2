from __future__ import annotations

from sdc.agent.deps import AgentDeps
from sdc.agent.state import AgentState
from sdc.domain.models import BreakTicket
from sdc.services.triage import TriageError, triage


def classify(state: AgentState, deps: AgentDeps) -> AgentState:
    ticket = BreakTicket.model_validate(state["ticket"])
    try:
        result = triage(deps.llm, deps.settings, ticket, state.get("email_body"))
    except TriageError as exc:
        return {"status": "ERROR", "error": str(exc)}
    return {
        "triage": result.model_dump(mode="json"),
        "audit": [{"node": "classify", **result.model_dump(mode="json")}],
    }
