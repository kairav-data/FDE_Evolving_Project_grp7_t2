"""Thin service around the compiled graph: start a run, read state, resume after approval."""

from __future__ import annotations

import uuid
from typing import Any

from langgraph.types import Command

from sdc.agent.deps import AgentDeps
from sdc.agent.graph import build_graph


class AgentRunner:
    def __init__(self, deps: AgentDeps) -> None:
        self.deps = deps
        self.graph = build_graph(deps)

    def _config(self, thread_id: str) -> dict:
        return {
            "configurable": {"thread_id": thread_id},
            "recursion_limit": self.deps.settings.agent_step_budget + 5,
        }

    def snapshot(self, thread_id: str) -> dict[str, Any]:
        snap = self.graph.get_state(self._config(thread_id))
        interrupts = [i.value for t in snap.tasks for i in t.interrupts]
        values = dict(snap.values)
        if interrupts:
            values["status"] = "AWAITING_APPROVAL"
        return {
            "thread_id": thread_id,
            "next": list(snap.next),
            "pending_approval": interrupts[0] if interrupts else None,
            "state": values,
        }

    def start(
        self, break_id: str, email_body: str | None = None, thread_id: str | None = None
    ) -> dict[str, Any]:
        thread_id = thread_id or f"{break_id}-{uuid.uuid4().hex[:8]}"
        inp: dict[str, Any] = {"break_id": break_id, "steps": 0, "audit": [], "tool_calls": []}
        if email_body is not None:
            inp["email_body"] = email_body
        self.graph.invoke(inp, self._config(thread_id))
        return self.snapshot(thread_id)

    def resume(self, thread_id: str, decision: dict[str, Any]) -> dict[str, Any]:
        self.graph.invoke(Command(resume=decision), self._config(thread_id))
        return self.snapshot(thread_id)
