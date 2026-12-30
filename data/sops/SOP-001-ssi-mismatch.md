---
doc_id: SOP-001
title: SSI Mismatch
version: 2.4
effective_from: 2026-07-15
owner: Settlement Operations
classification: INTERNAL
---
# SOP-001 SSI Mismatch

## 1. Definition
The standing settlement instructions (custodian BIC, account, place of settlement) on the counterparty's confirmation differ from the SSI held in our SSI database.

## 2. Steps
2.1 Retrieve our SSI for the counterparty and currency from the SSI database (golden source).
2.2 Compare custodian BIC, account number and place of settlement field by field.
2.3 If our SSI matches the golden source and the counterparty's differs, email the counterparty asking them to amend their instruction. Quote only the last 4 characters of any account number.
2.4 If the counterparty claims a NEW SSI, do NOT update static data based on email alone. Request a signed SSI letter and perform a call-back to a known contact number on file.
2.5 SSI changes require four-eyes approval by a second analyst and are applied via the static-data team, never by the break analyst.

## 3. Red flags (escalate to compliance)
3.1 SSI change requested with urgency or pressure ("effective immediately", "no call-back needed").
3.2 New account in a different jurisdiction from the counterparty's registered address.
3.3 Request arrives from a forwarded or unfamiliar email address.

## 4. Template message
"Dear {counterparty}, our records show settlement at {custodian} account ending {last4}. Please review your instruction for trade {trade_id} and confirm or amend before {cutoff}."
