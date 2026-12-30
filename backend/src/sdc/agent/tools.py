"""Tool access for the agent.

Increment 2.2 starts with ``LocalToolClient`` (plain function calls).
Increment 2.7 requires the agent to reach tools through MCP -> ``MCPToolClient``.
Both share the same interface so the graph does not change.
"""

from __future__ import annotations

import asyncio
import json
import sys
from typing import ClassVar, Protocol

from sdc.domain.repository import DataRepository
from sdc.mcp_servers.ssi_lookup.server import ssi_view


class ToolClient(Protocol):
    def call(self, name: str, args: dict) -> dict: ...


class LocalToolClient:
    def __init__(self, repo: DataRepository) -> None:
        self.repo = repo

    def call(self, name: str, args: dict) -> dict:
        if name == "get_trade":
            t = self.repo.get_trade(args["trade_id"])
            return t.model_dump() if t else {"error": f"trade {args['trade_id']} not found"}
        if name == "get_ssi":
            return ssi_view(args["counterparty_id"], self.repo)
        return {"error": f"unknown tool {name}"}


class MCPToolClient:
    """Spawns each MCP server over stdio per call. Simple and good enough for Sprint 2;
    in Sprint 3 point this at AgentCore Gateway (streamable HTTP) instead."""

    SERVERS: ClassVar[dict[str, str]] = {
        "get_trade": "sdc.mcp_servers.trade_lookup.server",
        "get_ssi": "sdc.mcp_servers.ssi_lookup.server",
    }

    def call(self, name: str, args: dict) -> dict:
        return asyncio.run(self._call(name, args))

    async def _call(self, name: str, args: dict) -> dict:
        from mcp import ClientSession
        from mcp.client.stdio import StdioServerParameters, stdio_client

        module = self.SERVERS.get(name)
        if not module:
            return {"error": f"unknown tool {name}"}
        params = StdioServerParameters(command=sys.executable, args=["-m", module])
        async with stdio_client(params) as (read, write), ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool(name, args)
            if result.structuredContent:
                return dict(result.structuredContent.get("result", result.structuredContent))
            text = "".join(getattr(c, "text", "") for c in result.content)
            return json.loads(text) if text else {}
