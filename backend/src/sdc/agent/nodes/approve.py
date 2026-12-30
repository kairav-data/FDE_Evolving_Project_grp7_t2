"""Human approval gate (Increment 2.8). The graph PAUSES here via ``interrupt``.

Resume with ``Command(resume={"decision": "approve"|"edit"|"reject", "approver": "...",
"edited_message": "...", "comment": "..."})``.
"""

from __future__ import annotations

from langgraph.types import interrupt

from sdc.agent.deps import AgentDeps
from sdc.agent.state import AgentState
from sdc.domain.models import ApprovalDecision


def approve(state: AgentState, deps: AgentDeps) -> AgentState:
    raw = interrupt(
        {
            "type": "approval_request",
            "break_id": state["break_id"],
            "proposal": state["proposal"],
            "citations": state.get("citations", []),
            "triage": state.get("triage"),
        }
    )
    decision = ApprovalDecision.model_validate(raw)
    proposal = dict(state["proposal"])
    if decision.decision == "edit" and decision.edited_message:
        proposal["draft_message"] = decision.edited_message
    status = "REJECTED" if decision.decision == "reject" else "RUNNING"
    return {
        "approval": decision.model_dump(),
        "proposal": proposal,
        "status": status,
        "audit": [{"node": "approve", **decision.model_dump()}],
    }
