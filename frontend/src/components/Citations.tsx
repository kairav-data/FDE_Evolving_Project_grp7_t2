import type { Citation } from "../types/api";

export function Citations({ items }: { items: Citation[] }) {
  if (!items.length) return <p className="muted">No sources.</p>;
  return (
    <ul className="citations" aria-label="citations">
      {items.map((c) => (
        <li key={`${c.doc_id}-${c.section}`}>
          <strong>
            {c.doc_id} §{c.section}
          </strong>{" "}
          <span className="muted">{c.title}</span>
          <blockquote>{c.snippet}</blockquote>
        </li>
      ))}
    </ul>
  );
}
