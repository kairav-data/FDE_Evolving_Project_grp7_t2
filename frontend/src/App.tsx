import { useState } from "react";
import { BreakDetail } from "./components/BreakDetail";
import { BreakQueue } from "./components/BreakQueue";
import { SopAssistant } from "./components/SopAssistant";
import type { BreakTicket } from "./types/api";

type Tab = "breaks" | "sop";

export default function App() {
  const [tab, setTab] = useState<Tab>("breaks");
  const [selected, setSelected] = useState<BreakTicket | null>(null);

  return (
    <div className="app">
      <header>
        <h1>Settlement Desk Copilot</h1>
        <span className="muted">Northbridge Securities · Settlement Operations</span>
        <nav>
          <button className={tab === "breaks" ? "active" : ""} onClick={() => setTab("breaks")}>
            Breaks
          </button>
          <button className={tab === "sop" ? "active" : ""} onClick={() => setTab("sop")}>
            SOP assistant
          </button>
        </nav>
      </header>
      <main>
        {tab === "breaks" ? (
          <div className="split">
            <BreakQueue selectedId={selected?.break_id} onSelect={setSelected} />
            {selected ? (
              <BreakDetail key={selected.break_id} ticket={selected} />
            ) : (
              <section className="panel muted">Select a break to start.</section>
            )}
          </div>
        ) : (
          <SopAssistant />
        )}
      </main>
    </div>
  );
}
