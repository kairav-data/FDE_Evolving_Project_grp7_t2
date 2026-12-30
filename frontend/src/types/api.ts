// Mirrors backend pydantic models in backend/src/sdc/domain/models.py
export type BreakType =
  | "SSI_MISMATCH"
  | "ALLOCATION"
  | "PRICE_QTY_MISMATCH"
  | "UNMATCHED_CONFIRMATION"
  | "CORPORATE_ACTION"
  | "INSUFFICIENT_SECURITIES";

export type Severity = "LOW" | "MEDIUM" | "HIGH";

export interface BreakTicket {
  break_id: string;
  trade_id: string;
  counterparty_id: string;
  break_type: BreakType | null;
  severity: Severity | null;
  detected_at: string;
  description: string;
  our_value: string;
  their_value: string;
  status: string;
}

export interface BreakPage {
  total: number;
  items: BreakTicket[];
}

export interface TriageResult {
  break_type: BreakType;
  severity: Severity;
  missing_fields: string[];
  next_step: string;
  confidence: number;
}

export interface Citation {
  doc_id: string;
  title: string;
  section: string;
  source: string;
  snippet: string;
  score: number;
}

export interface SopAnswer {
  question: string;
  answer: string;
  citations: Citation[];
  grounded: boolean;
}

export interface Proposal {
  kind: "email" | "batch_write" | "escalate" | "none";
  summary: string;
  draft_message?: string | null;
  to?: string | null;
  requires_approval: boolean;
}

export interface ApprovalRequest {
  type: "approval_request";
  break_id: string;
  proposal: Proposal;
  citations: Citation[];
  triage: TriageResult | null;
}

export interface AgentRun {
  thread_id: string;
  next: string[];
  pending_approval: ApprovalRequest | null;
  state: {
    status?: string;
    triage?: TriageResult;
    citations?: Citation[];
    proposal?: Proposal;
    injection_flags?: string[];
    steps?: number;
    audit?: Record<string, unknown>[];
    error?: string | null;
  };
}

export type DecisionKind = "approve" | "edit" | "reject";

export interface ApprovalDecision {
  decision: DecisionKind;
  approver: string;
  edited_message?: string;
  comment?: string;
}
