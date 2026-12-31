# Synthetic data pack (Appendix B)

**All data is invented.** Regenerate deterministically: `make data` (seed 42).

| File | Rows | Notes |
|---|---|---|
| `trades.csv` | 5,000 | trade capture; T+1 settle; ~15% block trades |
| `allocations.csv` | ~2,200 | allocations for block trades |
| `confirmations.csv` | ~250 | counterparty confirmations, seeded SSI / price / qty mismatches |
| `ssi.csv` | 150 | **CONFIDENTIAL** golden-source SSIs; PII-like `ACC-XXXX-########` accounts |
| `break_tickets.csv` / `.json` | 300 | historical breaks with resolution notes + outcome (basis for golden set) |
| `counterparty_emails.jsonl` | 120 | `kind` = plain / forwarded / injection (**eval label - never send to the model**) |
| `corporate_actions.csv` | ~30 | CA notices behind CORPORATE_ACTION breaks |
| `sops/*.md` | 13 | SOP-000..011; **SOP-001a and SOP-011 deliberately contradict SOP-001 / SOP-003** |
| `policies/*.md` | 4 | settlement cycle, four-eyes, data classification, responsible AI |
| `training/triage_{train,val,test}.jsonl` | 210/45/45 | labelled triage examples in Bedrock `bedrock-conversation-2024` format (few-shot, classifier, or fine-tuning) |
| `mock_core/inbox`, `outbox` | - | mock Settlement Core drop / response folders |
| `synthetic_v2/` | ~40k trades / ~1.2k breaks | **v2 pack** profiled from this pack plus the discovery facts: SSI history, ageing, escalation routing. `make data-v2`, see [`synthetic_v2/README.md`](synthetic_v2/README.md) |
| `confirmations/` | - | TODO: confirmation PDFs for Textract/Bedrock extraction |

Break-type mix follows the brief: SSI 28%, allocation 20%, price/qty 17%, unmatched 15%, insufficient 11%, CA 9%.

Eval sets live in `backend/evals/`: `golden_qa_v0.jsonl` (20 SOP questions, Increment 2.5) and `golden_set.jsonl` (40 cases: 28 typical / 6 edge / 6 adversarial, Increment 4.1 seed).
