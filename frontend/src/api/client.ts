import type {
  AgentRun,
  ApprovalDecision,
  BreakPage,
  BreakTicket,
  SopAnswer,
  TriageResult,
} from "../types/api";

const BASE = import.meta.env.VITE_API_BASE ?? "/api";

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!res.ok) {
    let detail = res.statusText;
    try {
      detail = (await res.json()).detail ?? detail;
    } catch {
      /* non-JSON error body */
    }
    throw new ApiError(res.status, detail);
  }
  return res.json() as Promise<T>;
}

export const api = {
  health: () => request<{ status: string; llm_provider: string }>("/health"),
  listBreaks: (limit = 50, offset = 0) =>
    request<BreakPage>(`/breaks?limit=${limit}&offset=${offset}`),
  getBreak: (id: string) => request<BreakTicket>(`/breaks/${encodeURIComponent(id)}`),
  triage: (id: string) =>
    request<TriageResult>(`/breaks/${encodeURIComponent(id)}/triage`, { method: "POST" }),
  startRun: (breakId: string) =>
    request<AgentRun>("/agent/runs", { method: "POST", body: JSON.stringify({ break_id: breakId }) }),
  getRun: (threadId: string) => request<AgentRun>(`/agent/runs/${encodeURIComponent(threadId)}`),
  decide: (threadId: string, decision: ApprovalDecision) =>
    request<AgentRun>(`/agent/runs/${encodeURIComponent(threadId)}/decision`, {
      method: "POST",
      body: JSON.stringify(decision),
    }),
  askSop: (question: string) =>
    request<SopAnswer>("/sop/ask", { method: "POST", body: JSON.stringify({ question }) }),
};
