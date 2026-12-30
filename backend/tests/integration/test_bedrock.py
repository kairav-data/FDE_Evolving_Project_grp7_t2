"""Live Bedrock smoke test (Increment 1.0). Run: uv run pytest -m integration"""

import os

import pytest

from sdc.config import Settings
from sdc.llm.client import BedrockLLM


@pytest.mark.integration
@pytest.mark.skipif(os.getenv("SDC_RUN_BEDROCK") != "1", reason="set SDC_RUN_BEDROCK=1")
def test_first_converse_call():
    resp = BedrockLLM(Settings(llm_provider="bedrock")).converse("Be brief.", "Say hello.")
    assert resp.text and resp.input_tokens > 0
