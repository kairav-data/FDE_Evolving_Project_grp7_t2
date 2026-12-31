# 03-options

Artefacts for: Options A/B/C trade-off matrix and recommendation (1.8); KB vs LangChain RAG comparison (2.4); legacy options paper (3.4)

> Owner per sprint: see the role table in the project brief (section 3).

## Contents

| File | What | Increment |
|---|---|---|
| [`break-type-placement.md`](break-type-placement.md) | Day 4 Try it 1: lowest spectrum rung for each of the six break types, with reasons and the least-sure placement | Input to 1.8 |
| [Cost model](#token-and-cost-model-increment-17) (this file) | Day 4 Try it 2-3: tokens per break by step for Options A, B and C (input, cached, output, reasoning), monthly and per-break cost, sensitivity | 1.7, input to 1.8 |
| [Options matrix and recommendation](#options-trade-off-matrix-and-recommendation-increment-18) (this file) | Day 5 Labs 1, 3, 4: four stakeholder weight sets, 15 scored cells with evidence, weighted totals, sensitivity, preferred option and when we would choose differently | 1.8 |

---

## Token and cost model (Increment 1.7)

> **SYNTHETIC** programme material. Northbridge Securities and all figures are fictional.
> Method: *FDE Day 4 - GenAI cost economics* (cost = tokens × price, by step; weight by share; caching; batch; sensitivity one input at a time).
> Evidence: success criteria and ROI v1 (`docs/02-value/README.md`), break-type placement (`break-type-placement.md`), the data pack (`data/`: 300 tickets, 120 emails, 13 SOPs, 4 policies, triage training set), the prompts in `backend/src/sdc/llm/prompts.py` and the default model in `backend/src/sdc/config.py`.

**Status:** DRAFT v1 · **Owner:** Solution Architect (model), AI Builder (token measurements) · **Scope:** **model tokens only**. Fixed floors and service fees are listed in [What this model leaves out](#7-what-this-model-leaves-out) and must be added before scoring cost in the 1.8 matrix.
**Markers:** **S** said by the client · **M** measured on the data pack · **A** assumed · **P** published price (AWS Bedrock pricing page, read 2026-12-31).

| Option | AWS service (decided by the team) | How it uses the model |
|---|---|---|
| **A. Knowledge-base copilot** | **Bedrock Knowledge Bases** (`RetrieveAndGenerate`) | Analyst asks; one retrieval + one generation call per question; no actions, no drafts |
| **B. Deterministic workflow** | **Bedrock Flows** (prompt nodes, KB node, Lambda/condition nodes for rules) | Fixed nodes per break type (placement doc): small model classifies, large model drafts; allocation and insufficient securities use **no** model after classify |
| **C. Agent with approval** | **Bedrock Agents** (action groups for `get_trade`, `get_ssi`, mailbox search, positions, CA notice; associated KB; return-of-control for approval) | The model picks the next tool each turn (orchestration loop) until it proposes; every turn resends the agent prompt and the growing trace |

### 1. Assumptions (every input, with its source)

#### 1a. Volume and mix

| # | Input | Value | Marker | Source |
|---|---|---|---|---|
| V1 | Breaks per day | 1,200 | S | Sponsor, ops dashboard (N005); Day 4 deck baseline |
| V2 | Working days per month | 22 | A | Day 4 deck ("1,200 breaks a day and 22 days") |
| V3 | Breaks per month | **26,400** | | V1 × V2 |
| V4 | Break-type mix | SSI 22.0% · allocation 22.0% · price/qty 19.0% · unmatched 15.7% · insufficient 11.7% · CA 9.7% | **M** | `data/break_tickets.csv` (300 tickets); brief mix (28/20/17/15/11/9) is a sensitivity |
| V5 | Pilot slice (SSI + allocation) | 44% = 528 / day, 132,000 / year | **M** | ROI v1, I2 (250 days) |
| V6 | Arrival rate for cache reuse | ~2 breaks / min average, ~4 / min at the 16:00-18:00 peak | S | 40% of breaks in the peak (N025) |

#### 1b. Prices (USD per 1M tokens, us-east-1, on-demand)

| Model | Used for | Input | Output (incl. reasoning) | Cache write | Cache read | Batch in / out | Marker |
|---|---|---|---|---|---|---|---|
| Claude **Sonnet 4.5** | Answers, drafts, agent orchestration | 3.00 | 15.00 | 3.75 | 0.30 | 1.50 / 7.50 | P; repo default (`config.py`) |
| Claude **Haiku 4.5** | Classify, thread match, reply classify | 1.00 | 5.00 | 1.25 | 0.10 | 0.50 / 2.50 | P; Day 4 rule "classify on a small model" |
| Titan Text Embeddings V2 | KB query embedding | 0.02 | - | - | - | - | **A** (verify on the pricing page) |

Rules that apply to every option:
- **Reasoning (extended thinking) tokens are billed as output tokens.** Sonnet 4.5 needs `budget_tokens` ≥ 1,024; we budget 1,024 and assume *average use* below that (A).
- **Prompt caching needs a minimum prefix:** 1,024 tokens on Sonnet 4.5, **4,096 on Haiku 4.5** (A, verify in the Bedrock prompt-caching docs). Cache entries live ~5 min; at V6 arrival rates a shared prefix stays warm, so we assume **90-95% cache reads** and the rest re-writes.
- **Batch** only for calls nobody waits on. Live break handling has a p95 ≤ 30 s guardrail (G5), so the only batch line is the nightly LLM-as-judge run (Q4/Q6).
- Tokens ≈ characters / 4 (Day 4 deck). AI Builder replaces these with `usage` counts from three sample breaks (Day 4 assignment).

#### 1c. Token sizes measured on the data pack

| Artefact | Tokens | Marker | Note |
|---|---|---|---|
| Break ticket (all fields) | 142 mean | **M** | `break_tickets.csv`; `resolution_notes`/`outcome` are not sent in live use |
| Counterparty email | 142 mean, 186 max | **M** | `counterparty_emails.jsonl` without the `kind` eval label |
| Trade row / SSI row (masked) | 90 / 96 | **M** | `trades.csv`, `ssi.csv` |
| Triage system prompt | ~200 | **M** | `TRIAGE_SYSTEM` in `prompts.py` |
| One few-shot triage example | ~121 | **M** | `training/triage_train.jsonl` |
| SOP chunk (section-level, pack) | 51 mean, 169 max (46 chunks) | **M** | `rag/ingest.py` over `data/sops` + `data/policies`; the pack's SOPs are short |
| **SOP chunk (production KB)** | **300** × 5 results = **1,500** retrieved | **A** | KB default fixed-size chunking (300) and `numberOfResults` 5; the real wiki has 40+ longer SOPs. Pack value (255 retrieved) is a sensitivity |

### 2. Option A: Knowledge-base copilot (Bedrock Knowledge Bases)

**Design as we would build it:** analyst opens a break and asks the KB (`RetrieveAndGenerate`, Sonnet 4.5) with the break pasted as context. Follow-up questions run in the same KB session, so earlier turns are resent. **No drafts, no actions.**

| Step (per question) | Model | Share | Input tokens | Cached | Output | Reasoning | $ / call |
|---|---|---|---|---|---|---|---|
| Query embedding | Titan V2 | every question | 40 | - | - | - | ~0.000001 |
| Retrieve + generate cited answer | Sonnet 4.5 | **80% of breaks × 3 questions** (deck) = 2.4 per break | **2,540** = KB prompt template 500 (A) + 5 chunks 1,500 (A) + break 150 (**M**) + question 40 (A) + session history 350 (A: avg of 0 / 350 / 700 over 3 turns) | **0**: the KB service builds the prompt and its static part (~500) is under the 1,024 minimum | **300** (deck) | **0**: cited Q&A over short passages; turned off to keep latency down | **0.0121** |

| Line (per month) | Quantity | Cost |
|---|---|---|
| Questions | 63,360 | - |
| Input, Sonnet 4.5 | 160.9M | $483 |
| Output, Sonnet 4.5 | 19.0M | $285 |
| Query embeddings | 2.5M | < $1 |
| Nightly judge, batch (Q4 faithfulness on a 10% sample: 2,500 in / 200 out) | 6,336 answers | $33 |
| **Total tokens** | | **$801 / month · $9,600 / year · $0.030 per break** |

Caching would only help if we called `Retrieve` + Converse ourselves with a ≥1,024-token fixed instruction block. That is Option B territory, so it is not modelled for A.

### 3. Option B: Deterministic workflow (Bedrock Flows)

**Design as we would build it:** one flow per break, branching on the classified type, following `break-type-placement.md`. Rule nodes (SSI field compare, allocation sum check, SOP-003 tolerances, chase timers, shortfall alert) are Lambda or condition nodes with **no tokens**. Drafts share one fixed prefix (draft rules + SOP-007 + POL-003 masking + two example emails, ~1,200 tokens), so they are cached.

| # | Node | Model | Share of breaks | Input (uncached) | Cached prefix | Output | Reasoning | $ / call | $ / month |
|---|---|---|---|---|---|---|---|---|---|
| B1 | Classify (type, severity, next step) | Haiku 4.5 | 100% | 1,150 = system 200 + 6 few-shot × 121 + schema 50 (≈1,000, **M**) + break 150 | 0 (under Haiku's 4,096 minimum) | 80 (JSON, **M** from training labels) | 0 | 0.00155 | $41 |
| B2 | SSI: match email thread + fraud red flags (SOP-001 §3) | Haiku 4.5 | 22% (SSI) | 1,070 = instructions 300 + 3 candidate emails 430 + break 150 + trade 90 + masked SSI 96 | 0 | 120 | 0 | 0.00167 | $10 |
| B3 | Unmatched: classify the counterparty reply | Haiku 4.5 | 11% (15.7% × 70% that get a reply, A) | 600 | 0 | 50 | 0 | 0.00085 | $2 |
| B4 | SSI: propose fix + draft email, cite SOP-001 | Sonnet 4.5 | 22% | 2,060 = break, trade, SSI, thread, rule diff 560 + KB node 1,500 | 1,200 (90% read) | 450 | 0 | 0.0137 | $80 |
| B5 | Price/qty: draft counterparty email (tolerance coded) | Sonnet 4.5 | 11.4% (19% × 60% that need an email, deck) | 1,000 = facts 400 + 2 SOP chunks 600 | 1,200 (90% read) | 350 | 0 | 0.0090 | $27 |
| B6 | CA: cited KB answer (KB node, assistive) | Sonnet 4.5 | 9.7% | 2,550 = template 500 + notice 400 + break 150 + chunks 1,500 | 0 (KB node) | 400 | 0 | 0.0137 | $35 |
| - | Allocation, insufficient securities after B1 | none | 33.7% | - | - | - | - | 0 | $0 |
| B7 | Nightly judge, batch (Q6 rubric on all drafts and CA answers: 1,500 in / 200 out) | Sonnet 4.5 batch | 43.1% | 1,500 | - | 200 | - | 0.0037 | $43 |
| | **Total tokens** | | | | | | | | **$237 / month · $2,850 / year · $0.009 per break** |

**Reasoning:** off on every node. Each node does one bounded job, and the risky judgement (fraud flags) routes to compliance by rule, not by a longer think. Turning on 1,024 thinking tokens for B4 is in the sensitivity table.
**Caching:** check that Flows prompt nodes pass a cache point for the chosen model. If they don't, run B4/B5 as a Lambda node calling Converse with `cachePoint`. Without caching the total is $262 (§5).

### 4. Option C: Agent with approval (Bedrock Agents)

**Design as we would build it:** one Bedrock Agent (Sonnet 4.5) handles every break type. Each orchestration turn either calls an action group or the KB, or returns the proposal. The proposal and draft then go to the analyst through return-of-control (approval, HG1). Step cap = `agent_step_budget` 12 (`config.py`).

| Turn type | Model | Per break | Input (uncached) | Cached prefix | Output | Reasoning | $ / turn |
|---|---|---|---|---|---|---|---|
| Orchestration turn (pick tool / read result / propose) | Sonnet 4.5 | **5 turns** average (A): SSI ~6 (trade, SSI, mailbox, KB, propose), allocation ~4, price/qty ~5, unmatched ~4, insufficient ~3-4, CA ~5; ~3% multi-cause breaks run 10+ | **2,250** average: break 150 + growing trace of tool results (150-300 each, KB 1,500 in the last 2 turns) + prior turns' rationale and reasoning, which must be resent | **3,000**: orchestration template + instructions + 6 action-group schemas + KB description (A), 95% read | 210 average (150 per tool turn, 450 on the final draft turn) | **400** average per turn (A; budget 1,024) | **0.0173** |

| Line (per month) | Quantity | Cost |
|---|---|---|
| Orchestration turns | 132,000 | - |
| Cached prefix: reads / writes | 376M / 20M | $113 / $74 |
| Uncached input | 297M | $891 |
| Output (rationale, tool calls, drafts) | 27.7M | $416 |
| **Reasoning tokens** (billed as output) | **52.8M** | **$792** |
| Nightly judge, batch (same as B7) | 11,378 | $43 |
| **Total tokens** | | **$2,329 / month · $27,900 / year · $0.088 per break** |

**Reasoning matters most here:** it is a third of C's bill, and it runs on every turn including the trivial ones. Two levers: keep the 1,024 budget and lower it on "read the tool result" turns, or move allocation and insufficient securities off the agent entirely (deterministic pre-route, as in B), which cuts ~25% of turns.
**Caching:** check that Bedrock Agents prompt caching is available for the chosen model and region. Without it the bill is **$3,329** (+43%).

### 5. Compare

| Tokens only | A. Knowledge base | B. Workflow (Flows) | C. Agent (Bedrock Agents) |
|---|---|---|---|
| Per month | $801 | **$237** | $2,329 |
| Per year | $9,600 | **$2,850** | $27,900 |
| Per break, full desk | $0.030 (INR 2.7) | **$0.009 (INR 0.8)** | $0.088 (INR 7.8) |
| Per break, pilot slice (SSI + allocation) | $0.029 (INR 2.6) | **$0.009 (INR 0.8)** | $0.087 (INR 7.6) |
| Pilot slice per year (132,000 breaks) | $3,840 | **$1,220** | $11,430 |
| Model calls per break | 2.4 | 1.7 | 5 (up to 12) |
| Reasoning share of bill | 0% | 0% | 34% |
| Drafts messages? | No | Yes, with approval | Yes, with approval |

INR at **88 per USD (A)**. Analyst time is INR 264 per break (S/A), so tokens are **0.3% (B) to 3% (C)** of the manual cost of a break.

**Why our B is cheaper than the deck's demo ($666):** the placement doc puts a third of breaks on rules with no model call after classify. Classify runs on the small model, and only corporate actions get a KB answer step, not every break.

### 6. Sensitivity (one input at a time, monthly, tokens only)

| Change | A | B | C | What it tells us |
|---|---|---|---|---|
| **Base case** | $801 | $237 | $2,329 | |
| Retrieved text doubles (3,000 tokens) | $1,086 | $281 | $2,566 | A is the most exposed to chunk size; tune `numberOfResults` on Q3 before scaling |
| Retrieved text at the pack's measured size (255) | $565 | $202 | $2,131 | Lower bound; real SOPs are longer |
| Classify on Sonnet instead of Haiku (B1) | - | $319 | - | +35%; keep Haiku unless Q1 says otherwise (spike log) |
| No prompt caching | $801 | $262 | **$3,329** | Caching matters for C (+43%), barely for B |
| Reasoning 1,024 on the SSI draft (B4) | - | $327 | - | Even with reasoning, B stays far below C |
| C without reasoning | - | - | $1,537 | Test on the golden set whether trajectory quality holds |
| C reasoning 1,000 per turn | - | - | $3,517 | Budget fully used |
| C 8 turns per break (retries, messy breaks) | - | - | $3,700 | Turn count is C's biggest unknown; cap and log it |
| Volume × 2 | $1,602 | $475 | $4,657 | Linear; no volume discounts assumed |

**What moves the answer most:** for C, turns per break, reasoning per turn and caching. For A, retrieved tokens and questions per break. B is small and stable under every change above. The ranking **B < A < C** holds in every row.

### 7. What this model leaves out

These are not tokens, but they must go into the 1.8 cost score (Day 5 deck: "include the fixed floors, not only tokens"):

| Line | Options | Why it matters |
|---|---|---|
| Vector store under the KB (OpenSearch Serverless or S3 Vectors) | A, B, C | A fixed floor. The deck's placeholder was $500/month, larger than B's tokens |
| Bedrock Flows node transitions | B | Per-transition fee; ~6-10 nodes per break |
| Bedrock Guardrails (PII masking, prompt attack filter, HG2/HG3) | A, B, C | Billed per text unit, not per token |
| Lambda, Step Functions/EventBridge, S3, KMS, CloudWatch, Langfuse | B, C | Small, but on every break |
| Build cost (people, evals, security review) | A < B < C | ROI v1 I9 placeholder INR 12M |

### 8. Open items

| # | Item | Who | By |
|---|---|---|---|
| CM1 | Replace character-based estimates with `usage` counts (input, output, cache read/write, reasoning) from 3 sample breaks per option | AI Builder (seat holders) | Day 4 assignment |
| CM2 | Confirm prompt-caching support and minimum prefix in Flows prompt nodes and Bedrock Agents for Sonnet 4.5 / Haiku 4.5 | AI Builder | Day 5 |
| CM3 | Measure turns per break and reasoning tokens per turn on the 10-break agent prototype (Increment 2.6) | AI Builder | Sprint 2 |
| CM4 | Price the fixed floors in the Pricing Calculator, one estimate link per option | Solution Architect + Platform & DevOps | Day 5 |
| CM5 | Confirm the approved region (C5/HG4); prices above are us-east-1 | InfoSec lead | Day 5 |
| CM6 | Re-price on the current model generation (e.g. Sonnet 5.5 / Haiku 5.5) once Bedrock prices are confirmed; re-run the golden set before switching | Solution Architect | Sprint 2 |
| CM7 | Feed run cost into ROI v1: I8 placeholder is INR 5 per break (INR 3 model + 2 platform). Tokens come to INR 0.8 (B) to INR 7.8 (C), so for C, I8 must rise | Client Lead | Day 5 |

### 9. Reproduce the numbers

```python
P = {"sonnet": dict(i=3.00, o=15.00, cw=3.75, cr=0.30, bi=1.50, bo=7.50),
     "haiku":  dict(i=1.00, o=5.00,  cw=1.25, cr=0.10, bi=0.50, bo=2.50)}
EMBED, BREAKS_DAY, DAYS = 0.02, 1200, 22
MIX = dict(SSI=0.220, ALLOC=0.220, PQ=0.190, UNM=0.157, INS=0.117, CA=0.097)

def call(m, inp, out, think=0, cached=0, hit=0.0, batch=False):
    p = P[m]
    if batch:
        return ((inp + cached) * p["bi"] + (out + think) * p["bo"]) / 1e6
    return (inp * p["i"] + cached * (hit * p["cr"] + (1 - hit) * p["cw"]) + (out + think) * p["o"]) / 1e6

def option_a(retrieved=1500, **_):
    return {"ask": 0.80 * 3 * (call("sonnet", 500 + retrieved + 150 + 40 + 350, 300) + 40 * EMBED / 1e6)}

def option_b(retrieved=1500, classify="haiku", think_ssi=0, cache=True, hit=0.90, **_):
    pre, cp = (0, 1200) if cache else (1200, 0)
    return {"classify": call(classify, 1150, 80),
            "thread+flags": MIX["SSI"] * call("haiku", 1070, 120),
            "reply-classify": MIX["UNM"] * 0.70 * call("haiku", 600, 50),
            "ssi-draft": MIX["SSI"] * call("sonnet", pre + 560 + retrieved, 450, think_ssi, cp, hit),
            "pq-draft": MIX["PQ"] * 0.60 * call("sonnet", pre + 400 + retrieved * 0.4, 350, 0, cp, hit),
            "ca-kb-answer": MIX["CA"] * call("sonnet", 500 + 400 + 150 + retrieved, 400)}

def option_c(turns=5, prefix=3000, dyn=2250, out=210, think=400, cache=True, hit=0.95, retrieved=1500, **_):
    dyn += (retrieved - 1500) * 2 / turns
    return {"agent-turns": turns * call("sonnet", dyn if cache else dyn + prefix, out, think,
                                        prefix if cache else 0, hit)}

def total(opt, vol=1, **kw):
    lines = {"A": option_a, "B": option_b, "C": option_c}[opt](**kw)
    share, inp = (0.80 * 3 * 0.10, 2500) if opt == "A" else (MIX["SSI"] + MIX["PQ"] * 0.60 + MIX["CA"], 1500)
    lines["judge(batch)"] = share * call("sonnet", inp, 200, batch=True)
    per_break = sum(lines.values())
    return per_break, per_break * BREAKS_DAY * vol * DAYS

for o in "ABC":
    pb, m = total(o)
    print(o, f"${pb:.4f}/break  ${m:,.0f}/month  ${m * 12:,.0f}/year")
print("C no caching", round(total("C", cache=False)[1]), "| C 8 turns", round(total("C", turns=8)[1]))
```

---

## Options trade-off matrix and recommendation (Increment 1.8)

> **SYNTHETIC** programme material. Method: *FDE Day 5 - Options trade-off exercise* (five criteria, 1-5 anchored scale, weights locked before scoring, evidence behind every score, test other weights, three conditions for choosing differently).
> Evidence: `docs/01-discovery/` (interviews, `interview_notes.csv` rows `N0xx`), `docs/02-value/README.md` (criteria O/Q/G/HG, ROI v1), `break-type-placement.md`, and the [cost model](#token-and-cost-model-increment-17) above.

**Status:** DRAFT v1 · **Owner:** Solution Architect (matrix), Client Lead (weights with the stakeholders) · **Markers:** **E** score rests on evidence in the repo · **G** guess, with how we will check it

**Options as we would build them** (scored on the design, not the label):
- **A.** Bedrock Knowledge Base over the SOPs. The analyst asks and gets cited answers. No lookups, no drafts, no actions.
- **B.** Bedrock Flows following the placement doc: rules for the fixed steps, Haiku classifies, Sonnet drafts, KB node for corporate actions. Every send needs analyst approval.
- **C.** Bedrock Agent with action groups for trade, SSI, mailbox, positions and CA notices, plus the KB. Return-of-control approval before any send or batch line.

### 1. Weights (Lab 1): four sets from the stakeholders

Each set sums to 100. The weights are **inferred from the interviews (A)** and still need each stakeholder to confirm them (open item OM1). We **lock W4 as the base before scoring**. W1-W3 are the tests the Day 5 deck asks for.

| Set | Fit | Cost | Feasibility | Adoption | Security | Why, in the stakeholder's words |
|---|---|---|---|---|---|---|
| **W1 Sponsor**: Anita Rao, Head of Settlement Ops | **35** | 20 | 20 | 10 | 15 | Fewer fails and *"cheaper per break"* (O1, O2); *"fully automated by next quarter"* (N001) makes speed to build count; accepts approval *"if it cuts handling time and fails"* (N015); *"no new risk"* |
| **W2 Ops team lead**: Vikram Desai | 30 | 10 | 15 | **30** | 15 | *"Show me where it got it from... let me change the email"* (N034); *"if it's a headcount exercise... my team won't touch it"* (N033); time goes on the mailbox search (N019), so fit matters too; does not hold the budget |
| **W3 Compliance officer**: Meera Iyer | 15 | 5 | 15 | 15 | **50** | *"Nothing goes to a counterparty without four eyes"* (N038); *"a tool can prepare; a person decides"* (N048); replay any break (N055); hard gates HG1-HG4; adoption counts because approvers must not rubber-stamp (N039, N056) |
| **W4 Desk consensus (base, locked)** | **27** | **12** | **17** | **18** | **26** | Mean of W1-W3, rounded. All three must sign the pilot, and compliance holds the hard gates |
| *Reference: Day 5 deck default* | *30* | *20* | *20* | *15* | *15* | *The deck's starting point, shown for comparison only* |

What the sets show: **fit leads for the sponsor and ops lead, security for compliance**. Cost is the lowest weight for everyone except the sponsor. That fits the cost model: tokens are 0.3-3% of the INR 264 analyst cost per break.

### 2. Scores (Lab 3): one line of evidence per cell

Anchors (Day 5): **1** = barely moves the metrics / highest cost / skills or tools we lack / users would resist / large open risks; **5** = meets every target / lowest cost / we can build it comfortably / users would pull it in / risks small and controlled.

| Criterion | A. Knowledge base | B. Workflow (Flows) | C. Agent (Bedrock Agents) |
|---|---|---|---|
| **Fit** | **2** (E). Answer-only does not pull the trade/SSI records, find the email thread or draft the message, so the 5-10 min mailbox search (N019) and 4-5 min draft stay manual. O3 22 → 11 min is not reachable, and O4 coverage cannot be counted (`break-type-placement.md`, "lower rungs rejected"). It does help P2 (two SOP versions), P12 (new joiners, O6) and CA reading | **4** (E/G). Covers ~90% of volume on fixed paths. The pilot slice (SSI + allocation) sits on rung 3, and drafts plus rules reach the O3 target at 80% coverage (ROI v1). **Not 5:** messy or multi-cause breaks (~3%) and finding the thread in one retrieval step (A8) are untested (G, spike + Sprint 2 prototype) | **4** (E/G). Same slice and same O3 path, plus it handles multi-cause breaks and several mailboxes. **Not 5:** no break type needs an agent as its lowest rung (placement doc), so the extra flexibility pays on ~3% of breaks. 5 turns × a few seconds each puts G5 (p95 ≤ 30 s) at risk at the 16:00-18:00 peak (G) |
| **Cost** | **5** (E). Lowest build: managed KB, no flow or tool code. Token run cost $801/month, mid of the three. Year 1 is dominated by build (ROI I9), not tokens | **4** (E). Lowest run cost ($237/month tokens), but more build than A: Flows, rule Lambdas, draft prompts, approval screen. Fixed floors (vector store, node transitions) not yet priced (CM4) | **2** (E). Highest run cost ($2,329/month, 10× B; $3,700 at 8 turns, $3,329 without caching) and the highest build and test burden (trajectory evals, red-team). Not 1, because tokens are still small against analyst cost |
| **Feasibility** | **5** (E). Increment 2.3 already plans the SOP KB; `rag/retriever.py` has a `BedrockKBRetriever`. No dependency on mailbox access | **4** (E/G). Triage prompt, draft prompt, PII masking and rules exist in `backend/`. Flows does not pause for a human, so approval ends the flow and a second flow (or Step Functions callback) resumes it (G, check in the console). Depends on mailbox access (A8/U9), as C does | **3** (E/G). The repo's agent is LangGraph (`agent-graph.md`), so Bedrock Agents means re-implementing nodes as action groups and prompt overrides. Prompt caching and reasoning settings need verifying (CM2), and turns per break are unknown (CM3). Return-of-control does give a native approval point |
| **Adoption** | **3** (E). Shows sources, which the ops lead asked for (N034), and helps new joiners (N027). But *"my analysts know what they are doing"* (N017): an answer box saves experienced analysts little on the SSI breaks they spend time on | **4** (E). One screen with proposal, sources and an editable draft is exactly what N034 asks for. Predictable steps are easy to explain to the ops lead and to compliance. Not 5 until analysts see it on real breaks (G, Sprint 2 demo, edit rate) | **3** (G). Same screen as B, and the sponsor likes the "more automated" story (N001). But less predictable proposals and peak-time latency risk the ops lead's trust (N017, N034), and compliance worries about rubber-stamping (N039). Check in the Sprint 2 demo |
| **Security** | **5** (E). Read-only over SOPs; no sends, no writes, so HG1 holds by design. No email or SSI data in the path, so HG2/HG3 exposure is minimal. Data stays in-region with a managed KB (HG4) | **4** (E). Writes only through approval (HG1). Email is read by one bounded node with a fixed JSON output and cannot choose tools (HG3). A fixed path is easy to replay (G4, N055). Residual risk: email bodies reach a model at all (U7/N054) and drafts carry SSI fields (HG2 masking) | **2** (E). The model chooses tools, so an injected email can steer which tool runs next (HG3, OWASP LLM01/agentic). Wider surface: more tools and a longer context with untrusted text. Approval via return-of-control keeps HG1, and Agent traces help replay, so not 1 (Day 5 worked cell: "manageable with an approval gate and narrow tools") |

B scores 4 on every criterion. That is the evidence, not a default 3-or-4 (Day 5 fault "all threes"). Each 4 names what would make it a 5, and those are the cells to test first.

### 3. Weighted totals (Lab 3-4)

Total = Σ (score × weight) / 100.

| Weight set | A. Knowledge base | B. Workflow | C. Agent | Leader | Margin |
|---|---|---|---|---|---|
| **W4 Desk consensus (base)** | 3.83 | **4.00** | 2.89 | **B** | B +0.17 over A |
| W1 Sponsor | 3.75 | **4.00** | 3.00 | **B** | B +0.25 |
| W2 Ops team lead | 3.50 | **4.00** | 3.05 | **B** | B +0.50 |
| W3 Compliance officer | **4.25** | 4.00 | 2.60 | **A** | A +0.25 |
| *Day 5 deck default* | *3.80* | ***4.00*** | *2.95* | *B* | *B +0.20* |
| *Cost-heavy test (10/40/20/15/15)* | ***4.40*** | *4.00* | *2.55* | *A* | *A +0.40* |

**Does the ranking survive?**
1. **B leads under three of the four stakeholder sets**, and under the deck default. **The leader changes to A** when security or cost carries most of the weight. Holding the other base weights in proportion, A overtakes B once **security reaches ~38**.
2. **C is last or second-last under every set.** C's best plausible scores (fit 5, security 4, feasibility 4) give 3.85, still below B's 4.00. C needs the evidence below to change, not new weights.
3. **A vs B is a real contest under compliance weights**, so the two cells that separate them are **A fit (2) and B security (4)**. The Sprint 2 prototype and the threat model must test these.

**Score sensitivity (base weights W4):**

| If the evidence says | Change | New total | Leader |
|---|---|---|---|
| The thread can't be found in one retrieval step, or coverage < 60% | B fit 4 → 3 | B 3.73 vs A 3.83 | **A** |
| B fit 3 and analysts don't use the drafts | B fit 3, adoption 3 | B 3.55 | **A** |
| Answer-only moves nothing measurable | A fit 2 → 1 | A 3.56 | B (by more) |
| Agent prototype is fast and clean, guardrails proven | C fit 5, security 3 | C 3.42 | B |
| Agent strong on every count | C fit 5, feas 4, adopt 4, sec 4, cost 3 | C 4.15 | **C** |

### 4. Recommendation

```
PREFERRED  Option B, deterministic workflow on Bedrock Flows, for the pilot slice (SSI mismatch + allocation),
           weighted total 4.00 vs A 3.83 and C 2.89 on the locked desk-consensus weights (W4).
           The SOP Knowledge Base is built either way (B uses it in its KB node), so analysts also get
           cited SOP answers, which is A's main benefit, without choosing A.
```

**Because:**
1. **It is the only option that moves the outcome criteria at a cost and risk the desk accepts.** It drafts and proposes, so O3 (22 → 11 min) is reachable. A cannot, because the mailbox search and the draft stay manual (fit 2 vs 4). It does this through a fixed path with an approval step, which is what compliance will sign (N048, N055).
2. **It is the cheapest to run and cheap enough to build.** $237/month in tokens ($0.009 or INR 0.8 per break), about 10× less than C. About a third of breaks need no model call after classification (placement doc).
3. **It keeps the controls simple to prove.** No model chooses tools, untrusted email is read by one bounded node, and every run follows the same replayable path. That supports HG1-HG3 and G4 with tests we already planned.

**Risks still open, and how we check them:**

| # | Risk | Check | Owner | By |
|---|---|---|---|---|
| R1 | Weights are inferred, not yet confirmed by the three stakeholders | Play back W1-W4 and lock with the sponsor; record any change and re-run §3 | Client Lead | Day 6 readout |
| R2 | B can't find the SSI email thread in one retrieval step, or mailbox access is refused (A8/U9) | Sprint 2 prototype on 10 SSI breaks; IT answer on mailbox export | AI Builder, Ops lead | Sprint 2 |
| R3 | Flows can't pause for approval or cache prompts | Console check: approval resume pattern and cache points (CM2) | AI Builder | Day 5-6 |
| R4 | Fixed floors (vector store, Flows transitions, Guardrails) change the cost order | Pricing Calculator estimate per option (CM4) | Solution Architect, Platform & DevOps | Day 5 |
| R5 | Scores marked G (B fit, B/C adoption, C fit) rest on no test yet | Lab 2 spike log on 10 breaks, then the 10-break prototype | AI Builder, Trust & Eval | Day 5 / Sprint 2 |

**When we would choose differently** (one of each kind, per the Day 5 deck):

| Kind | Condition | Then |
|---|---|---|
| **Priority changes** | Compliance weights security at ~38 or more, or the sponsor makes cost the top criterion (cost-heavy set) | **Choose A** (4.25 under W3, 4.40 cost-heavy): ship the cited SOP copilot first and add B's drafting once the threat model is signed |
| **A fact changes** | The prototype shows B's fit is 3: thread not found in one step, coverage below the 60% floor (O4), or O3 floor missed twice (Part B stop rule) | **Choose A** for the slice (A leads at 3.83 vs 3.73), or narrow B to SSI only, as the stop rule says |
| **A fact changes (upwards)** | Multi-cause or unclear breaks are well above 3% in the 30-day export, *and* the agent prototype holds p95 ≤ 30 s and HG3 = 0 on red-team | **Choose C for those breaks only**, as an escalation route from B, not a replacement |
| **A constraint changes** | InfoSec says email bodies may not be sent to a model (U7/N054), or the approved region lacks Flows/Agents (HG4) | **Choose A**: it is the only option with no email in the path |

### 5. Three-minute pitch (Lab 6)

> **Answer:** we recommend Option B: a fixed workflow that prepares each SSI and allocation break and drafts the message, with an analyst approving every send.
> **Why:** it is the only option that can halve handling time (22 → 11 min), because it does the mailbox search and the draft. It costs about INR 0.8 a break to run. And it follows the same replayable path every time, which is what compliance asked for.
> **Evidence:** 4.00 against 3.83 for the knowledge base and 2.89 for the agent on weights drawn from all three of you. It leads under the sponsor's and the ops lead's priorities, and the agent costs 10× more for flexibility that only ~3% of breaks need.
> **Risks:** finding the right email in one step and getting mailbox access are still untested. We check both on 10 real breaks in Sprint 2.
> **What changes it:** if security outweighs everything else, or the prototype misses the coverage floor, we would start with the knowledge base. If messy multi-cause breaks turn out common, we add the agent for those only.

### 6. Open items for the matrix

| # | Item | Who | By |
|---|---|---|---|
| OM1 | Confirm W1-W3 with Anita Rao, Vikram Desai and Meera Iyer; lock W4 | Client Lead | Day 6 |
| OM2 | Score solo, then as a team (Lab 3), and record where scores differed by 2+ | Whole team | Day 5 |
| OM3 | Spike log on 10 tickets across the six types (`spike-log.md`) as evidence for B/C fit | AI Builder | Day 5 |
| OM4 | Add the fixed floors to the cost score (CM4) and re-check cost scores | Solution Architect | Day 5 |
| OM5 | Security evidence and first risk register for B (`docs/05-security`) | Trust & Eval | Day 5 assignment |

```python
S = {"A": [2, 5, 5, 3, 5], "B": [4, 4, 4, 4, 4], "C": [4, 2, 3, 3, 2]}   # fit, cost, feas, adopt, sec
W = {"W1 Sponsor": [35, 20, 20, 10, 15], "W2 Ops lead": [30, 10, 15, 30, 15],
     "W3 Compliance": [15, 5, 15, 15, 50], "W4 Desk consensus": [27, 12, 17, 18, 26]}
for name, w in W.items():
    totals = {o: sum(s * x for s, x in zip(sc, w)) / 100 for o, sc in S.items()}
    print(f"{name:18}", totals, "->", max(totals, key=totals.get))
```
