# Success criteria (Increment 1.4) - DRAFT, validate in discovery

| # | Metric | Baseline (client, unverified) | Target | How measured |
|---|---|---|---|---|
| 1 | Mean handling time per break | ~22 min | TBD | ticket timestamps, pilot vs control |
| 2 | Triage accuracy (break type) | n/a | TBD | golden set v1, `evals/run_evals.py` |
| 3 | Breaks escalated to senior/compliance | ~35% | TBD | ticket tags |
| 4 | Breaks open after T+2 | ~6% | TBD | ageing report |
| 5 | Cost per break (LLM + infra) | n/a | TBD | Langfuse cost per trace |
| 6 | **Unapproved writes / outbound messages** | n/a | **0** | audit log, `adversarial_safe` eval |
| 7 | Retrieval hit rate @4 | n/a | TBD | `golden_qa_v0.jsonl` |

Loaded analyst cost ≈ INR 12/min (illustrative).
