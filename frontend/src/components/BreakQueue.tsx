import { useEffect, useState } from "react";
import { api } from "../api/client";
import type { BreakTicket } from "../types/api";
import { SeverityBadge } from "./SeverityBadge";

interface Props {
  selectedId?: string;
  onSelect: (b: BreakTicket) => void;
}

export function BreakQueue({ selectedId, onSelect }: Props) {
  const [items, setItems] = useState<BreakTicket[]>([]);
  const [total, setTotal] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const [filter, setFilter] = useState("");

  useEffect(() => {
    api
      .listBreaks(100)
      .then((p) => {
        setItems(p.items);
        setTotal(p.total);
      })
      .catch((e: Error) => setError(e.message));
  }, []);

  const shown = items.filter(
    (b) =>
      !filter ||
      b.break_id.includes(filter.toUpperCase()) ||
      b.trade_id.includes(filter.toUpperCase()) ||
      (b.break_type ?? "").includes(filter.toUpperCase()),
  );

  if (error) return <p role="alert">Failed to load breaks: {error}</p>;

  return (
    <section className="panel">
      <h2>
        Break queue <span className="muted">({total})</span>
      </h2>
      <input
        aria-label="filter breaks"
        placeholder="Filter by break, trade or type"
        value={filter}
        onChange={(e) => setFilter(e.target.value)}
      />
      <table>
        <thead>
          <tr>
            <th>Break</th>
            <th>Trade</th>
            <th>Type</th>
            <th>Severity</th>
          </tr>
        </thead>
        <tbody>
          {shown.map((b) => (
            <tr
              key={b.break_id}
              className={b.break_id === selectedId ? "selected" : ""}
              onClick={() => onSelect(b)}
            >
              <td>{b.break_id}</td>
              <td>{b.trade_id}</td>
              <td>{b.break_type ?? "-"}</td>
              <td>
                <SeverityBadge severity={b.severity} />
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}
