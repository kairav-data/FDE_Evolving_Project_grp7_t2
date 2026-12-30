"""LangGraph agent v1 (Increment 2.6) - see docs/04-architecture for the diagram.

intake -> classify -> extract -> retrieve_sop -> lookup -> propose
   propose --(escalate)--> escalate -> log
   propose --(needs approval)--> approve --(approve/edit)--> act -> log
                                         --(reject)--------------> log
Any error / step-budget overrun short-circuits to log.
"""

from __future__ import annotations

from collections.abc import Callable
from functools import partial
from itertools import pairwise

from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph

from sdc.agent import nodes
from sdc.agent.deps import AgentDeps
from sdc.agent.state import AgentState, is_aborted

NodeFn = Callable[[AgentState, AgentDeps], AgentState]


def _budgeted(fn: NodeFn, deps: AgentDeps) -> Callable[[AgentState], AgentState]:
    def wrapper(state: AgentState) -> AgentState:
        if is_aborted(state):
            return {}
        if state.get("steps", 0) >= deps.settings.agent_step_budget:
            return {"status": "ABORTED_STEP_BUDGET", "steps": 1}
        update = fn(state, deps)
        return {**update, "steps": 1}

    wrapper.__name__ = fn.__name__
    return wrapper


def _continue_or_log(next_node: str) -> Callable[[AgentState], str]:
    def route(state: AgentState) -> str:
        return "log" if is_aborted(state) else next_node

    return route


def _after_propose(state: AgentState) -> str:
    if is_aborted(state):
        return "log"
    return "escalate" if state["proposal"]["kind"] == "escalate" else "approve"


def _after_approve(state: AgentState) -> str:
    return "log" if state.get("status") == "REJECTED" or is_aborted(state) else "act"


def build_graph(deps: AgentDeps, checkpointer: BaseCheckpointSaver | None = None):
    g = StateGraph(AgentState)
    steps: dict[str, NodeFn] = {
        "intake": nodes.intake,
        "classify": nodes.classify,
        "extract": nodes.extract,
        "retrieve_sop": nodes.retrieve_sop,
        "lookup": nodes.lookup,
        "propose": nodes.propose,
        "approve": nodes.approve,
        "act": nodes.act,
        "escalate": nodes.escalate,
    }
    for name, fn in steps.items():
        g.add_node(name, _budgeted(fn, deps))
    # log always runs, even when aborted
    g.add_node("log", partial(nodes.log_decision, deps=deps))

    g.add_edge(START, "intake")
    linear = ["intake", "classify", "extract", "retrieve_sop", "lookup", "propose"]
    for a, b in pairwise(linear):
        g.add_conditional_edges(a, _continue_or_log(b), [b, "log"])
    g.add_conditional_edges("propose", _after_propose, ["escalate", "approve", "log"])
    g.add_conditional_edges("approve", _after_approve, ["act", "log"])
    g.add_edge("act", "log")
    g.add_edge("escalate", "log")
    g.add_edge("log", END)
    return g.compile(checkpointer=checkpointer or InMemorySaver())
