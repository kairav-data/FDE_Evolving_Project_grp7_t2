"""Core domain types shared by the API, agent and tools."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, Field


class BreakType(StrEnum):
    SSI_MISMATCH = "SSI_MISMATCH"
    ALLOCATION = "ALLOCATION"
    PRICE_QTY_MISMATCH = "PRICE_QTY_MISMATCH"
    UNMATCHED_CONFIRMATION = "UNMATCHED_CONFIRMATION"
    CORPORATE_ACTION = "CORPORATE_ACTION"
    INSUFFICIENT_SECURITIES = "INSUFFICIENT_SECURITIES"


class Severity(StrEnum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class Trade(BaseModel):
    trade_id: str
    trade_date: str
    settle_date: str
    isin: str
    security_name: str
    instrument_type: str
    side: str
    quantity: int
    price: float
    currency: str
    gross_amount: float
    counterparty_id: str
    block_id: str = ""
    status: str = "PENDING"


class SSI(BaseModel):
    counterparty_id: str
    counterparty_name: str
    currency: str
    custodian_bic: str
    custodian_name: str
    place_of_settlement: str
    account_number: str  # CONFIDENTIAL - mask before it leaves the tool boundary
    effective_from: str
    contact_email: str
    classification: str = "CONFIDENTIAL"


class BreakTicket(BaseModel):
    break_id: str
    trade_id: str
    counterparty_id: str
    break_type: BreakType | None = None
    severity: Severity | None = None
    detected_at: str
    description: str
    our_value: str = ""
    their_value: str = ""
    status: str = "OPEN"
    resolution_notes: str = ""
    outcome: str = ""


class TriageResult(BaseModel):
    """Structured output of the triage call (Increment 2.1)."""

    break_type: BreakType
    severity: Severity
    missing_fields: list[str] = Field(default_factory=list)
    next_step: str
    confidence: float = Field(ge=0.0, le=1.0)


class Citation(BaseModel):
    doc_id: str
    title: str
    section: str
    source: str
    snippet: str
    score: float = 0.0


class ProposedAction(BaseModel):
    kind: str  # "email" | "batch_write" | "escalate" | "none"
    summary: str
    draft_message: str | None = None
    batch_line: dict | None = None
    requires_approval: bool = True


class ApprovalDecision(BaseModel):
    decision: str  # "approve" | "edit" | "reject"
    approver: str
    edited_message: str | None = None
    comment: str | None = None
