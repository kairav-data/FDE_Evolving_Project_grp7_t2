import type { AgentRun, ApprovalRequest, BreakTicket } from "../types/api";

export const ticket: BreakTicket = {
  break_id: "BRK00001",
  trade_id: "T2026001052",
  counterparty_id: "CP0148",
  break_type: "PRICE_QTY_MISMATCH",
  severity: "LOW",
  detected_at: "2026-11-12T18:05",
  description: "Confirmation price 62.66 vs booked price 61.99.",
  our_value: "61.99",
  their_value: "62.66",
  status: "OPEN",
};

export const approvalRequest: ApprovalRequest = {
  type: "approval_request",
  break_id: "BRK00001",
  proposal: {
    kind: "email",
    summary: "Confirm booked price with counterparty",
    draft_message: "Dear Counterparty, please amend the price.",
    to: "settlements@cp.example.com",
    requires_approval: true,
  },
  citations: [
    {
      doc_id: "SOP-003",
      title: "Price or Quantity Mismatch",
      section: "3. Steps",
      source: "SOP-003-price-quantity-mismatch.md",
      snippet: "3.4 If the counterparty is wrong, draft an email...",
      score: 4.2,
    },
  ],
  triage: null,
};

export const pendingRun: AgentRun = {
  thread_id: "BRK00001-abc",
  next: ["approve"],
  pending_approval: approvalRequest,
  state: { status: "AWAITING_APPROVAL", steps: 6, citations: approvalRequest.citations },
};

export function mockFetchOnce(body: unknown, status = 200) {
  return vi.spyOn(globalThis, "fetch").mockResolvedValueOnce(
    new Response(JSON.stringify(body), {
      status,
      headers: { "Content-Type": "application/json" },
    }),
  );
}
