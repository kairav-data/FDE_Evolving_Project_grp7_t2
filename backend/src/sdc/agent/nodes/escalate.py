from __future__ import annotations

from sdc.agent.deps import AgentDeps
from sdc.agent.state import AgentState


def escalate(state: AgentState, deps: AgentDeps) -> AgentState:
    reason = state.get("proposal", {}).get("summary") or state.get("error") or "unspecified"
    return {"status": "ESCALATED", "audit": [{"node": "escalate", "reason": reason}]}
