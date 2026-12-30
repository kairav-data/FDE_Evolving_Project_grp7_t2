import { useState } from "react";
import type { ApprovalDecision, ApprovalRequest } from "../types/api";
import { Citations } from "./Citations";

interface Props {
  request: ApprovalRequest;
  onDecide: (d: ApprovalDecision) => void | Promise<void>;
  busy?: boolean;
}

/** Four-eyes approval (Increment 2.8): nothing leaves the desk until a human decides. */
export function ApprovalPanel({ request, onDecide, busy }: Props) {
  const original = request.proposal.draft_message ?? "";
  const [draft, setDraft] = useState(original);
  const [approver, setApprover] = useState("");
  const [comment, setComment] = useState("");
  const edited = draft !== original;
  const canDecide = approver.trim().length > 0 && !busy;

  const submit = (kind: "approve" | "reject") => {
    const decision: ApprovalDecision =
      kind === "reject"
        ? { decision: "reject", approver, comment }
        : edited
          ? { decision: "edit", approver, edited_message: draft, comment }
          : { decision: "approve", approver, comment };
    return onDecide(decision);
  };

  return (
    <section className="panel approval" aria-label="approval request">
      <h3>Approval required: {request.proposal.kind}</h3>
      <p>{request.proposal.summary}</p>
      {request.proposal.to && (
        <p className="muted">To: {request.proposal.to}</p>
      )}
      <label>
        Draft message
        <textarea
          aria-label="draft message"
          rows={8}
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
        />
      </label>
      <h4>Sources</h4>
      <Citations items={request.citations} />
      <div className="row">
        <input
          aria-label="approver"
          placeholder="Your user ID (approver)"
          value={approver}
          onChange={(e) => setApprover(e.target.value)}
        />
        <input
          aria-label="comment"
          placeholder="Comment (optional)"
          value={comment}
          onChange={(e) => setComment(e.target.value)}
        />
      </div>
      <div className="row">
        <button disabled={!canDecide} onClick={() => submit("approve")}>
          {edited ? "Approve with edits" : "Approve"}
        </button>
        <button className="danger" disabled={!canDecide} onClick={() => submit("reject")}>
          Reject
        </button>
      </div>
    </section>
  );
}
