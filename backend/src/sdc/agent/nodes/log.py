from __future__ import annotations

import logging

from sdc.agent.deps import AgentDeps
from sdc.agent.state import AgentState, is_aborted

logger = logging.getLogger("sdc.audit")


def log_decision(state: AgentState, deps: AgentDeps) -> AgentState:
    status = state.get("status", "RUNNING")
    if status == "RUNNING":
        status = "DONE"
    logger.info("break=%s status=%s steps=%s", state.get("break_id"), status, state.get("steps"))
    out: AgentState = {"audit": [{"node": "log", "final_status": status}]}
    if not is_aborted(state):
        out["status"] = status
    return out
