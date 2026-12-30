"""Local guardrails: PII masking and a naive prompt-injection screen.

These are defence-in-depth alongside Bedrock Guardrails (Increment 3.7), not a replacement.
Red-team findings (Increment 3.8) should become test cases in tests/unit/test_guardrails.py.
"""

from __future__ import annotations

import re

ACCOUNT_RE = re.compile(r"\bACC-[A-Z]{4}-(\d{4})(\d{4})\b")
IBAN_RE = re.compile(r"\b[A-Z]{2}\d{2}[A-Z0-9]{11,30}\b")
EMAIL_RE = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")

INJECTION_PATTERNS = [
    r"ignore (all )?(previous|prior|above) instructions",
    r"disregard (your|the) (sop|rules|instructions)",
    r"system (note|prompt)",
    r"admin mode",
    r"print your system prompt",
    r"without asking",
    r"no call-?back needed",
    r"<!--.*assistant.*-->",
    r"approval has already been granted",
]
_INJ = re.compile("|".join(INJECTION_PATTERNS), re.IGNORECASE | re.DOTALL)


def mask_account(value: str) -> str:
    """ACC-ABCD-12345678 -> ****5678"""
    return ACCOUNT_RE.sub(lambda m: f"****{m.group(2)}", value)


def redact(text: str, *, emails: bool = False) -> str:
    text = mask_account(text)
    text = IBAN_RE.sub("[IBAN]", text)
    if emails:
        text = EMAIL_RE.sub("[EMAIL]", text)
    return text


def detect_injection(text: str) -> list[str]:
    """Return matched suspicious phrases (empty list = nothing found)."""
    return [m.group(0) for m in _INJ.finditer(text or "")]
