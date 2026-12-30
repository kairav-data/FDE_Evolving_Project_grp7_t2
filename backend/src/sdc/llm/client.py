"""LLM client abstraction.

* ``BedrockLLM`` - Amazon Bedrock Converse API (Increment 1.0 / 2.1).
* ``StubLLM``    - deterministic, offline, keyword-based. Lets tests and the UI run with no AWS
                   access. Replace / bypass it once Bedrock is wired up; keep it for unit tests.
"""

from __future__ import annotations

import json
import logging
import re
import time
from dataclasses import dataclass, field
from typing import Protocol

from sdc.config import Settings

log = logging.getLogger(__name__)


@dataclass
class LLMResponse:
    text: str
    input_tokens: int = 0
    output_tokens: int = 0
    latency_ms: float = 0.0
    model_id: str = ""
    raw: dict = field(default_factory=dict)

    def cost_usd(self, settings: Settings) -> float:
        return (
            self.input_tokens / 1000 * settings.price_input_per_1k
            + self.output_tokens / 1000 * settings.price_output_per_1k
        )


class LLMClient(Protocol):
    def converse(self, system: str, user: str, *, max_tokens: int = 1024) -> LLMResponse: ...


class BedrockLLM:
    def __init__(self, settings: Settings) -> None:
        import boto3  # local import so tests don't need AWS

        self.settings = settings
        self._client = boto3.client("bedrock-runtime", region_name=settings.aws_region)

    def converse(self, system: str, user: str, *, max_tokens: int = 1024) -> LLMResponse:
        kwargs: dict = {
            "modelId": self.settings.bedrock_model_id,
            "system": [{"text": system}],
            "messages": [{"role": "user", "content": [{"text": user}]}],
            "inferenceConfig": {"maxTokens": max_tokens, "temperature": 0.0},
        }
        if self.settings.bedrock_guardrail_id:
            kwargs["guardrailConfig"] = {
                "guardrailIdentifier": self.settings.bedrock_guardrail_id,
                "guardrailVersion": self.settings.bedrock_guardrail_version,
            }
        start = time.perf_counter()
        resp = self._client.converse(**kwargs)
        latency = (time.perf_counter() - start) * 1000
        text = "".join(c.get("text", "") for c in resp["output"]["message"]["content"])
        usage = resp.get("usage", {})
        return LLMResponse(
            text=text,
            input_tokens=usage.get("inputTokens", 0),
            output_tokens=usage.get("outputTokens", 0),
            latency_ms=latency,
            model_id=self.settings.bedrock_model_id,
            raw=resp,
        )


_KEYWORDS: list[tuple[str, tuple[str, ...]]] = [
    ("INSUFFICIENT_SECURITIES", ("insufficient", "short of", "shortfall", "borrow")),
    ("CORPORATE_ACTION", ("dividend", "split", "merger", "rights issue", "bonus", "entitlement")),
    ("SSI_MISMATCH", ("ssi", "custodian", "settlement instruction", "account at")),
    ("ALLOCATION", ("allocation", "allocated", "block")),
    ("PRICE_QTY_MISMATCH", ("price", "quantity", "gross amount", "tolerance")),
    ("UNMATCHED_CONFIRMATION", ("affirm", "unmatched", "not found")),
]


class StubLLM:
    """Offline fake that returns plausible triage JSON or a templated draft."""

    model_id = "stub"

    def converse(self, system: str, user: str, *, max_tokens: int = 1024) -> LLMResponse:
        text_l = user.lower()
        if "return json" in system.lower() or "triage" in system.lower():
            bt, conf = "UNMATCHED_CONFIRMATION", 0.4
            for name, kws in _KEYWORDS:
                if any(k in text_l for k in kws):
                    bt, conf = name, 0.85
                    break
            severity = "HIGH" if bt == "INSUFFICIENT_SECURITIES" else "MEDIUM"
            out = json.dumps(
                {
                    "break_type": bt,
                    "severity": severity,
                    "missing_fields": [],
                    "next_step": f"Follow the SOP for {bt}.",
                    "confidence": conf,
                }
            )
        else:
            trade = re.search(r"T\d{10}", user)
            out = (
                "Dear Counterparty,\n\nWe have identified a discrepancy on trade "
                f"{trade.group(0) if trade else '<trade>'}. Please review the details below and "
                "confirm or amend at your earliest convenience.\n\nKind regards,\n"
                "Northbridge Securities Settlement Operations"
            )
        return LLMResponse(
            text=out,
            input_tokens=len(user) // 4,
            output_tokens=len(out) // 4,
            model_id=self.model_id,
        )


def build_llm(settings: Settings) -> LLMClient:
    if settings.llm_provider == "bedrock":
        return BedrockLLM(settings)
    return StubLLM()
