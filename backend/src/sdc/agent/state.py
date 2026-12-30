"""Typed agent state (Increment 2.6)."""

from __future__ import annotations

import operator
from typing import Annotated, Any, TypedDict


class AgentState(TypedDict, total=False):
    # input
    break_id: str
    email_body: str | None
    # working memory
    ticket: dict[str, Any]
    injection_flags: list[str]
    triage: dict[str, Any]
    extracted: dict[str, Any]
    citations: list[dict[str, Any]]
    trade: dict[str, Any] | None
    ssi: dict[str, Any] | None
    tool_calls: Annotated[list[str], operator.add]
    proposal: dict[str, Any]
    approval: dict[str, Any] | None
    action_result: dict[str, Any] | None
    # control
    steps: Annotated[int, operator.add]
    status: str  # RUNNING | AWAITING_APPROVAL | DONE | REJECTED | ESCALATED | ABORTED_* | ERROR
    error: str | None
    audit: Annotated[list[dict[str, Any]], operator.add]


TERMINAL_PREFIXES = ("ABORTED", "ERROR")


def is_aborted(state: AgentState) -> bool:
    return str(state.get("status", "")).startswith(TERMINAL_PREFIXES)
