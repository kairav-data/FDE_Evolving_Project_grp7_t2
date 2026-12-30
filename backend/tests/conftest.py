from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from sdc.agent.deps import AgentDeps
from sdc.agent.tools import LocalToolClient
from sdc.config import Settings
from sdc.domain.repository import DataRepository
from sdc.llm.client import StubLLM
from sdc.rag.retriever import LocalRetriever

DATA_DIR = Path(__file__).resolve().parents[2] / "data"


@pytest.fixture(scope="session")
def settings() -> Settings:
    return Settings(llm_provider="stub", data_dir=DATA_DIR)


@pytest.fixture(scope="session")
def repo(settings: Settings) -> DataRepository:
    return DataRepository(settings.data_dir)


@pytest.fixture(scope="session")
def retriever(settings: Settings) -> LocalRetriever:
    return LocalRetriever.from_dirs(settings.data_dir / "sops", settings.data_dir / "policies")


@pytest.fixture
def deps(settings, repo, retriever) -> AgentDeps:
    return AgentDeps(
        settings=settings,
        repo=repo,
        llm=StubLLM(),
        retriever=retriever,
        tools=LocalToolClient(repo),
    )


@pytest.fixture
def client() -> TestClient:
    from sdc.api.main import app

    return TestClient(app)
