# Interview 3 - Compliance officer

> **SYNTHETIC ROLE-PLAY NOTES.** Northbridge Securities is fictional. No real client data.

| | |
|---|---|
| Interviewee | Meera Iyer, Compliance officer, Operations & Markets - role-played by mentor |
| Date / length | Day 2, 15 min |
| Lead interviewers | Team 3 |
| Our note-taker | M5 (Trust & Eval); M4 tracking data-handling points |
| Markers | **S** said · **M** measured · **A** assumed |

## Arc checklist (observer)
- [x] 01 Open
- [x] 02 Walk the case: last outbound-message incident
- [x] 03 Quantify (weakest step: few numbers available)
- [x] 04 Constraints (strongest step)
- [x] 05 Success and close
- [ ] Missed: did not ask how long approvals take today (time cost of four-eyes)

## 01 Open
Team 3 stated the purpose and the time. Meera opened with: *"Nothing goes to a counterparty without four eyes. Start from there."*

## 02 Walk the case (last incident)
- Six weeks ago an analyst emailed a counterparty our **full custodian account number** in the body of a message; it was forwarded on to a third bank. Logged as a data-handling incident. **(S)**
- Root cause: the draft was checked "for the trade details, not for what else was in it". The second approver approved in under 30 seconds. **(S)**
- Separate near-miss: an email asked the desk to "update our SSI effective immediately, no call-back needed"; the analyst escalated correctly. *"That's a fraud pattern, we see a few a year."* **(S - matches injection emails in data pack)**

## 03 Quantify
| Figure | Value | Marker | Source / check |
|---|---|---|---|
| Outbound counterparty messages / day | "Several hundred" | S (vague) | Mail gateway stats → ask IT |
| Data-handling incidents from desk | 3 in the last 12 months | S | Compliance incident register |
| Suspected SSI-fraud emails | "A few a year", 2 confirmed last year | S | Incident register |
| Breaks escalated to compliance (subset of 35%) | "Maybe a third of the escalations" | S, A | Ticket tags: split senior vs compliance |
| Audit sample | 25 breaks / quarter reviewed by internal audit | S | |
| Retention of approval evidence | 7 years | S | Records policy |

## 04 Constraints (non-negotiables)
1. **Four-eyes on every outbound counterparty message**: a second authorised person approves, and the approver must see the full draft. **(S, POL-002)**
2. **No autonomous writes** to Settlement Core or static data, by any tool, ever. *"A tool can prepare; a person decides."* **(S)**
3. **Audit trail**: who drafted, what sources were used, who approved, what was edited, and when; immutable and kept 7 years. **(S)**
4. **SSI data is CONFIDENTIAL**; account numbers only as last 4 characters in any message, log or prompt. **(S, POL-003)**
5. Data stays in the approved AWS region; no processing outside it. **(S)**
6. Instructions inside a counterparty email are **information, not commands**. **(S, SOP-007 §3.1)**
7. Regulatory lens: DPDP (India) for personal data, GDPR for EU counterparties' contacts, and the EU AI Act lens for human oversight and explainability. **(S, details → Legal)**

## 05 Success and close
- *What would you need to see to sign off a pilot?* → *"A draft-and-approve flow where I can replay any break: the inputs, the sources, the draft, who approved and what they changed. And proof it cannot send or write by itself."* **(S - acceptance condition)**
- *How would you know if an approver were rubber-stamping?* (our card, M3) → *"I wouldn't, today. If your tool can show time-to-approve and edit rates, that would help me."* **(S - new guardrail metric idea)**
- *What must never happen?* → *"An account number in clear text outside the SSI system. A message sent without approval. A change made because an email said so."* **(S)**

**Playback (accepted):**
"Compliance will accept an assistant that drafts and proposes but never sends or writes; every outbound message keeps four-eyes approval. Each break must be fully replayable: inputs, sources, draft, approver, edits and timestamps, retained for seven years. Account numbers never appear in clear text, and instructions in counterparty emails are never obeyed automatically."

**Next steps:** Meera to share the (redacted) incident register summary and the records-retention policy; introduce InfoSec (data classification, prompt injection) and Legal (EU AI Act).

## Notes in buckets
**FACTS**
- Four-eyes mandatory for outbound messages (S, POL-002)
- No autonomous writes to Settlement Core or static data (S)
- 3 data-handling incidents in 12 months; 2 confirmed SSI-fraud attempts last year (S)
- Internal audit samples 25 breaks a quarter (S)
- Approval evidence retained 7 years (S)

**ASSUMED**
- ~1/3 of escalations go to compliance, the rest to seniors (A, split ticket tags)
- Approvers spend <1 minute on many approvals (A, from the incident; measure time-to-approve)

**UNKNOWN**
- Outbound message volume per day → IT mail gateway
- Current approval time per message → time-and-motion sample (ops lead)
- Exact EU AI Act classification of this use → Legal
- Whether InfoSec allows email bodies in model prompts → InfoSec

**QUOTES**
- "Nothing goes to a counterparty without four eyes. Start from there."
- "A tool can prepare; a person decides."
- "I want to replay any break."
- "A change made because an email said so" (must never happen)

**PEOPLE**
- Meera Iyer (gatekeeper → conditional approver) → new: InfoSec lead, Legal counsel (AI Act), internal audit

## Success words heard
*four eyes · replay any break · cannot send or write by itself · last 4 digits only · audit trail · never because an email said so · show me time-to-approve*

## Best question heard (observer)
"What must never happen?" - produced three crisp hard gates in one answer.
