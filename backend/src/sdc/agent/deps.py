"""Dependencies injected into graph nodes (keeps nodes pure and testable)."""

from __future__ import annotations

from dataclasses import dataclass, field

from sdc.agent.tools import ToolClient
from sdc.config import Settings
from sdc.domain.repository import DataRepository
from sdc.llm.client import LLMClient
from sdc.rag.retriever import Retriever


@dataclass
class AgentDeps:
    settings: Settings
    repo: DataRepository
    llm: LLMClient
    retriever: Retriever
    tools: ToolClient
    # approved outbound items (stand-in for ops console outbox / pending batch file)
    outbox: list[dict] = field(default_factory=list)
