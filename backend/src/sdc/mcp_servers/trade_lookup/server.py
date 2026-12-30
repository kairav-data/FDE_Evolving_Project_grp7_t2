"""Read-only Trade Lookup MCP server (Increment 2.7).

Run standalone (stdio):   uv run sdc-trade-mcp
Inspect:                  npx @modelcontextprotocol/inspector uv run sdc-trade-mcp
"""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from sdc.config import get_settings
from sdc.domain.repository import DataRepository

mcp = FastMCP("sdc-trade-lookup")
_repo = DataRepository(get_settings().data_dir)


@mcp.tool()
def get_trade(trade_id: str) -> dict:
    """Look up a booked trade in trade capture by its trade ID (format 'T' + 10 digits,
    e.g. T2026000123). Returns trade date, settle date, ISIN, side, quantity, price, currency,
    gross amount, counterparty ID and block ID. Read-only. Returns {"error": ...} if not found."""
    trade = _repo.get_trade(trade_id)
    return trade.model_dump() if trade else {"error": f"trade {trade_id} not found"}


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
