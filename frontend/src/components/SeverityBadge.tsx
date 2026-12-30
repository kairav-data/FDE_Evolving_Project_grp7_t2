import type { Severity } from "../types/api";

export function SeverityBadge({ severity }: { severity: Severity | null | undefined }) {
  if (!severity) return <span className="badge">-</span>;
  return <span className={`badge badge-${severity.toLowerCase()}`}>{severity}</span>;
}
