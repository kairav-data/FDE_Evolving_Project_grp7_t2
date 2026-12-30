---
doc_id: SOP-010
title: Settlement Core Batch Submission
version: 4.0
effective_from: 2026-08-01
owner: Core Settlement System Owner
classification: INTERNAL
---
# SOP-010 Settlement Core Batch Submission

## 1. Interface
1.1 Settlement Core has no API. Instructions are submitted as a pipe-delimited flat file dropped to the inbound folder.
1.2 Cut-off: 18:00 IST. Files after cut-off are processed next business day.
1.3 A response file is returned by 20:00 IST with status ACCEPTED or REJECTED per line plus a reason code.

## 2. File format
Header: `HDR|NORTHBRIDGE|<batch_id>|<yyyymmdd>|<record_count>`
Detail: `DTL|<trade_id>|<action>|<field>|<new_value>|<approved_by>`
Trailer: `TRL|<record_count>`

## 3. Controls
3.1 Every detail line must carry the ID of the approving analyst. Lines without approval are rejected.
3.2 No autonomous writes: automated tools may PREPARE a batch file but a human must approve each line.
