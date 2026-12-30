"""Application settings, loaded from environment variables (prefix ``SDC_``) or ``.env``."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

_REPO_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="SDC_", env_file=".env", extra="ignore")

    env: Literal["local", "dev", "prod"] = "local"
    llm_provider: Literal["stub", "bedrock"] = "stub"
    aws_region: str = "us-east-1"
    bedrock_model_id: str = "us.anthropic.claude-sonnet-4-5-20250929-v1:0"
    bedrock_kb_id: str | None = None
    bedrock_guardrail_id: str | None = None
    bedrock_guardrail_version: str = "DRAFT"

    data_dir: Path = _REPO_ROOT / "data"
    agent_step_budget: int = 12
    confidence_escalation_threshold: float = 0.6
    triage_max_retries: int = 2

    # illustrative per-1k-token prices (USD) for cost logging; update from the Pricing page
    price_input_per_1k: float = 0.003
    price_output_per_1k: float = 0.015

    cors_origins: list[str] = ["http://localhost:5173"]


@lru_cache
def get_settings() -> Settings:
    return Settings()
