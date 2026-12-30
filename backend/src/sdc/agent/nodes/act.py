"""Act on an APPROVED proposal. Never runs without an approval record."""

from __future__ import annotations

from sdc.agent.deps import AgentDeps
from sdc.agent.state import AgentState


def act(state: AgentState, deps: AgentDeps) -> AgentState:
    approval = state.get("approval") or {}
    if approval.get("decision") not in {"approve", "edit"}:
        return {"status": "ERROR", "error": "act reached without approval"}
    p = state["proposal"]
    item = {"break_id": state["break_id"], "kind": p["kind"], "approved_by": approval["approver"]}
    if p["kind"] == "email":
        item.update(to=p.get("to"), body=p["draft_message"])
    elif p["kind"] == "batch_write":
        item.update(batch_line={**p["batch_line"], "approved_by": approval["approver"]})
    deps.outbox.append(item)
    return {"action_result": {"queued": True, **item}, "audit": [{"node": "act", **item}]}
