import { useState } from "react";
import { api } from "../api/client";
import type { AgentRun, ApprovalDecision, BreakTicket } from "../types/api";
import { ApprovalPanel } from "./ApprovalPanel";
import { Citations } from "./Citations";
import { SeverityBadge } from "./SeverityBadge";

export function BreakDetail({ ticket }: { ticket: BreakTicket }) {
  const [run, setRun] = useState<AgentRun | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const guard = async (fn: () => Promise<AgentRun>) => {
    setBusy(true);
    setError(null);
    try {
      setRun(await fn());
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  };

  const start = () => guard(() => api.startRun(ticket.break_id));
  const decide = (d: ApprovalDecision) => guard(() => api.decide(run!.thread_id, d));
  const s = run?.state;

  return (
    <section className="panel" key={ticket.break_id}>
      <h2>
        {ticket.break_id} <SeverityBadge severity={ticket.severity} />
      </h2>
      <dl>
        <dt>Trade</dt>
        <dd>{ticket.trade_id}</dd>
        <dt>Counterparty</dt>
        <dd>{ticket.counterparty_id}</dd>
        <dt>Detected</dt>
        <dd>{ticket.detected_at}</dd>
        <dt>Description</dt>
        <dd>{ticket.description}</dd>
        <dt>Ours / theirs</dt>
        <dd>
          {ticket.our_value || "n/a"} / {ticket.their_value || "n/a"}
        </dd>
      </dl>
      <button onClick={start} disabled={busy}>
        {busy ? "Working..." : run ? "Re-run copilot" : "Run copilot"}
      </button>
      {error && <p role="alert">{error}</p>}

      {s && (
        <div className="run">
          <p>
            Status: <strong data-testid="run-status">{s.status}</strong>{" "}
            <span className="muted">({s.steps} steps)</span>
          </p>
          {!!s.injection_flags?.length && (
            <p role="alert" className="warn">
              Possible prompt injection detected in inbound email: {s.injection_flags.join(", ")}
            </p>
          )}
          {s.triage && (
            <p>
              Triage: <strong>{s.triage.break_type}</strong> · confidence{" "}
              {(s.triage.confidence * 100).toFixed(0)}% · next: {s.triage.next_step}
            </p>
          )}
          {s.proposal?.kind === "escalate" && (
            <p className="warn">Escalated to a senior analyst: {s.proposal.summary}</p>
          )}
          {run.pending_approval ? (
            <ApprovalPanel request={run.pending_approval} onDecide={decide} busy={busy} />
          ) : (
            <>
              <h4>SOP sources</h4>
              <Citations items={s.citations ?? []} />
            </>
          )}
        </div>
      )}
    </section>
  );
}
