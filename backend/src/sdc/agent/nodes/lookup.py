from __future__ import annotations

from sdc.agent.deps import AgentDeps
from sdc.agent.state import AgentState


def lookup(state: AgentState, deps: AgentDeps) -> AgentState:
    ex = state["extracted"]
    try:
        trade = deps.tools.call("get_trade", {"trade_id": ex["trade_id"]})
        ssi = deps.tools.call("get_ssi", {"counterparty_id": ex["counterparty_id"]})
    except Exception as exc:  # tool error -> escalate rather than guess (Increment 2.9)
        return {
            "trade": None,
            "ssi": None,
            "tool_calls": ["get_trade", "get_ssi"],
            "audit": [{"node": "lookup", "error": str(exc)}],
        }
    return {
        "trade": None if "error" in trade else trade,
        "ssi": None if "error" in ssi else ssi,
        "tool_calls": ["get_trade", "get_ssi"],
        "audit": [
            {"node": "lookup", "trade_found": "error" not in trade, "ssi_found": "error" not in ssi}
        ],
    }
