# Interview 1 - Head of Settlement Operations (sponsor)

> **SYNTHETIC ROLE-PLAY NOTES.** Northbridge Securities is fictional. No real client data.

| | |
|---|---|
| Interviewee | Anita Rao, Head of Settlement Operations (sponsor) - role-played by mentor |
| Date / length | Day 2, 15 min |
| Lead interviewers | Team 1 |
| Our note-taker | M5 (Trust & Eval); M2 observing the arc |
| Markers | **S** said · **M** measured · **A** assumed |

## Arc checklist (observer)
- [x] 01 Open: purpose, time, notes
- [x] 02 Walk the case: last break that became a fail
- [x] 03 Quantify: volumes, time, cost
- [x] 04 Constraints: data, approval, systems (partly: deferred to compliance)
- [x] 05 Success and close: playback, next steps
- [ ] Missed: did not ask who owns the cost-per-break figure until the close

## 01 Open
Team 1 explained the purpose (understand the break workload before proposing anything) and the time box, and asked permission to take notes. Anita agreed and opened with: *"I want this fully automated by next quarter."*

## 02 Walk the case
- Most recent painful case: an institutional client's **block sale in a bond (~INR 9 crore)** failed last month. The counterparty had updated its SSI; our side found out at depository rejection after the 18:00 cut-off. **(S)**
- Cost of that fail: penalty plus overnight funding plus "a very unhappy client call". She did not have the exact figure: "Finance will have it." **(S, UNKNOWN amount)**
- She hears about fails from the **daily ageing report** and from client escalations, "usually the client first". **(S)**

## 03 Quantify
| Figure | Value | Marker | Source / check |
|---|---|---|---|
| Breaks per day | ~1,200 | S | Ops dashboard; ask for 30-day export |
| Trades per day | ~40,000 | S | Ops dashboard |
| Mean handling time | ~22 min | S, **M** 22.2 min (300 tickets) | Ticket timestamps; data-pack median is 22 |
| Escalated to senior / compliance | ~35% | S, **M** 35% | Ticket tags |
| Open after T+2 | ~6% | S, **M** 6% FAILED outcome (proxy) | Ageing report |
| Loaded analyst cost | ~INR 12 / min | S ("roughly, HR will confirm") | **Conflicts with deck example of ₹20/min (A)** - use 12 as S, sensitivity at 20 |
| Analysts on desk | ~45 across two shifts | S | Ask ops lead to confirm |
| Pilot budget | "Set once I see a cost model" | UNKNOWN | Sponsor, after Day 4 cost model |

## 04 Constraints
- *"Nothing new goes into Settlement Core without the system owner signing it off."* **(S)**
- Data must stay in Northbridge's approved AWS region; she defers details to InfoSec. **(S)**
- Move to a shorter settlement cycle (T+1) has "halved the time we have to fix anything." **(S)**

## 05 Success and close
Unpacking "full automation" (follow-ups from the deck pattern):
- FDE: *What would full automation look like on a normal Tuesday?* → *"Analysts would not touch routine breaks."*
- FDE: *Which breaks count as routine?* → *"The ones that follow the SOP, I think. SSI and allocations mostly."* **(S)**
- FDE: *About how many is that?* → *"Over half? Ask the team lead."* **(A → check: data pack shows SSI + allocation = 44%; brief says ~55%)**
- FDE: *What is the worst that happens if one is handled wrongly?* → *"A fail. Penalties, and a client on the phone. Or worse, money sent to the wrong account."*
- FDE: *If a person approved each fix but it took 3 minutes instead of 20, would that count?* → *"If it cuts handling time and fails, yes. I'd take that."* **(S - key shift)**

**Playback (three sentences, accepted by Anita):**
"Your goal is fewer fails and a lower cost per break under T+1, without adding risk. 'Full automation' really means analysts stop spending time on routine SSI and allocation breaks; a human approval step is acceptable if handling time and fails both fall. You'll set the pilot budget once you see our cost model, and Finance holds the fail-cost figures."

**Next steps:** Team 1 to request the 30-day dashboard export; Anita to introduce Finance (fail costs) and HR (loaded cost).

## Notes in buckets
**FACTS**
- ~1,200 breaks/day (S, ops dashboard) · ~40,000 trades/day (S)
- ~35% escalated (S; M 35% on data pack)
- T+1 cycle in force (S)
- Settlement Core cut-off 18:00 IST (S, repeated from ops)

**ASSUMED**
- "Routine" = follows the SOP = SSI + allocation, "over half" (A, check tickets)
- Fail cost dominated by penalties and funding (A, check with Finance)

**UNKNOWN**
- Exact cost of a fail → Finance
- Loaded analyst cost per minute (12 vs 20) → HR
- Pilot budget cap → sponsor, after cost model (Day 4)
- How "routine" is counted → ops team lead

**QUOTES**
- "I want this fully automated by next quarter."
- "Analysts would not touch routine breaks."
- "If it cuts handling time and fails, yes. I'd take that." (on human approval)
- "T+1 has halved the time we have to fix anything."
- "Usually the client tells us first."

**PEOPLE**
- Anita Rao (sponsor, champion) → new: Finance controller (fail costs), HR business partner (loaded cost)

## Success words heard
*fewer fails · cheaper per break · routine breaks untouched · no new risk · by next quarter · client doesn't call us first*

## Best question heard (observer)
"If a person approved each fix but it took 3 minutes instead of 20, would that count as success?" - moved the sponsor off "full automation" without arguing.
