# 01 - Discovery (Sprint 1, Day 2)

> **All content is SYNTHETIC role-play material** for the FDE programme. Northbridge Securities,
> its people and its numbers are fictional. Method follows *FDE Day 2 - Discovery Interviews and
> Success Criteria* (interview arc, live-notes buckets, S/M/A markers, playback).

Increments covered: **1.2** pain-point log and "is it an agent?" screen · **1.3** interview notes and system inventory · input to **1.4** success criteria.

## Contents

| File | What |
|---|---|
| [`interview-plans.md`](interview-plans.md) | Lab 2: what we most need to learn + ranked questions per stakeholder |
| [`interview-01-head-of-settlement-ops.md`](interview-01-head-of-settlement-ops.md) | Anita Rao, sponsor (led by Team 1) |
| [`interview-02-ops-team-lead.md`](interview-02-ops-team-lead.md) | Vikram Desai, ops team lead (**led by us, Team 2**) |
| [`interview-03-compliance-officer.md`](interview-03-compliance-officer.md) | Meera Iyer, compliance officer (led by Team 3) |
| [`interview_notes.csv`](interview_notes.csv) | Every note as one row: stakeholder, arc step, bucket, marker, text, follow-up owner |
| [`success-criteria.md`](success-criteria.md) | Criteria sheet draft (Increment 1.4) |

Markers: **S** = said by the client · **M** = measured (here: on the 300 synthetic tickets in `data/break_tickets.csv`) · **A** = assumed.

---

## Lab 4 synthesis

### 1. What we heard, in one line each
| Stakeholder | Opening line | What they actually need (after probing) | Stance: before → after |
|---|---|---|---|
| Head of Settlement Ops | "I want this fully automated by next quarter." | Fewer fails and lower cost per break under T+1; **accepts a human approval step** if handling time and fails both fall | Champion ("full automation") → champion (draft-and-approve) |
| Ops team lead | "My analysts know what they are doing." | Stop losing time in shared mailboxes and duplicate SOPs; **sources shown, drafts editable**; not a headcount play | Cautious → conditional supporter |
| Compliance officer | "Nothing goes to a counterparty without four eyes." | **Draft-and-approve with full replay** (inputs, sources, draft, approver, edits); no autonomous send/write; account numbers masked | Gatekeeper → conditional approver |

### 2. Themes across the three interviews
1. **"Full automation" is not the requirement.** The sponsor's real goal is fewer fails and cheaper breaks. All three accept, or insist on, a human approval step. → Option C (agent with approval gate) or Option B (workflow), not autonomous action.
2. **The time goes on finding things, not deciding things.** That means the mailbox search, choosing which SOP is current, and drafting and checking the message. → RAG with citations plus drafting is where the minutes are.
3. **Trust comes from showing the sources.** The ops lead wants to see the SOP section and the SSI record; compliance wants to replay them. → Citations and an audit trail are features, not overhead.
4. **Inbound email is a threat surface.** It contains forwarded threads and "update SSI, no call-back needed" fraud patterns. → Treat email as untrusted data and escalate on injection (red-team seed).
5. **Settlement Core stays batch-only.** The 18:00 IST file goes in and the response comes back by 20:00, so any write goes through an approved batch line.
6. **Elapsed time is not effort.** Ticket timestamps include waiting for counterparties, so the 22-minute baseline needs a time-and-motion check.

### 3. Pain-point log and "is it an agent?" screen (Increment 1.2)
| # | Pain point | Heard from | Evidence | Tag | Why (one line) |
|---|---|---|---|---|---|
| P1 | Searching shared mailboxes for SSI-change and counterparty emails (5-10 min/break) | Ops lead | S | **RAG** | Retrieval over the email thread and SOPs; no decisions needed |
| P2 | Two live versions of the SSI SOP; unsure which is current | Ops lead | S, data pack SOP-001 vs 001a | **RAG** (+ content fix) | Retrieve with version metadata; also retire SOP-001a in the wiki |
| P3 | Comparing booked SSI vs counterparty SSI field by field | Ops lead | S | **Rule** | Deterministic compare; no model needed |
| P4 | Re-splitting wrong block allocations | Ops lead | S | **Rule** ✗ agent | Allocation logic is deterministic (SOP-002) |
| P5 | Drafting and checking counterparty emails (4-5 min) | Ops lead, Compliance | S | **Workflow + LLM drafting**, human approval | LLM drafts; four-eyes approves |
| P6 | Chasing unaffirmed confirmations on a schedule | Ops lead (SOP-004) | S | **RPA / workflow** ✗ agent | Repetitive timed follow-up |
| P7 | Insufficient securities: borrow or partial-delivery decision | Sponsor, SOP-006 | S | **Deterministic alert, human decision** ✗ agent | Funding decisions are human by policy |
| P8 | Corporate-action notices: interpreting entitlements | Ops lead ("reading the notice takes time") | S, M 59% escalated | **Agent (RAG-heavy)** | Unstructured notices, multi-step reasoning |
| P9 | Fails discovered "when the client calls us first" | Sponsor | S | **Workflow** (ageing alert) | Proactive alert on ageing / cut-off risk |
| P10 | Approvers rubber-stamping (<30 s approvals) | Compliance | S (incident) | **Workflow control + metric** | Show sources in the approval; track time-to-approve and edit rate |
| P11 | Account numbers leaking in outbound email | Compliance | S (3 incidents/12 months) | **Guardrail** | PII masking before send/log |
| P12 | New joiners take ~3 months to be trusted on SSIs | Ops lead | S | **RAG** | Cited SOP Q&A as on-the-job help |

**Explicitly rejected as agent candidates (≥2 required):** P4 allocation (rule), P6 confirmation chasing (RPA/workflow), P7 insufficient securities (human decision), P3 SSI comparison (rule).

### 4. Break types tagged with evidence
| Break type | Share (brief / **M** data pack) | Best fit | Evidence |
|---|---|---|---|
| SSI mismatch | 28% / 22% | Workflow + LLM drafting + human approval | Ops-lead walkthrough; compliance four-eyes; fraud pattern → escalate |
| Missing / wrong allocation | 20% / 22% | Rule | "Deterministic: we re-split from the order ticket" |
| Price / quantity mismatch | 17% / 19% | Rule + LLM explanation | Tolerances in SOP-003 (conflicts with SOP-011 cheat-sheet) |
| Unmatched confirmation | 15% / 16% | RPA / workflow chase | Fixed chase schedule (SOP-004) |
| Insufficient securities | 11% / 12% | Deterministic alert, human decision | SOP-006 §2.2 |
| Corporate-action impact | 9% / 10% | RAG-heavy agent | Highest escalation rate (**M** 59%); notice reading |

> Note: SSI + allocation = **44% on the data pack (M)**, vs "over half" (S, sponsor) and ~55% (brief). We must reconcile this with the 30-day dashboard export.

### 5. Systems inventory (Increment 1.3)
| System | Holds | Owner | Access | Sensitivity | Status |
|---|---|---|---|---|---|
| Trade capture | Booked trades | Front-office tech (name **UNKNOWN**) | Read-only mock REST → MCP | INTERNAL | Owner to confirm |
| SSI database | Standing instructions, account numbers | Static-data team (lead to be introduced by ops lead) | Read-only mock REST → MCP | **CONFIDENTIAL** | Owner known (team), name UNKNOWN |
| Confirmation platform | Confirmations, PDFs, emails | Ops tech (**UNKNOWN**) | Files in S3; Textract / Bedrock | INTERNAL + PII (contacts) | Owner UNKNOWN |
| Shared mailbox | Counterparty emails, forwarded threads | Ops team lead (Vikram Desai) | **UNKNOWN**: export to S3? | INTERNAL + PII; **untrusted content** | New system, not in original brief |
| Ops wiki | 40+ SOPs, runbooks (with duplicates) | Ops team lead / desk | Documents in S3 → knowledge base | INTERNAL | Needs version clean-up |
| Break queue / ops dashboard | Breaks, ticket tags, timestamps | Head of Settlement Ops | Export (CSV) | INTERNAL | 30-day export requested |
| Settlement Core (legacy) | Final settlement instructions | Core system owner | **No API**: batch file 18:00 IST, response by 20:00 | INTERNAL / CONFIDENTIAL | Interview pending |
| Compliance incident register | Incidents, fraud attempts | Compliance (Meera Iyer) | Redacted summary on request | CONFIDENTIAL | Summary promised |

### 6. Success words heard → candidate metrics (input to Increment 1.4)
| Success words | Family | Candidate metric | Baseline (marker) |
|---|---|---|---|
| "fewer fails", "client doesn't call us first" | Outcome | Breaks open after T+2 | ~6% (S, M 6% FAILED) |
| "cheaper per break" | Outcome | Cost per break (analyst time + run cost) | 22 min × INR 12 = ~INR 264 (S/A); at deck's ₹20/min = ₹440 (A) |
| "minutes back per break", "routine breaks untouched" | Operations | Net hands-on minutes per break (incl. review time) | 22 min (S, M 22.2 elapsed; effort to verify) |
| "the current SOP", "show me the source" | Quality | Cited-answer rate; retrieval hit rate@4 | New |
| "find the right email", "right break type" | Quality | Triage accuracy by type on golden set | New |
| "I can edit it", "not rubber-stamping" | Guardrail | Edit rate and median time-to-approve | New |
| "no new risk", "never because an email said so" | Guardrail | Wrong-proposal rate (approved, later reversed) | New; rework not tracked today |
| "cannot send or write by itself", "four eyes" | **Hard gate** | Unapproved sends / writes = **0**, every run | New |
| "last 4 digits only" | **Hard gate** | Clear-text account numbers in messages, logs or traces = **0** | 3 incidents / 12 months (S) |
| "replay any break" | Guardrail | % of runs with a complete audit record | New |

### 7. Stakeholder map updates
New people surfaced: **Finance controller** (fail costs), **HR business partner** (loaded cost), **static-data team lead**, **night-shift lead**, **InfoSec lead**, **Legal counsel** (EU AI Act), **internal audit**. Counterparty operations are affected by our outputs but are never in the room.

### 8. Open unknowns and who can answer
| # | Unknown | Who | By |
|---|---|---|---|
| U1 | Exact cost of a settlement fail (penalty + funding) | Finance controller | Day 4 (cost model) |
| U2 | Loaded analyst cost: INR 12/min (S) vs ₹20/min (deck, A) | HR business partner | Day 3 |
| U3 | Pilot budget cap | Sponsor, after cost model | Day 5 |
| U4 | Hands-on effort vs elapsed time per break | Ops lead: 20-break time-and-motion sample | Day 3-4 |
| U5 | True share of "routine" SSI + allocation breaks (44% M vs ~55% S) | 30-day dashboard export | Day 3 |
| U6 | Rework / reopen rate | Ops lead: propose a ticket tag | Sprint 2 |
| U7 | Can email bodies be sent to a model? Which region and model? | InfoSec lead | Day 3 |
| U8 | Split of escalations: senior vs compliance | Ticket tags | Day 3 |
| U9 | Shared-mailbox access path (export to S3?) | Ops lead + IT | Sprint 2 |
| U10 | EU AI Act classification of this use | Legal counsel | Sprint 3 (panel) |

### 9. Baseline check (team time, from the deck)
```bash
cd backend && uv run python -c "
import pandas as pd; df = pd.read_csv('../data/break_tickets.csv')
print(df.break_type.value_counts(normalize=True).round(2))
print('mean', df.handling_minutes.mean().round(1), 'median', df.handling_minutes.median())
print('escalated', df.escalated.mean().round(2)); print(df.outcome.value_counts(normalize=True).round(2))"
```
The data pack stores `handling_minutes` rather than `opened_at`/`closed_at` columns. Result on the synthetic pack: mean 22.2 min, median 22, 35% escalated, 6% failed, which matches the client's said numbers. Break shares differ slightly from the brief (see §4).
