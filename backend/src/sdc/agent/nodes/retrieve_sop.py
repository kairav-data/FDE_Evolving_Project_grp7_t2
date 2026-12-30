from __future__ import annotations

from sdc.agent.deps import AgentDeps
from sdc.agent.state import AgentState


def retrieve_sop(state: AgentState, deps: AgentDeps) -> AgentState:
    bt = state.get("triage", {}).get("break_type", "")
    query = f"{bt.replace('_', ' ').lower()} {state['ticket'].get('description', '')}"
    cites = [c.model_dump() for c in deps.retriever.retrieve(query, k=3)]
    return {
        "citations": cites,
        "audit": [{"node": "retrieve_sop", "docs": [c["doc_id"] for c in cites]}],
    }
