---
doc_id: SOP-003
title: Price or Quantity Mismatch
version: 2.1
effective_from: 2026-05-10
owner: Settlement Operations
classification: INTERNAL
---
# SOP-003 Price or Quantity Mismatch

## 1. Definition
Confirmation values (price, quantity or gross amount) do not match the booked trade.

## 2. Tolerances
2.1 Equities and ETFs: price difference up to 0.01% of gross amount, capped at INR 500 equivalent, may be force-matched with four-eyes approval.
2.2 Bonds: no tolerance on clean price; accrued interest differences up to 1 currency unit may be force-matched.
2.3 Quantity: no tolerance for any instrument.

## 3. Steps
3.1 Retrieve the booked trade and the confirmation.
3.2 If outside tolerance, confirm the booked value with the trader.
3.3 If our booking is wrong, raise an amendment with middle office.
3.4 If the counterparty is wrong, draft an email quoting the booked values for approval.
