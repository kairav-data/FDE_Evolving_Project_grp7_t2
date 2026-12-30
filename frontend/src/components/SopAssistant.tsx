import { useState, type FormEvent } from "react";
import { api } from "../api/client";
import type { SopAnswer } from "../types/api";
import { Citations } from "./Citations";

export function SopAssistant() {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState<SopAnswer | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const onSubmit = async (e: FormEvent) => {
    e.preventDefault();
    if (question.trim().length < 3) return;
    setLoading(true);
    setError(null);
    try {
      setAnswer(await api.askSop(question));
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="panel">
      <h2>SOP assistant</h2>
      <form onSubmit={onSubmit} className="row">
        <input
          aria-label="question"
          placeholder="e.g. What is the Settlement Core cut-off?"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
        />
        <button type="submit" disabled={loading}>
          {loading ? "Asking..." : "Ask"}
        </button>
      </form>
      {error && <p role="alert">{error}</p>}
      {answer && (
        <article>
          {!answer.grounded && <p className="warn">Not found in SOPs.</p>}
          <p data-testid="answer">{answer.answer}</p>
          <h4>Sources</h4>
          <Citations items={answer.citations} />
        </article>
      )}
    </section>
  );
}
