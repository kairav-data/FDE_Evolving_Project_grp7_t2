# Interview 2 - Ops team lead

> **SYNTHETIC ROLE-PLAY NOTES.** Northbridge Securities is fictional. No real client data.

| | |
|---|---|
| Interviewee | Vikram Desai, Settlement Ops team lead (day shift) - role-played by mentor |
| Date / length | Day 2, 15 min |
| Lead interviewers | **Team 2 (us)**: M1 Client Lead (lead), M2 Architect (second) |
| Note-taker | M5 (Trust & Eval); M3 and M4 tracking data and volume points |
| Markers | **S** said · **M** measured · **A** assumed |

## Arc checklist (observer)
- [x] 01 Open
- [x] 02 Walk the case: last SSI break, screen by screen
- [x] 03 Quantify
- [x] 04 Constraints
- [x] 05 Success and close
- [ ] Missed: did not ask about the night shift's experience

## 01 Open
M1 opened with the purpose and the 15 minutes, and stressed: "We're here to understand the work, not to sell a tool." Vikram opened with: *"My analysts know what they are doing."* Body language: arms folded until question 2.

## 02 Walk the case (last break he personally handled, yesterday)
SSI mismatch on an equity buy from a counterparty in London.
1. Break appears in the **break queue** (ops dashboard) at ~11:20, flagged by the matching engine. **(S)**
2. Opens **trade capture** to check the booked trade: 1 min. **(S)**
3. Opens the **SSI database**, compares custodian BIC and account: 2-3 min. **(S)**
4. Searches the **shared mailbox** for any SSI-change email from that counterparty: *"This is where the time goes - 5 to 10 minutes, sometimes more, because people forward things to each other."* **(S)**
5. Checks the **ops wiki** SOP because "there are two versions of the SSI SOP and I always forget which one is current." **(S - matches SOP-001 vs SOP-001a in data pack)**
6. Drafts an email to the counterparty and asks a colleague to check it: 4-5 min including waiting. **(S)**
7. Counterparty replies 2 hours later; ticket closed at ~14:00. Hands-on time ~20 min; elapsed ~2h40. **(S; note: elapsed ≠ effort)**

## 03 Quantify
| Figure | Value | Marker | Source / check |
|---|---|---|---|
| Hands-on time, SSI break | ~20 min | S, **M** 20.7 min mean (data pack) | Tickets record elapsed time, not effort: need a time-and-motion sample |
| Share of time "chasing" (mailbox + email) | "Most of it, half at least" | S | Time-and-motion sample of 20 breaks |
| SSI + allocation share | "Well over half" | S, **M** 44% on data pack vs 55% in brief | Re-check against 30-day export |
| Allocation fix | "Deterministic: we re-split from the order ticket" | S | Rule candidate |
| Peak | 16:00-18:00 IST, ~40% of the day's breaks worked before the 18:00 cut-off | S | Dashboard hourly export |
| Analysts | 28 day shift + 17 night shift | S (sponsor said ~45 ✔) | |
| New-joiner ramp-up | "Three months before I trust them on SSIs" | S | |
| Wrong-email incidents | "Two or three a quarter go out with a typo or wrong value" | S | Ask compliance for incident log |

## 04 Constraints
- *"Nothing goes to a counterparty without a second pair of eyes. That's not my rule, it's compliance's, and I agree with it."* **(S)**
- Static-data (SSI) changes are made by a separate **static-data team**, never by analysts. **(S)**
- Settlement Core: *"We drop a file at 18:00 and get a response by 20:00. Nobody's going to build us an API."* **(S)**
- Counterparty emails are free-form and *"often have three other banks' threads forwarded underneath."* **(S)**

## 05 Success and close
- M1: *What worries you most?* → *"That this is a headcount exercise dressed up as a tool. If it is, my team won't touch it."* **(S - adoption risk)**
- M2: *What would make an analyst trust a suggestion?* → *"Show me where it got it from. The SOP section, the SSI record. And let me change the email before it goes."* **(S)**
- M3 card: *When an analyst gets a break wrong, how do you find out?* → *"The counterparty tells us, or it fails. We don't track rework."* **(S, UNKNOWN rework rate)**
- *"If it finds the right email and the right SOP, and drafts the message, that's 10 minutes back per break."* **(S, A - to measure)**

**Playback (accepted, with one correction):**
"Analysts lose most of their time finding emails, checking which SOP is current, and drafting and checking counterparty messages, especially for SSI breaks before the 18:00 cut-off. Allocation fixes are rule-based and don't need anything clever. Your team would use an assistant that shows its sources and lets them edit and approve, provided it isn't a headcount play."
*Correction from Vikram:* "Not 'most' of the time for every type. For corporate actions it's reading the notice that takes time, not email."

**Next steps:** Vikram to share the hourly dashboard export and allow a 20-break time-and-motion sample next week; introduce the static-data team lead.

## Notes in buckets
**FACTS**
- Break flow: queue → trade capture → SSI DB → shared mailbox → wiki SOP → draft → second check → send (S)
- Two SSI SOP versions live on the wiki (S; data pack SOP-001 v2.4 vs SOP-001a v1.0)
- 18:00 IST batch cut-off, response by 20:00 (S)
- SSI changes owned by the static-data team (S)
- 45 analysts across two shifts (S, matches sponsor)

**ASSUMED**
- ~10 min saved per SSI break if the email search and draft are assisted (A)
- Chasing is ≥50% of hands-on time (A, time-and-motion sample)
- Ticket timestamps overstate effort because of waiting time (A, compare with sample)

**UNKNOWN**
- Rework rate (breaks reopened or corrected) → nobody tracks; propose a ticket tag
- Night-shift workload and break mix → night shift lead
- Exact count of "routine" breaks → 30-day export
- Wrong-email incident count → compliance

**QUOTES**
- "My analysts know what they are doing."
- "This is where the time goes - 5 to 10 minutes, sometimes more."
- "There are two versions of the SSI SOP and I always forget which one is current."
- "Show me where it got it from... and let me change the email before it goes."
- "If it's a headcount exercise dressed up as a tool, my team won't touch it."

**PEOPLE**
- Vikram Desai (ops lead, cautious → conditional supporter) → new: static-data team lead, night-shift lead

## Success words heard
*find the right email · the current SOP · show me the source · I can edit it · minutes back per break · not a headcount play · new joiners up to speed faster*

## Best question heard (observer)
"Walk me through the last break you handled, screen by screen." - unlocked the 7-step flow and the duplicate-SOP problem in under 4 minutes.
