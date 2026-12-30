---
doc_id: POL-003
title: Data Classification and Handling (extract, synthetic)
version: 1.4
classification: INTERNAL
---
# POL-003 Data Classification

## 1. Classes
1.1 CONFIDENTIAL: SSI data, account numbers, client identities. INTERNAL: SOPs, trade data. PUBLIC: none in this system.
## 2. Rules
2.1 CONFIDENTIAL data stays in the approved AWS region and is encrypted with KMS at rest.
2.2 Account numbers must never appear in clear text in logs, traces or prompts sent to third-party services.
