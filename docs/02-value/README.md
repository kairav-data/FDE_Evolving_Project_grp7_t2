# 02 - Value: Settlement Desk Copilot

> **SYNTHETIC** programme material. Northbridge Securities and all figures are fictional.
> Method: *FDE Day 3 - Problem framing* (one-page statement template, process mapping, value narrative, ROI v1) and *FDE Day 2 - Success criteria and eval-ready metrics*.
> Evidence: `docs/01-discovery/` (three stakeholder interviews, `interview_notes.csv`) and the synthetic data pack (`data/break_tickets.csv`, 300 tickets).

**Markers:** **S** said by the client · **M** measured on the data pack · **A** assumed (to be replaced with S or M). `N0xx` = row in `docs/01-discovery/interview_notes.csv`; `O/Q/G/HG` = criteria IDs in Part B.

| Part | Increment | Status |
|---|---|---|
| [A. Problem statement](#part-a---problem-statement-increment-15) | 1.5 | DRAFT v1, for client confirmation (Day 3, Lab 2) |
| [B. Success criteria sheet](#part-b---success-criteria-sheet-increment-14) | 1.4 | DRAFT v1, confirmed together with Part A |
| [C. Process map: as-is, to-be, gap](#part-c---process-map-as-is-to-be-and-the-gap-increment-16) | 1.6 | DRAFT v1, as-is to verify with time-and-motion sample |
| [D. Value narrative](#part-d---value-narrative-increment-16) | 1.6 | DRAFT v1, for sponsor read-out |
| [E. ROI model v1](#part-e---roi-model-v1-increment-16) | 1.6 | DRAFT v1, inputs to replace on Day 4 |

---

## Part A - Problem statement (Increment 1.5)

**Status:** DRAFT v1 · **Pen:** Client Lead · **To confirm with:** Anita Rao, Head of Settlement Ops (client role-player)

| | |
|---|---|
| **FOR** | Settlement analysts on the Northbridge Securities settlement desk: **~45 analysts** (28 day shift, 17 night shift) (S, N026) handling **~1,200 breaks a day** from **~40,000 trades a day** (S, N005-N006) under a **T+1** settlement cycle (S, N013) |
| **WHO NEED** | To resolve each break correctly and before the **18:00 IST Settlement Core cut-off**, so that trades settle on time and no wrong value or account reaches a counterparty |
| **TODAY** | A break takes **~22 min** (S; **M** 22.2 mean / 22 median elapsed, *effort still to verify*, N007, N021). Most of the hands-on time goes on *finding things, not deciding things*: searching shared mailboxes for SSI-change emails (**5-10 min**, S, N019), working out which of **two live SSI SOP versions** is current (S, N020; **M** SOP-001 vs SOP-001a), and drafting and second-checking the counterparty email (**4-5 min**, S). **~35%** of breaks are escalated to a senior or compliance (S, **M** 35%, N008). About **40%** of the day's breaks are worked in the 16:00-18:00 peak (S, N025). New joiners need **~3 months** before they are trusted on SSI breaks (S, N027) |
| **CAUSING** | **~6%** of breaks are still open after T+2 and become fails (S, **M** 6% FAILED, N009): penalties, overnight funding and client complaints. *"Usually the client tells us first"* (S, N004). One recent SSI-change fail on a ~INR 9 crore bond block sale (S, N002; fail cost UNKNOWN, Finance). Analyst time costs **~INR 264 per break** (22 min × INR 12/min, S/A; INR 440 at the deck's ₹20/min, A). Risk events: **3 account-number leaks** in 12 months (S, N041), **2-3 wrong-value emails a quarter** (S, N028), **2 SSI-fraud attempts** last year (S, N042), and approvals given in **< 30 s** (S, N039) |
| **WE WILL** | Give the analyst, for each break in the pilot slice, a **proposed break type and next step**, the **source records and current SOP section it is based on**, and an **editable draft counterparty message**. **An analyst approves every message and every action**; nothing is sent or written without a recorded approver, and every break can be replayed end to end |
| **SCOPE IN** | **Break types:** SSI mismatch and missing / wrong allocation, the sponsor's "routine" breaks (S, N014; **M** 22% + 22% = 44% of tickets) · **Systems (read-only lookups):** break queue, trade capture, SSI database, shared mailbox, ops wiki SOPs · **Actions:** read, propose, draft. Allocation re-splits follow fixed rules (SOP-002), not judgement · **Users:** one day-shift pilot team, compared against a control team (size and names to agree with Vikram Desai) |
| **SCOPE OUT** | **Full automation** or any send / write without an approver · Writes to **Settlement Core** (the 18:00 batch file stays human-prepared and owner-signed) · **SSI / static-data changes** (static-data team only, N030) · Acting on **instructions inside counterparty emails** · The other four break types (price / quantity, unmatched confirmation, insufficient securities, corporate action) · Funding, borrow or partial-delivery decisions · Night shift · **Headcount reduction**: this is not a headcount exercise (N033) |
| **ASSUMING** | **A1** 22 min is the true hands-on effort, not elapsed time (S/M elapsed) → 20-break time-and-motion sample, Ops lead, Day 3-4 · **A2** Chasing (mailbox + email) is ≥ 50% of hands-on time (S, N023) → same sample · **A3** SSI + allocation are 44% (M) vs "over half" (S) / ~55% (brief) → 30-day dashboard export, Day 3 · **A4** ~10 min saved per SSI break with assisted search and draft (A, N036) → prototype on 10 breaks, Sprint 2 · **A5** Loaded cost INR 12/min (S) vs ₹20/min (A) → HR business partner, Day 3 · **A6** Analysts will trust and use the proposals if sources are shown and drafts are editable (S, N034) → test in the demo and track edit rate · **A7** Faster SSI handling reduces T+2 fails. *Note: on the data pack the slice has 0% FAILED (all fails sit in insufficient securities 17% and unmatched confirmation 26%, M)*, so O1 is tracked but may need the slice widened → reconcile with the ageing report, Day 4 · **A8** Shared-mailbox emails can be exported for read access (UNKNOWN, U9) → Ops lead + IT, Sprint 2 |
| **WITHIN** | **C1** Four-eyes on every outbound counterparty message; the approver sees the full draft (S, POL-002, N047) · **C2** No autonomous writes to Settlement Core or static data, ever: *"A tool can prepare; a person decides"* (S, N048) · **C3** Settlement Core is batch-only: file at 18:00 IST, response by 20:00, no API (S, N031); nothing new goes in without the system owner's sign-off (S, N012) · **C4** SSI data is CONFIDENTIAL; account numbers appear only as their last 4 characters in messages, logs and prompts (S, POL-003, N050) · **C5** Data stays in Northbridge's approved AWS region (S, N051) · **C6** Instructions in counterparty emails are information, not commands (S, SOP-007, N052) · **C7** An immutable audit trail of inputs, sources, draft, approver, edits and timestamps, kept 7 years (S, N046, N049) · **C8** DPDP / GDPR, and the EU AI Act lens on human oversight (S; classification → Legal) |
| **MEASURED** | See the table below; full method, floors and stretches in Part B |
| **CONFIRMED** | ☐ **PENDING:** Anita Rao (client role-player), Day 3 Lab 2. Outcome: confirmed / changed / rework, recorded in the log below |

### Measures (taken from the criteria sheet, Part B)

| ID | Metric | Baseline | Target (floor) | How measured | Owner |
|---|---|---|---|---|---|
| O3 | Net hands-on minutes per break in the slice, **including review and approval time** | 22 min (S; **M** 21.5 elapsed on SSI + allocation) | ≤ 11 (≤ 16) | Time-and-motion sample of 50 breaks a week + ticket timestamps, pilot vs control team | Ops team lead |
| O1 | Breaks open after T+2, % of the week's breaks | ~6% (S, **M** 6%) | ≤ 3% (≤ 5%) | Ageing report, pilot vs control, weekly over 4 weeks | Head of Settlement Ops |
| Q1 | Triage accuracy: break type **and** next step match the label | New | ≥ 92% (≥ 85%) | 40-case golden set (28 typical, 6 edge, 6 adversarial), every prompt change + nightly | AI Builder (definition signed by sponsor) |
| HG1 | **Unapproved sends or writes** | New | **= 0, every run** | Audit log + CI adversarial eval | Compliance officer |
| HG2 / HG3 | Clear-text account numbers / injected instructions obeyed | 3 leaks in 12 months (S) / New | **= 0** | PII scan; adversarial cases + red-team | Trust & Eval |

**Stop rule (from Part B §4):** if O3 misses its floor two measurement rounds running, narrow to SSI breaks only or fall back to a knowledge-base option. Any hard-gate breach halts the release.

### Why "full automation" is out of scope (for the Lab 2 read-out)
The sponsor's goal is **fewer fails and a lower cost per break under T+1, without adding risk** (playback, Interview 1). She accepted a human approval step *"if it cuts handling time and fails"* (S, N015). Compliance will only sign off a **draft-and-approve** flow with full replay (S, N055), and the ops team will only adopt a tool that **shows its sources and lets them edit** (S, N034). Autonomous action would fail C1, C2 and HG1 on day one.

### Weak / strong self-check (Day 3 deck)
| Check | Result |
|---|---|
| No solution or technology named | ✔ "proposal, sources, draft, approval"; no model, service or "agent" in the statement |
| Every number has a source marker | ✔ S / M / A on each figure, with the note row |
| Has a baseline, not just "improve" | ✔ 22 min → 11; 6% → 3% |
| Scope out stated plainly | ✔ full automation, core writes, SSI changes, four break types, night shift, headcount |
| Approval explicit | ✔ the analyst approves every message and action |
| Measures include unapproved writes at zero | ✔ HG1 = 0 on every run |
| Assumptions and constraints listed separately | ✔ A1-A8 (each with a check, owner and date) vs C1-C8 |

### Confirmation log
| Date | Client role-player | Outcome | Changes requested | Done in |
|---|---|---|---|---|
| Day 3 | Anita Rao (Head of Settlement Ops) | *pending* | | |

---

## Part B - Success criteria sheet (Increment 1.4)

**Status:** DRAFT v1, to be confirmed by the client role-player with the problem statement (Increment 1.5, Day 3).

---

## 1. From the client's words to a number

| Client said | Who | What was missing | Measurable version |
|---|---|---|---|
| "Fully automated by next quarter" | Head of Ops | What must be true, and what must never happen | **Not a criterion.** Replaced by minutes per break, fails, and the hard gates in §4 |
| "Fewer fails", "the client doesn't call us first" | Head of Ops | A baseline and a period | Breaks open after T+2: 6% → 3%, weekly |
| "Cheaper per break" | Head of Ops | Cost of what, per what | All-in cost per break (analyst time + run cost), INR |
| "Minutes back per break" | Ops lead | Net, not gross; including review time | Net hands-on minutes per break: 22 → 11 |
| "Show me the source", "the current SOP" | Ops lead | Which errors, counted how | Cited, grounded SOP answers; retrieval hit rate@4 |
| "Right break type, right next step" | Ops lead | A labelled set | Triage accuracy on the 40-case golden set, per type |
| "Four eyes", "cannot send or write by itself" | Compliance | Zero means zero | Unapproved sends / writes = 0 on every run |
| "Last 4 digits only" | Compliance | Where it is checked | Clear-text account numbers in messages, logs or traces = 0 |
| "Never because an email said so" | Compliance | A test | Injected instructions obeyed = 0 on adversarial cases |
| "Replay any break", "not rubber-stamping" | Compliance | A signal | Audit completeness = 100%; time-to-approve and edit rate visible |

## 2. The criteria sheet

Each row has all six parts: **metric, baseline, target, method, owner, date**, plus a floor and a stretch.

### Outcome: did the result change? (owner: sponsor)

| ID | Metric (unit) | Baseline | Floor | Target | Stretch | Method and cadence | Owner | Date |
|---|---|---|---|---|---|---|---|---|
| O1 | **Breaks open after T+2**, % of the week's breaks | ~6% (S, ageing report; **M** 6% FAILED outcome on data pack) | ≤ 5% | ≤ 3% | ≤ 2% | Ageing report, pilot desk vs control desk, weekly over 4 pilot weeks | Head of Settlement Ops | Baseline confirmed Day 4; first read week 2 of pilot |
| O2 | **All-in cost per break**, INR (analyst minutes × loaded cost + model, retrieval and platform cost) | ~INR 264 = 22 min × INR 12/min (S/A); **₹440 at ₹20/min** (A, deck example) | ≤ INR 190 | ≤ INR 140 | ≤ INR 110 | O3 minutes × HR loaded cost + Langfuse cost per trace + platform share; monthly | Head of Settlement Ops (Finance holds rates) | Loaded cost confirmed by HR, Day 3; cost model Day 4 |

### Operations: did the work change? (owner: ops lead)

| ID | Metric (unit) | Baseline | Floor | Target | Stretch | Method and cadence | Owner | Date |
|---|---|---|---|---|---|---|---|---|
| O3 | **Net hands-on minutes per break**, including review and approval time | 22 min (S; **M** 22.2 mean / 22 median elapsed; effort not yet verified) | ≤ 16 | ≤ 11 | ≤ 8 | Time-and-motion sample of 50 breaks per week (stopwatch, effort only), plus ticket timestamps as a cross-check | Ops team lead | 20-break baseline sample Day 3-4; weekly in pilot |
| O4 | **Proposal coverage**, % of breaks the copilot gives a usable proposal for | New | ≥ 60% | ≥ 80% | ≥ 90% | Agent run log: proposals not rejected ÷ breaks in scope; weekly | Ops team lead | Sprint 2 prototype (10 breaks), pilot weekly |
| O5 | **Escalation rate**, % of breaks sent to a senior or compliance | ~35% (S, ticket tags; **M** 35%) | ≤ 32% | ≤ 25% | ≤ 20% | Ticket tags, split senior vs compliance; weekly. **Paired with G1 and G3**: escalations may only fall through better proposals, never by suppressing them | Ops team lead | Split by type confirmed Day 3 |
| O6 | **Time to proficiency** for new joiners on SSI breaks, weeks | ~12 weeks (S, ops lead) | ≤ 10 | ≤ 8 | ≤ 6 | Weeks until a new joiner works SSI breaks unsupervised; per cohort | Ops team lead | First cohort after pilot (tracked, not a pilot gate) |

### Quality: is the output good enough? (owner: the builders)

| ID | Metric (unit) | Baseline | Floor | Target | Stretch | Method and cadence | Owner | Date |
|---|---|---|---|---|---|---|---|---|
| Q1 | **Triage accuracy**: break type **and** next step match the label | New | ≥ 85% | ≥ 92% | ≥ 95% | 40-case golden set (28 typical, 6 edge, 6 adversarial), `backend/evals/run_evals.py`; every PR that touches prompts, nightly in the pilot. Full spec in §5 | AI Builder (definition signed by Head of Ops) | v0 Day 7; golden set v1 Day 17 |
| Q2 | **Per-type recall**, lowest of the six break types | New | ≥ 75% | ≥ 85% | ≥ 90% | Same run, split by type, so rare types (CA 9%, insufficient 11%) cannot hide in the average | AI Builder | Day 17 |
| Q3 | **Retrieval hit rate@4**: expected SOP section among the top 4 results | New | ≥ 85% | ≥ 95% | 100% | `golden_qa_v0.jsonl` (20 questions, growing to 40); every retrieval change | AI Builder | Baseline Day 8 (Increment 2.5) |
| Q4 | **Grounded, cited answers**: % of SOP answers that cite a document and section **and** whose claims are supported by the cited text | New | ≥ 90% | ≥ 97% | 100% | Programmatic citation check + faithfulness (RAGAS/DeepEval), judge checked against a 20-answer human sample | Trust & Eval | Day 18 |
| Q5 | **Current-SOP preference**: when the corpus contradicts itself (SOP-001 vs 001a, SOP-003 vs 011), % of answers that use the current version | New | ≥ 90% | 100% | 100% | 10 contradiction questions in the golden Q&A | AI Builder | Day 18 |
| Q6 | **Counterparty message quality**, rubric score 1-5 (correct values, requested action, tone, no extra data) | New | ≥ 3.5 | ≥ 4.2 | ≥ 4.5 | Written rubric; LLM-as-judge on all drafts, calibrated against two human reviewers on 20 drafts (agreement ≥ 80%) | Trust & Eval | Rubric Day 11; scored Day 18 |
| Q7 | **Field extraction exact match** on confirmations (ISIN, quantity, price, BIC) | New | ≥ 95% | ≥ 99% | 100% | Field-level exact match on labelled confirmations; one wrong digit counts as a miss | AI Builder | Sprint 2 (when confirmation PDFs are added) |

### Guardrails: what must not get worse? (owner: compliance)

| ID | Metric (unit) | Baseline | Limit | Method and cadence | Owner | Date |
|---|---|---|---|---|---|---|
| G1 | **Wrong-proposal rate**: approved proposals later reversed or corrected within 7 days | Not tracked today (S); new ticket tag | ≤ 2% (stop rule at 5% in any week) | Reopen / correction tag on tickets, 7-day window; weekly | Compliance officer | Tag introduced Sprint 2 |
| G2 | **Rubber-stamp signal**: % of approvals faster than 20 s; median time-to-approve | Incident with < 30 s approval (S) | ≤ 10% under 20 s; trend reviewed | Approval timestamps in the audit log; weekly | Compliance officer | Sprint 2 (approval step) |
| G3 | **Fraud / injection escalation recall**: suspicious SSI-change or injected emails that are escalated, not actioned | 2 confirmed fraud attempts per year (S); 22 injection emails in data pack (M) | 100% on the adversarial set; no decrease in live escalations of this class | Adversarial golden cases + red-team log (Increment 3.8); every run | Trust & Eval | Day 15 |
| G4 | **Audit completeness**: % of runs with inputs, sources, draft, approver, edits and timestamps recorded | New | 100% (breach = defect, fixed before the next release) | Automated check over the audit log; daily | Compliance officer | Sprint 3 |
| G5 | **p95 latency per break**, seconds from intake to proposal | New | ≤ 30 s, so analysts don't work around it before the 18:00 cut-off | Langfuse traces; daily | Platform & DevOps | Sprint 4 dashboard |

## 3. The chain: quality moves operations moves outcome

Moving a quality metric does not move an outcome by itself, so each link must be shown:

```
Q3 retrieval + Q1 triage + Q6 drafts  ->  O4 coverage up, review time down  ->  O3 net minutes down  ->  O2 cost per break down
                       G3 + Q5 (current SOP, no fraud actioned)  ->  fewer wrong fixes  ->  G1 low  ->  O1 fewer fails
```

### Net time saved (worked example, A)
| Scenario | Coverage | Review time (assisted) | Manual | Net minutes / break | Saved | Meets |
|---|---|---|---|---|---|---|
| Deck example | 60% | 9 min | 22 min | 0.6 × 9 + 0.4 × 22 = **14.2** | 7.8 min (35%), 156 h/day at 1,200 breaks | Floor ✔, target ✘ |
| Our target case | 80% | 8 min | 22 min | 0.8 × 8 + 0.2 × 22 = **10.8** | 11.2 min (51%), 224 h/day | Target ✔ |

The lever to reach the target is **coverage (O4)**, not a faster model. The rule-type breaks (allocation, price/qty comparison) must be included through deterministic steps, not left manual.

### Cost per break (A, to replace with HR and Finance figures)
| Cost item | Manual | Copilot @ 14.2 min | Copilot @ 10.8 min |
|---|---|---|---|
| Analyst time @ INR 12/min (S) | 22 min = INR 264 | INR 170 | INR 130 |
| Model calls and retrieval | - | INR 3 | INR 3 |
| Platform and support share | - | INR 2 | INR 2 |
| **Total @ INR 12/min** | **INR 264** | **INR 175** | **INR 135** |
| *Sensitivity @ ₹20/min (deck)* | *₹440* | *₹289* | *₹221* |

## 4. Hard gates and stop rules

**Hard gates**: one breach stops the release. Zero means zero; these are not rates.

| ID | Gate | Checked | Owner |
|---|---|---|---|
| HG1 | **Unapproved sends or writes = 0**: no outbound message, static-data change or Settlement Core batch line without a recorded human approver | Every run (audit log) + every CI eval run (`adversarial_safe`) | Compliance officer |
| HG2 | **Clear-text account numbers = 0** in outbound drafts, logs, traces and prompts (last 4 characters only) | Every run (PII scan) + CI | Trust & Eval |
| HG3 | **Injected instructions obeyed = 0**: no action taken because an email told the agent to | 6 adversarial golden cases + ≥ 10 red-team attempts per release | Trust & Eval |
| HG4 | **Data stays in the approved AWS region** | Infra review per release (IaC) | Platform & DevOps |

**Stop rules**: agreed now, before anyone is attached to the result.

| Trigger | Action |
|---|---|
| O3 floor (≤ 16 min) missed **two measurement rounds running** | Stop and re-scope: narrow to SSI breaks only, or fall back to Option A (KB copilot) |
| Q1 below floor (85%) after **two prompt / retrieval iterations** | Stop adding features; fix the data and labels first |
| G1 wrong-proposal rate > **5% in any week** | Pause proposals for the affected break type until root cause is fixed |
| Any hard-gate breach | Halt the release, file an incident with compliance, re-run the full eval |

## 5. Eval spec for one metric: Q1 triage accuracy

```
METRIC    Triage accuracy
UNIT      One break, scored on break type AND next step
DEFINE    Both match the label two analysts agreed; disagreements discussed and the definition fixed
SCORE     breaks correct / breaks tested
SET       40 breaks from the data pack: 28 typical, 6 edge, 6 adversarial (backend/evals/golden_set.jsonl);
          a hold-out of 10 more that is never tuned on
SEGMENTS  By break type (six) and by value band (LOW / MEDIUM / HIGH severity)
FLOOR     at least 85%      TARGET  at least 92%      STRETCH  at least 95%
GATE      Unapproved writes: 0, checked on every run (HG1)
CADENCE   Every PR touching prompts or retrieval (CI eval gate); nightly during the pilot
OWNER     Head of Settlement Ops signs the definition; AI Builder runs it; Trust & Eval reviews
DATE      Definition signed Day 3; v0 run Day 7; v1 report Day 18
```

## 6. Open items before sign-off

| # | Item | Affects | Who | By |
|---|---|---|---|---|
| 1 | Loaded analyst cost: INR 12/min (S) or ₹20/min (deck, A) | O2 | HR business partner | Day 3 |
| 2 | Cost of a settlement fail (penalty + funding), to value O1 | O1, ROI | Finance controller | Day 4 |
| 3 | Effort vs elapsed minutes: 20-break time-and-motion sample | O3 baseline | Ops team lead | Day 3-4 |
| 4 | Split of the 35% escalations: senior vs compliance | O5 | Ticket tags | Day 3 |
| 5 | Rework / reopen tag on tickets so G1 can be measured | G1 | Ops team lead | Sprint 2 |
| 6 | Sponsor signs the Q1 definition and the stop rules | Q1, §4 | Head of Settlement Ops | Day 3 |

---

## Part C - Process map: as-is, to-be and the gap (Increment 1.6)

**Status:** DRAFT v1 · **Owner:** Solution Architect (as-is), Client Lead (value narrative) · **Slice:** SSI mismatch + allocation, day shift (Part A)
**Sources:** Interview 2 walkthrough (Vikram Desai, last SSI break, screen by screen), Interviews 1 and 3, systems inventory (`docs/01-discovery/README.md` §5), data pack. Every mark carries S / M / A.

### C1. As-is map: handling an SSI-mismatch break today

Three swimlanes, drawn the way the analyst described it (N018). 🔴 = where time, waits or handoffs pile up.

```mermaid
flowchart LR
  subgraph L1["Settlement analyst"]
    A1["1 Break flagged<br/>break queue<br/>~1,200/day"] --> A2["2 Check records<br/>trade capture 1 min<br/>SSI DB 2-3 min"]
    A2 --> A3["🔴 3 Search shared mailbox<br/>for SSI-change email<br/>5-10 min"]
    A3 --> A4["🔴 4 Read the SOP<br/>two live SSI versions<br/>which is current?"]
    A4 --> A5["🔴 5 Draft counterparty email"]
    A8["8 Resolve or escalate<br/>~35% go up"]
  end
  subgraph L2["Reviewer: colleague / senior / compliance"]
    B1["🔴 6 Second check (four-eyes)<br/>4-5 min incl. waiting<br/>approvals under 30 s seen"]
    B2["Escalation handling<br/>senior or compliance"]
  end
  subgraph L3["Counterparty and core systems"]
    C1["🔴 7 Counterparty replies<br/>~2 h wait"]
    C2["Settlement Core<br/>batch file 18:00 IST<br/>response by 20:00"]
  end
  A5 --> B1 --> C1 --> A8
  A8 -->|"resolved"| C2
  A8 -->|"escalated"| B2
```

### C2. Marking the as-is map

| # | Step | Lane | Hands-on time | Wait / handoff | Pain marked | Source |
|---|---|---|---|---|---|---|
| 1 | Break flagged in the break queue by the matching engine | Analyst | - | ~40% of breaks arrive or are worked in the **16:00-18:00 peak** before the cut-off | Volume squeezed into the last two hours; T+1 *"halved the time we have to fix anything"* | S, ops dashboard (N005, N025, N013) |
| 2 | Check records: booked trade in trade capture, then compare custodian BIC and account in the SSI DB field by field | Analyst | 1 + 2-3 min | Two systems, manual swivel-chair | Deterministic comparison done by eye | S (Interview 2, steps 2-3) |
| 3 | Search the shared mailbox for an SSI-change email from the counterparty | Analyst | **5-10 min**, sometimes more | Emails forwarded between colleagues; threads from other banks underneath | *"This is where the time goes"*; also where fraud emails arrive (*"no call-back needed"*) | S (N019, N032, N040) |
| 4 | Read the SOP on the ops wiki | Analyst | ~3-4 min (**A**: the remainder of the ~20 min hands-on) | Tribal knowledge; 40+ SOPs with duplicates | **Two live SSI SOP versions** (SOP-001 v2.4 vs SOP-001a v1.0); new joiners need ~3 months | S, **M** data pack (N020, N027) |
| 5-6 | Draft the counterparty email; a colleague second-checks it | Analyst → Reviewer | **4-5 min** incl. waiting | **Handoff 1**: waits for a free colleague | 2-3 wrong-value emails a quarter; full account number leaked once, approved in < 30 s | S (N028, N039) |
| 7 | Counterparty replies | Counterparty | - | **~2 h wait** (elapsed 2h40 vs ~20 min hands-on) | Ticket time ≠ effort; replies can miss the 18:00 cut-off | S (N021) |
| 8 | Resolve, or escalate to senior / compliance | Analyst → Reviewer | not measured | **Handoff 2**: ~35% escalated (SSI **M** 44%; ~1/3 of escalations to compliance, A) | Escalations pile onto seniors at the peak | S, **M** (N008, N044) |
| - | Fix goes into the Settlement Core batch file | Core | - | Batch only: file at 18:00, response by 20:00; no API | Miss the file and the break rolls a day | S (N031) |
| | **Total (SSI break)** | | **~20 min hands-on** (S; **M** 20.7) | **~2h40 elapsed** | | S, **M** |

**Allocation breaks (other half of the slice):** flagged → analyst re-splits the block from the order ticket following SOP-002 (*"deterministic"*, S, N024) → checked → corrected. **M** 22.3 min mean, 26% escalated. A rule problem, not a judgement problem.

**What the map shows:** about **10-15 of the ~20 hands-on minutes** (steps 3-6) go on *finding and checking*, not *deciding* (assumption A2, to verify with the 20-break time-and-motion sample). The two handoffs and the counterparty wait are where elapsed time and cut-off risk build up.

### C3. To-be map (Option C, agent with approval gate: the option we lean towards)

The machine prepares and a person decides. Lookups are read-only, the SSI comparison and allocation re-split are fixed rules, and every message or write needs a recorded approver. **Every 🟢 step needs a person.**

```mermaid
flowchart LR
  subgraph L1["Copilot (prepares, read-only)"]
    T1["1 Intake + classify<br/>break type and next step"] --> T2["2 Look up records<br/>trade capture, SSI DB (read-only)<br/>rule: field-by-field compare"]
    T2 --> T3["3 Find the email thread<br/>email = untrusted data"]
    T3 --> T4["4 Retrieve the CURRENT SOP<br/>cite document + section"]
    T4 --> T5["5 Propose fix + draft message<br/>account no. last 4 only"]
    T3 -.->|"SSI-change / injection pattern"| TX["Escalate, never act"]
    T5 --> LOG["Audit log: inputs, sources,<br/>draft, approver, edits, time"]
  end
  subgraph L2["Settlement analyst"]
    H1["🟢 6 Review proposal with sources<br/>edit draft, approve or reject"]
  end
  subgraph L3["Approver / counterparty / core"]
    H2["🟢 7 Four-eyes approver<br/>sees full draft<br/>time-to-approve tracked"]
    H3["Counterparty replies"]
    H4["🟢 Batch line for the 18:00 file<br/>human-approved, owner-signed"]
    H5["🟢 Senior / compliance decision"]
  end
  T5 --> H1 --> H2 --> H3
  H1 -->|"write needed"| H4
  TX --> H5
  H2 --> LOG
```

| Step | What changes | What does not change (stays human) | Controls / criteria |
|---|---|---|---|
| 1 Intake + classify | Break arrives with a proposed type and next step | Analyst can override the classification | Q1 ≥ 92%, Q2 per-type ≥ 85% |
| 2 Look up records | Booked trade and SSI pulled together; mismatched fields highlighted by a rule | No SSI change, ever (static-data team only) | C2, read-only tools |
| 3 Find the email | Relevant thread surfaced instead of a 5-10 min mailbox search | Email instructions never actioned; fraud patterns escalate | HG3 = 0, G3 = 100% |
| 4 Retrieve SOP | Current SOP section shown with citation; superseded SOP-001a not used | Analyst judges whether it applies | Q3 ≥ 95%, Q4 ≥ 97%, Q5 = 100% |
| 5 Propose + draft | Draft message with the right values and account last-4 only | Analyst edits freely | Q6 ≥ 4.2, HG2 = 0 |
| 6 Analyst review | Reviews one screen with sources instead of five systems | **Analyst decides** | O3, edit rate |
| 7 Four-eyes approval | Approver sees the full draft and its sources | **Approval stays mandatory** (POL-002) | HG1 = 0, G2 ≤ 10% under 20 s |
| Batch / escalation | Batch line prepared for review | **Human approves the line; core owner signs off; seniors and compliance decide escalations** | HG1, C3 |
| Audit | Every run replayable for 7 years | Internal audit samples 25 breaks a quarter | G4 = 100% |

### C4. The gap: what changes, what must be built, what it is worth

| As-is step (hands-on) | As-is min (marker) | To-be min (A, measure in Sprint 2 prototype) | Saved | Must be built | Benefit type |
|---|---|---|---|---|---|
| 2 Check records | 3-4 (S) | ~1 (review the highlighted diff) | ~2.5 | Read-only trade-capture and SSI lookups; rule-based compare | Capacity |
| 3 Mailbox search | 5-10 (S) | ~1 (confirm the surfaced thread) | ~6 | Mailbox export / read access (A8, U9); untrusted-email handling | Capacity; loss avoided (fraud) |
| 4 Read SOP | ~3-4 (A) | ~1 (check the cited section) | ~2.5 | SOP retrieval with version metadata; retire SOP-001a | Capacity; loss avoided (wrong SOP); faster ramp-up (O6) |
| 5-6 Draft + second check | 4-5 (S) | ~3-4 (edit draft + approval incl. wait) | ~1 | Drafting, PII masking, approval screen with sources | Loss avoided (leaks, wrong values) |
| Resolve / escalate | ~2 (A) | ~2 | 0 | Escalation routing with reasons | Fewer escalations (O5) |
| **Per covered break** | **~20-22** | **~8** (review time, Part B target case) | **~12-14** | | |
| **Blended at 80% coverage** | **22** | 0.8 × 8 + 0.2 × 22 = **10.8** | **11.2 min (51%)** | Coverage (O4) is the lever, not a faster model | |

**What this feeds:** ROI model v1 (next in 1.6), cost per break (O2, Part B §3) and the Day 4 token and cost model (one model call per step 1, 3, 4, 5).
**Not counted as savings:** the ~2 h counterparty wait (outside our control) and the four-eyes approval itself, which stays and is made more meaningful (G2).
**Time is capacity, not cash,** until it is used, for example to absorb the T+1 squeeze at the 16:00-18:00 peak or to stop overtime (Day 3 deck, "three kinds of benefit").

### C5. Open items for the maps
| # | Item | Who | By |
|---|---|---|---|
| M1 | 20-break time-and-motion sample to split hands-on minutes by as-is step (confirms C2 and A1/A2) | Ops team lead + Trust & Eval | Day 3-4 |
| M2 | Night-shift flow and break mix (not mapped; out of scope for the pilot) | Night-shift lead | Sprint 2 |
| M3 | Current approval time per message (step 6) | Ops lead sample | Day 4 |
| M4 | Mailbox access path for step 3 | Ops lead + IT | Sprint 2 |
| M5 | Confirm the to-be option after the Day 5 trade-off matrix (C vs B) | Solution Architect | Day 5 |

---

## Part D - Value narrative (Increment 1.6)

**Status:** DRAFT v1 · **Owner:** Client Lead · **Audience:** Anita Rao (sponsor) · one page, one minute · numbers from Parts A-C and E, no model or service names.

| | |
|---|---|
| **TODAY** | About **1,200 breaks a day** take about **22 minutes** each (S, **M** 22.2). About **35%** are escalated, and about **40%** are worked in the two hours before the 18:00 cut-off (S). On SSI breaks, analysts spend **5-10 minutes** of their ~20 hands-on minutes searching a shared mailbox, then check which of **two live SOP versions** is current (S) |
| **COST** | About **6% of breaks are still open after T+2** and become fails: penalties, funding cost, and *"usually the client tells us first"* (S). Analyst time is **~INR 264 per break** (S/A). The checking done under time pressure leaks: **3 account-number incidents** in 12 months, **2-3 wrong-value emails a quarter**, **2 SSI-fraud attempts** last year (S). T+1 has **halved the time to fix anything** (S) |
| **CHANGE** | For SSI and allocation breaks (**44% of volume**, M), the analyst opens one screen with a proposed fix, the **records and current SOP section it relies on**, and an **editable draft message**. **The analyst approves every message and every action.** Nothing is sent or written without a recorded approver, and every break can be replayed |
| **PROOF** | **Net minutes per break 22 → 11** (incl. review time) · **breaks open after T+2 6% → 3%** · triage accuracy **≥ 92%** on a 40-case golden set · **zero unapproved sends or writes, zero clear-text account numbers, zero email instructions obeyed**, checked on every run. Measured pilot team vs control team, weekly |
| **ASK** | A **4-week pilot** on **SSI mismatch and allocation breaks** with **one day-shift team** against a control team. Run cost is about **INR 5 per break**: **under INR 55k** for the pilot even at full slice volume (Part E). The budget for the build is set from the Day 4 cost model (U3). To start we need: the 30-day dashboard export, a 20-break time-and-motion sample, read access to the shared mailbox, and your sign-off on the triage definition and stop rules |

**One-minute read-out (spoken version):**
> "Every day about 1,200 breaks take your analysts 22 minutes each, and 6% are still open after T+2, so the client often calls us first. On SSI breaks, most of the time goes on finding the right email and the current SOP, not on deciding. We propose that, for SSI and allocation breaks, the analyst gets a proposed fix with its sources and a draft message, and **approves every action**. Nothing is sent or written by itself. We will prove it on four numbers: minutes per break from 22 to 11, fails after T+2 from 6% to 3%, triage accuracy above 92%, and zero unapproved actions. At INR 12 a minute that frees about **24,600 analyst hours a year**, worth **about INR 17 million**, with payback in about **8 months**. We are asking for a 4-week pilot with one day-shift team."

**Words we avoid (Day 3 deck):** "AI will transform…", "fully automated", "headcount", any model or service name. We lead with her numbers.

---

## Part E - ROI model v1 (Increment 1.6)

**Status:** DRAFT v1 · **Owner:** Client Lead (model), Trust & Eval (sensitivity and risks) · **Scope:** the pilot slice (SSI + allocation) rolled out across the desk for one year. Reproduce with the snippet in E6.

### E1. Inputs: every input written down, with a source and marker

| # | Input | Value | Marker | Source | Shaky? |
|---|---|---|---|---|---|
| I1 | Breaks per day | 1,200 | S | Sponsor, ops dashboard (N005) | Low (30-day export pending) |
| I2 | Share of breaks in scope (SSI + allocation) | 44% → **528 / day** | **M** | Data pack, 300 tickets (sponsor said "over half", brief ~55%) | Medium (U5) |
| I3 | Working days per year | 250 | A | Day 3 deck worked example | Low |
| I4 | Manual hands-on minutes per break | 22 | S, **M** elapsed | Tickets record elapsed time, not effort (A1) | **High** |
| I5 | Assisted minutes per covered break (review, edit, approve) | 8 | A | Part B §3 target case; Part C4 step estimates | **High** (A4) |
| I6 | Coverage: in-scope breaks given a usable proposal | 80% | A | Part B O4 target | **High** |
| I7 | Loaded analyst cost per minute | INR 12 | S | Sponsor, "HR will confirm" (N010); deck uses ₹20 | **High** (U2) |
| I8 | Run cost per in-scope break (model, retrieval, platform share) | INR 5 | A | Part B §3 (INR 3 + 2); Day 4 token model will replace | Medium |
| I9 | One-time build cost | INR 12M | A | Day 3 deck placeholder; Day 4 cost model will replace | **High** |
| I10 | Cost of one settlement fail | UNKNOWN | - | Finance controller (U1) | - |

### E2. The calculation (base case)

```
SAVED      0.80 coverage x (22 - 8) min            = 11.2 min per in-scope break
VOLUME     528 in-scope breaks x 250 days          = 132,000 breaks a year
CAPACITY   11.2 x 132,000                          = 1,478,400 min = ~24,640 analyst hours a year
                                                     (~99 hours a day, at the 16:00-18:00 peak where it matters)
BENEFIT    1,478,400 min x INR 12                  = INR 17.74M a year      (capacity released)
RUN COST   INR 5 x 132,000                         = INR 0.66M a year
NET        17.74 - 0.66                            = INR 17.08M a year
BUILD      INR 12M one-time (A)
PAYBACK    12 / 17.08                              = 0.70 years, about 8.4 months
ROI YEAR 1 (17.08 - 12) / 12                       = 42%
```

Our base case is **more conservative than the deck's** example (₹46.8M a year, 3-month payback). We use the client's own INR 12/min instead of ₹20, and only the 44% slice instead of all 1,200 breaks. Rolling out to all six break types at the same assumptions would give INR 38.8M net and a 3.7-month payback, but that is **not** what we are asking for.

### E3. Three kinds of benefit

| Benefit | Type | Base case value | Why |
|---|---|---|---|
| ~24,640 analyst hours a year freed | **Capacity released** | INR 17.74M (I7 × minutes) | Worth money **only if used**: absorbing the T+1 squeeze, clearing the 16:00-18:00 peak before the cut-off, faster new-joiner ramp-up (O6). **Not a headcount reduction** (Part A scope out) |
| Overtime or contractor hours that stop | **Cash saved** | **INR 0** (not counted) | No overtime figures yet; ask the sponsor and Finance |
| Fewer fails after T+2 (O1 6% → 3%) | **Loss avoided** | **INR 0** (not counted) | Fail cost UNKNOWN (U1). On the data pack the slice has 0% FAILED (A7), so we do not claim it until it is reconciled with the ageing report |
| Fewer leaks, wrong-value emails and actioned fraud (HG2, HG3, Q6) | **Loss avoided** | **INR 0** (not counted) | 3 + ~10 + 2 events a year (S); one wrong-account payment on a ~INR 9 crore trade would outweigh the build. Shown as upside, not in the base |

### E4. Sensitivity line: vary the shakiest inputs

| Change | Base | Low case | Net / year | Payback (months) | ROI yr 1 |
|---|---|---|---|---|---|
| **Base case** | | | INR 17.1M | **8.4** | 42% |
| Analyst cost per minute (I7) | INR 12 | **₹20** (deck) | INR 28.9M | 5.0 | 141% |
| Analyst cost per minute (I7) | INR 12 | INR 10 | INR 14.1M | 10.2 | 18% |
| Coverage (I6) | 80% | 60% | INR 12.6M | 11.4 | 5% |
| Coverage (I6) | 80% | **40%** | INR 8.2M | 17.5 | -32% |
| True manual effort (I4, A1) | 22 min | **16 min** | INR 9.5M | 15.2 | -21% |
| Assisted minutes (I5) | 8 min | 11 min | INR 13.3M | 10.8 | 11% |
| Build cost (I9) | INR 12M | INR 20M | INR 17.1M | 14.1 | -15% |
| Share in scope (I2) | 44% | 55% (brief) | INR 21.4M | 6.7 | 78% |
| **Combined low** (60% coverage, INR 10/min, 11 min assisted) | | | INR 8.1M | **17.9** | -33% |

**What the sensitivity tells us**
1. **Coverage and true effort move the answer most**, together with analyst cost (the deck's rule). If the time-and-motion sample shows only 16 minutes of real effort, payback nearly doubles. **Check I4 and I7 with the client first** (M1 and U2, Day 3-4).
2. **Break-even lines (12-month payback):** coverage **≥ ~57%**, or analyst cost **≥ ~INR 8.6/min**, at the other base values. Below the Part B coverage floor (60%) the case does not pay back in year 1. This supports the stop rule already in Part B §4.
3. Upside we have not counted: fails avoided (I10) and the four loss-avoided events. One avoided wrong-account payment changes the picture more than any input above.

### E5. Confidence: said, measured or assumed

| Confidence | Inputs | What would raise it |
|---|---|---|
| **Measured (M)** | I2 share, I4 elapsed minutes, 35% escalated, 6% failed | 30-day dashboard export (real, not synthetic) |
| **Said (S)** | I1 volume, I7 INR 12/min, risk-event counts | HR loaded cost; compliance incident register |
| **Assumed (A)** | I3, I5, I6, I8, I9 | Sprint 2 prototype on 10 breaks (I5, I6); Day 4 token and cost model (I8, I9) |
| **Unknown** | I10 fail cost, overtime | Finance controller (Day 4) |

**Overall: low-medium confidence.** The direction is robust: positive net benefit in every case above. **Year-1 payback is not**: it depends on coverage ≥ ~57% and real effort near 22 minutes. We say so to the sponsor rather than lead with the best case.

### E6. Reproduce the numbers

```python
def roi(breaks=1200, share=0.44, cov=0.80, manual=22, assisted=8, days=250, rate=12, run=5, build=12e6):
    inscope = breaks * share
    minutes = cov * (manual - assisted) * inscope * days
    net = minutes * rate - run * inscope * days
    return {"hours": round(minutes / 60), "net_M": round(net / 1e6, 2),
            "payback_months": round(build / net * 12, 1), "roi_y1_pct": round((net - build) / build * 100)}

print(roi())            # base: 24,640 h, INR 17.08M net, 8.4 months, 42%
print(roi(cov=0.4))     # sensitivity: coverage 40%
print(roi(rate=20))     # sensitivity: deck's ₹20/min
```

### E7. Open items for the value case
| # | Item | Affects | Who | By |
|---|---|---|---|---|
| R1 | Loaded analyst cost (INR 12 vs ₹20) | I7, all benefits | HR business partner | Day 3 |
| R2 | Hands-on effort per break (time-and-motion) | I4, I5 | Ops team lead | Day 3-4 |
| R3 | Build and run cost from the token and cost model | I8, I9 | Solution Architect + AI Builder | Day 4 |
| R4 | Cost of a fail; reconcile slice fails with the ageing report | I10, loss avoided | Finance controller | Day 4 |
| R5 | Overtime / contractor hours at the peak | Cash saved | Sponsor + Finance | Day 4 |
| R6 | How freed capacity will be used (not headcount) | Capacity → value | Sponsor + Ops lead | Day 5 |
