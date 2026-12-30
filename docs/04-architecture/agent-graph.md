# Agent graph v1 (as built in `backend/src/sdc/agent/graph.py`)

```mermaid
flowchart TD
  START --> intake --> classify --> extract --> retrieve_sop --> lookup --> propose
  propose -- low confidence / injection / human-decision type --> escalate --> log
  propose -- email or batch_write --> approve{{"approve (interrupt)"}}
  approve -- approve / edit --> act --> log
  approve -- reject --> log
  log --> END
  classDef ctl fill:#fef3c7;
  class approve,escalate ctl;
```

* Typed state: `agent/state.py`; checkpointer: `InMemorySaver` (swap for AgentCore Memory / DynamoDB in Sprint 3).
* Step budget: `SDC_AGENT_STEP_BUDGET`; any node error or overrun short-circuits to `log`.
* Tools: `LocalToolClient` today -> `MCPToolClient` (stdio) -> AgentCore Gateway (Sprint 3).
