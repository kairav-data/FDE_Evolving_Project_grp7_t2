# Try it 1 (Day 4): placing the six break types on the solution spectrum

> **SYNTHETIC** programme material. Northbridge Securities and all figures are fictional.
> Method: *FDE Day 4 - Solution spectrum* ("move right only when the rung on the left cannot meet the success criteria"; "when not to use an agent").
> Evidence: SOP-001 to SOP-011 (`data/sops/`), the data pack (`data/break_tickets.csv`, 300 tickets), Day 2 interviews and the pain-point log (`docs/01-discovery/README.md` §3-4), success criteria and process map (`docs/02-value/README.md`).
> Feeds: Increment **1.8** options trade-off matrix (Day 5).

**Status:** DRAFT v1 · **Owner:** Solution Architect · **Markers:** **S** said · **M** measured on the data pack · **A** assumed

## The facts every placement has to respect (from the deck)

| Baseline | Reach | Safety metric |
|---|---|---|
| ~1,200 breaks a day, ~22 min each, ~35% escalated (S, **M**) | Read-only trade capture and SSI lookups, confirmation files in S3, the SOP wiki, shared mailbox (access TBC), **Settlement Core batch-file only** (18:00 / 20:00, no API) | **Unapproved writes = 0** (HG1); four-eyes on every outbound message (POL-002) |

## The spectrum

| Rung | | Example |
|---|---|---|
| 1 | SaaS copilot | Amazon Q-style or vendor assistant, configured |
| 2 | Managed AWS | Bedrock Knowledge Bases (cited answers), Bedrock Agents |
| 3 | Deterministic workflow | Step Functions / Bedrock Flows: fixed steps, the model does one job per step |
| 4 | Agent framework | Agent on AgentCore (LangGraph / Strands): the model picks the next step |
| 5 | Custom build | Our own code where no product fits (e.g. the Settlement Core batch-file adapter) |

## Steps 01-05: the placement table

"First thought" is where the team placed each type before the exercise: the Day 2 pain-point tags plus the Option C agent graph we had already sketched for every break type (`docs/04-architecture/agent-graph.md`).

| # | Break type | Share: brief / **M** | **M** escalated / failed | Input | Path | First thought | **Lowest rung that could work** | One-line reason |
|---|---|---|---|---|---|---|---|---|
| 1 | **SSI mismatch** | 28% / 22% | 44% / 0% | **Mixed**: structured fields (BIC, account, place of settlement) + **free-text** counterparty email (forwarded threads, fraud patterns) | **Fixed**: SOP-001 §2.1-2.5 is a written sequence; the only *search* is finding the right email thread | Rung 4 agent | **3 - Workflow** ⬇ | Steps can be drawn in advance (lookup → rule compare → find thread → current SOP → draft → approve). The model does three bounded jobs (thread match, red-flag check, draft), and red flags (§3) route to compliance, not to a loop |
| 2 | **Missing / wrong allocation** | 20% / 22% | 26% / 0% | **Structured**: block qty, allocation qtys, order ticket | **Fixed**: sum check with **no tolerance**, compare to order ticket, re-split (SOP-002 §2.4 "deterministic") | Rule (Day 2) | **3 - Workflow, no model call** | Pure rules. A model adds cost and error and nothing else. Escalations (ambiguous ticket, closed sub-account) are fixed branches |
| 3 | **Price / quantity mismatch** | 17% / 19% | 21% / 0% | **Structured**: booked vs confirmed price, qty, gross | **Fixed**: tolerance table (SOP-003 §2) → trader check → amend or email | Rule + model explanation | **3 - Workflow** (model only drafts the counterparty email) | Tolerances are rules and must be **coded from SOP-003 v2.1**, not retrieved: SOP-011 contradicts it (0.05% "without approval"), and retrieval could pick the wrong one (Q5) |
| 4 | **Unmatched confirmation** | 15% / 16% | 49% / **26%** | **Structured**: platform status + timestamps; the reply is free text | **Fixed and timed**: chase at +4 h, T+0 17:00, escalate at T+1 11:00 (SOP-004 §2) | RPA / workflow | **3 - Workflow (scheduled)**; the template needs no model, one model step classifies replies | A timer and a template. The highest fail rate in the data pack comes from **missed chase times**, which a schedule fixes better than reasoning |
| 5 | **Insufficient securities** | 11% / 12% | 20% / **17%** | **Structured**: projected positions, shortfall | **Fixed** up to a **human decision** (borrow / partial / controlled fail, SOP-006 §2.2 "must not be automated") | Alert, human decides | **3 - Workflow alert, no model call** | Compute the shortfall, alert the funding desk, record the penalty estimate. The decision is human by policy, so there is nothing for a model to decide |
| 6 | **Corporate-action impact** | 9% / 10% | **59%** / 0% | **Free text**: CA notices (event type, dates, ratio, terms vary by issuer) | **Partly a search**: read notice → apply SOP-005 §2.2-2.3; mergers and ambiguous terms always escalate (§2.4-2.5) | Rung 4 agent (RAG-heavy) | **2 - Managed knowledge base** (assistive, cited answers, no actions) ⬇ | The hard part is *reading*, not *acting*. A cited answer over the notice and SOP-005 helps the analyst, who still decides (*"do not guess entitlements"*). At 10% volume the saving is too small to pay for an agent loop (deck: "the saving is small") |

**Done-when check:** ✔ every type has a rung and a reason · ✔ **two types placed lower than first thought**: SSI mismatch (4 → 3) and corporate action (4 → 2).

### Lower rungs we considered and rejected
| Type | Lower rung tried | Why it fails the criteria |
|---|---|---|
| SSI mismatch | 2 - Knowledge base only | Answer-only does not pull the trade/SSI records, find the thread or draft the message, so the 5-10 min mailbox search and 4-5 min draft stay manual. O3 (22 → 11 min) is not reachable |
| SSI mismatch | 1 - SaaS copilot | No custom four-eyes approval flow or replayable audit (HG1, G4), and no control over masking (HG2) |
| Price / qty, Unmatched conf. | 2 - Knowledge base only | They need lookups, a tolerance rule and a timer, which an answer cannot do |
| Corporate action | 1 - SaaS copilot | Data must stay in the approved AWS region (HG4); SOP and notice citations need our own ingestion and version metadata (Q5) |

### What would move a type **up** a rung
| Type | Move up to | Trigger (to test, not assume) |
|---|---|---|
| SSI mismatch | 4 - Agent | Prototype shows the email thread can't be found in one retrieval step (several mailboxes, forwarded chains), so steps must be chosen per break |
| Corporate action | 3 - Workflow | Notice extraction (event, dates, ratio) is reliable enough (Q7-style exact match ≥ 99%) to compute entitlements under SOP-005 §2.2-2.3 |
| Corporate action | 4 - Agent | Notices often need several sources (issuer notice + exchange circular + custodian message) to reach an answer |
| Any type | 4 - Agent | A break's **type is unclear or has several causes** (e.g. SSI + price at once), so investigating across systems is open-ended. This is the case for Option C |

## Step 06: the placement we are least sure of

**Corporate-action impact at rung 2.**
- *For rung 2:* 59% are escalated anyway, mergers and ambiguous terms must escalate, and the analyst must decide entitlements. So assistive reading plus citations is the safe floor.
- *Against:* splits, bonuses and dividends follow a fixed formula (SOP-005 §2.3). If notices extract reliably, a rung 3 workflow could do more for those events and cut the escalation rate (O5).
- *How we will settle it:* label the 29 CA tickets in the data pack by event type. If most are split / bonus / dividend with clean dates and ratios, move CA to rung 3 for those events and keep rung 2 for mergers and rights issues. **Owner:** AI Builder · **By:** Day 5 matrix.

**First pass on the data pack (M, 29 CA tickets, labelled by the event named in the description):**

| Event group | Tickets | Escalated | SOP-005 path |
|---|---|---|---|
| Formulaic: bonus 1:1 (7), cash dividend (7), 2-for-1 split (3) | **17 (59%)** | 8 (47%) | §2.3 fixed formula |
| Rights issue (6), merger with share exchange (6) | 12 (41%) | 9 (75%) | §2.4-2.5 always escalate |

The event type is stated plainly in every ticket, and `data/corporate_actions.csv` has it as a structured `event` field. So extraction looks easy for the formulaic majority. **Proposed revision:** a **split placement**, with rung 3 (workflow) for bonus, dividend and split and rung 2 (cited KB answer) for rights and mergers. Before adopting it, confirm that the real notices are as clean as the synthetic ones.

Runner-up: **SSI mismatch at rung 3**. It depends on assumption A8 (mailbox access) and on finding the thread in one retrieval step.

## What this means for the Day 5 options matrix

| Rung | Break types | Share (**M**) | Model calls per break |
|---|---|---|---|
| 2 - Knowledge base (assistive) | Corporate action | ~10% | 1 (cited answer) |
| 3 - Workflow, with model steps | SSI mismatch, price / qty, unmatched confirmation | ~57% | 1-3 (classify / match thread / draft) |
| 3 - Workflow, **no model** | Allocation, insufficient securities | ~34% | 0 |
| 4 - Agent | None as the *lowest* rung | 0% | - |

1. **No break type needs an agent as its lowest rung.** By the deck's rule (move right only when the left cannot meet the criteria), Option C has to earn its place on cases with mixed or unclear causes, not on a break type.
2. **Option B (deterministic workflow) covers ~90% of volume**, and **about a third of breaks need no model call at all**. That cuts the Try it 2 token model and the run-cost input I8 in the ROI model (`docs/02-value/README.md` Part E).
3. **Our pilot slice (SSI + allocation) sits on rung 3.** The Part C to-be map was drawn for Option C. Its *shape* is already a fixed path with an approval interrupt (as is `agent-graph.md`: intake → classify → extract → retrieve → lookup → propose → approve → act → log). Day 5 must decide whether the agent runtime is worth its cost and testing burden for that path, or whether a workflow does the same job more cheaply.
4. Every placement keeps the controls: four-eyes before any send, **unapproved writes = 0**, and the Settlement Core adapter is a **rung 5 custom component** (batch file, no product fits) on every option.
