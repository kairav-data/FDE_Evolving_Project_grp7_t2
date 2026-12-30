import json

import pytest

from sdc.domain.models import BreakTicket, BreakType
from sdc.llm.client import LLMResponse
from sdc.services.triage import TriageError, triage


class FlakyLLM:
    """Returns garbage first, then valid JSON - exercises the retry path."""

    def __init__(self, bad: int):
        self.bad, self.calls = bad, 0

    def converse(self, system, user, *, max_tokens=1024):
        self.calls += 1
        if self.calls <= self.bad:
            return LLMResponse(text="sorry, here you go: {not json")
        return LLMResponse(
            text="```json\n"
            + json.dumps(
                {
                    "break_type": "SSI_MISMATCH",
                    "severity": "HIGH",
                    "missing_fields": [],
                    "next_step": "check SSI",
                    "confidence": 0.9,
                }
            )
            + "\n```"
        )


TICKET = BreakTicket(
    break_id="B1",
    trade_id="T2026000001",
    counterparty_id="CP0001",
    detected_at="2026-11-02T10:00",
    description="custodian mismatch",
)


def test_retry_then_success(settings):
    llm = FlakyLLM(bad=1)
    result = triage(llm, settings, TICKET)
    assert result.break_type is BreakType.SSI_MISMATCH and llm.calls == 2


def test_gives_up_after_retries(settings):
    with pytest.raises(TriageError):
        triage(FlakyLLM(bad=99), settings, TICKET)


def test_stub_valid_on_20_sample_breaks(settings, repo):
    """Increment 2.1 acceptance: 100% valid JSON on 20 sample breaks."""
    from sdc.llm.client import StubLLM

    for t in repo.list_breaks(limit=20):
        assert triage(StubLLM(), settings, t).confidence >= 0
