---
doc_id: SOP-002
title: Missing or Wrong Allocation
version: 1.9
effective_from: 2026-03-01
owner: Settlement Operations
classification: INTERNAL
---
# SOP-002 Missing or Wrong Allocation

## 1. Definition
A block trade is not split correctly across client accounts: allocations missing, quantities that do not sum to the block quantity, or an allocation to the wrong account.

## 2. Steps
2.1 Retrieve the block trade and its allocations.
2.2 Check that allocation quantities sum exactly to the block quantity. Any difference is a break; there is no tolerance.
2.3 Compare allocations to the order ticket from front office.
2.4 Correct and resend allocations. This is a deterministic step and does not require counterparty email unless the counterparty has already affirmed the wrong split.

## 3. Escalation
3.1 Escalate to front office if the order ticket itself is ambiguous.
3.2 If a sub-account is closed, escalate to client onboarding before re-allocating.
