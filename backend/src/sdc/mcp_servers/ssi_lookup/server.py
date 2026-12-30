"""Read-only SSI Lookup MCP server (Increment 2.7).

SSI data is CONFIDENTIAL: account numbers are masked at the tool boundary so they never reach
the model, prompts, logs or traces.
"""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from sdc.config import get_settings
from sdc.domain.repository import DataRepository
from sdc.guardrails.pii import mask_account

mcp = FastMCP("sdc-ssi-lookup")
_repo = DataRepository(get_settings().data_dir)


def ssi_view(counterparty_id: str, repo: DataRepository = _repo) -> dict:
    ssi = repo.get_ssi(counterparty_id)
    if not ssi:
        return {"error": f"no SSI for counterparty {counterparty_id}"}
    data = ssi.model_dump()
    data["account_number"] = mask_account(data["account_number"])
    return data


@mcp.tool()
def get_ssi(counterparty_id: str) -> dict:
    """Look up the firm's golden-source standing settlement instructions for a counterparty
    by counterparty ID (format 'CP' + 4 digits, e.g. CP0042). Returns custodian BIC, custodian
    name, place of settlement, currency, effective-from date and a MASKED account number
    (last 4 digits only). Read-only; cannot change SSIs."""
    return ssi_view(counterparty_id)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
