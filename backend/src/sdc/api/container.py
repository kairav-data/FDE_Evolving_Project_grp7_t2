"""Wires settings -> repo/llm/retriever/tools -> agent runner. One per process."""

from __future__ import annotations

from functools import lru_cache

from sdc.agent.deps import AgentDeps
from sdc.agent.runner import AgentRunner
from sdc.agent.tools import LocalToolClient
from sdc.config import Settings, get_settings
from sdc.domain.repository import DataRepository
from sdc.llm.client import LLMClient, build_llm
from sdc.rag.retriever import BedrockKBRetriever, LocalRetriever, Retriever


class Container:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.repo = DataRepository(settings.data_dir)
        self.llm: LLMClient = build_llm(settings)
        self.retriever: Retriever = (
            BedrockKBRetriever(settings.bedrock_kb_id, settings.aws_region)
            if settings.bedrock_kb_id
            else LocalRetriever.from_dirs(
                settings.data_dir / "sops", settings.data_dir / "policies"
            )
        )
        # TODO(2.7): switch to MCPToolClient() so the agent reaches tools via MCP
        self.deps = AgentDeps(
            settings=settings,
            repo=self.repo,
            llm=self.llm,
            retriever=self.retriever,
            tools=LocalToolClient(self.repo),
        )
        self.runner = AgentRunner(self.deps)


@lru_cache
def get_container() -> Container:
    return Container(get_settings())
