"""Spawns the MCP servers over stdio (Increment 2.7)."""

import pytest

from sdc.agent.tools import MCPToolClient


@pytest.mark.integration
def test_trade_and_ssi_via_mcp(repo):
    t = repo.list_breaks(limit=1)[0]
    client = MCPToolClient()
    trade = client.call("get_trade", {"trade_id": t.trade_id})
    assert trade["trade_id"] == t.trade_id
    ssi = client.call("get_ssi", {"counterparty_id": t.counterparty_id})
    assert ssi["account_number"].startswith("****")
