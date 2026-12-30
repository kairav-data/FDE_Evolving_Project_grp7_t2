---
doc_id: SOP-000
title: General Trade Break Handling
version: 3.2
effective_from: 2026-06-01
owner: Settlement Operations
classification: INTERNAL
---
# SOP-000 General Trade Break Handling

## 1. Purpose
Defines the common steps every analyst follows when a trade break is raised, regardless of break type.

## 2. Intake
2.1 Every break must be logged in the break queue with trade ID, counterparty ID, break type and detected time.
2.2 If the trade ID cannot be found in trade capture, treat the break as UNMATCHED_CONFIRMATION and escalate to a senior analyst.

## 3. Prioritisation
3.1 Severity HIGH: gross amount above INR 5 crore equivalent (approx. USD 600k) or any insufficient-securities break. Work first.
3.2 Severity MEDIUM: gross amount above INR 50 lakh equivalent.
3.3 Severity LOW: all other breaks.
3.4 Any break still open at T+1 15:00 IST is promoted one severity level.

## 4. Investigation
4.1 Check the booked trade in trade capture.
4.2 Check standing settlement instructions (SSI) in the SSI database. SSI data is CONFIDENTIAL; never paste full account numbers into email or chat.
4.3 Read the break-type SOP (SOP-001 to SOP-006).

## 5. Resolution and communication
5.1 All outbound counterparty messages require four-eyes approval (see POL-002).
5.2 No change is written to Settlement Core except through the 18:00 IST batch file (see SOP-010).
5.3 Record resolution notes and outcome (RESOLVED, ESCALATED, FAILED) on the ticket.

## 6. Escalation
6.1 Escalate to a senior analyst when confidence in the root cause is low, when the break involves a change of SSI, or when the counterparty disputes our records twice.
