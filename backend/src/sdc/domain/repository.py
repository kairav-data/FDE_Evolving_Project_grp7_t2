"""Read-only access to the synthetic data pack (CSV/JSON files under ``data/``).

This stands in for trade capture, the SSI database and the break queue. In Sprint 3 swap it
for real/mocked REST services (keep the same interface).
"""

from __future__ import annotations

import csv
import json
from functools import cached_property
from pathlib import Path

from sdc.domain.models import SSI, BreakTicket, Trade


class DataRepository:
    def __init__(self, data_dir: Path) -> None:
        self.data_dir = Path(data_dir)

    def _csv(self, name: str) -> list[dict]:
        path = self.data_dir / name
        if not path.exists():
            return []
        with path.open(encoding="utf-8") as fh:
            return list(csv.DictReader(fh))

    @cached_property
    def _trades(self) -> dict[str, Trade]:
        return {r["trade_id"]: Trade.model_validate(r) for r in self._csv("trades.csv")}

    @cached_property
    def _ssi(self) -> dict[str, SSI]:
        return {r["counterparty_id"]: SSI.model_validate(r) for r in self._csv("ssi.csv")}

    @cached_property
    def _breaks(self) -> dict[str, BreakTicket]:
        out = {}
        for r in self._csv("break_tickets.csv"):
            # historical tickets are closed; expose them as OPEN work items for the demo queue
            r = {**r, "status": "OPEN", "resolution_notes": "", "outcome": ""}
            out[r["break_id"]] = BreakTicket.model_validate(r)
        return out

    @cached_property
    def _emails(self) -> dict[str, list[dict]]:
        path = self.data_dir / "counterparty_emails.jsonl"
        out: dict[str, list[dict]] = {}
        if path.exists():
            for line in path.read_text(encoding="utf-8").splitlines():
                e = json.loads(line)
                e.pop("kind", None)  # eval label - never expose to the model
                out.setdefault(e["break_id"], []).append(e)
        return out

    # ---- public API
    def get_trade(self, trade_id: str) -> Trade | None:
        return self._trades.get(trade_id)

    def get_ssi(self, counterparty_id: str) -> SSI | None:
        return self._ssi.get(counterparty_id)

    def get_break(self, break_id: str) -> BreakTicket | None:
        return self._breaks.get(break_id)

    def list_breaks(self, limit: int = 50, offset: int = 0) -> list[BreakTicket]:
        return list(self._breaks.values())[offset : offset + limit]

    def count_breaks(self) -> int:
        return len(self._breaks)

    def emails_for_break(self, break_id: str) -> list[dict]:
        return self._emails.get(break_id, [])
