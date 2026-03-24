from mcp.server.fastmcp import FastMCP

from tcmb_mcp.tcmb_client import fetch_rates, TCMBError

mcp = FastMCP("tcmb")


@mcp.tool(
    annotations={
        "readOnlyHint": True,
        "destructiveHint": False,
        "openWorldHint": True,
    }
)
async def list_currencies() -> list[dict]:
    """List all currencies supported by TCMB.

    Returns currency codes, Turkish names, and English names.
    Useful for discovering valid currency codes before calling other tools.
    """
    response = await fetch_rates()
    return [
        {
            "code": rate.code,
            "name": rate.name,
            "currency_name": rate.currency_name,
        }
        for rate in response.rates
    ]


@mcp.tool(
    annotations={
        "readOnlyHint": True,
        "destructiveHint": False,
        "openWorldHint": True,
    }
)
async def get_rates(
    date: str | None = None,
    currencies: list[str] | None = None,
) -> dict:
    """Fetch TCMB exchange rates for a given date or today.

    Args:
        date: Date in YYYY-MM-DD format. Omit for today's rates.
        currencies: Filter by currency codes (e.g. ["USD", "EUR"]). Omit for all.
    """
    try:
        response = await fetch_rates(date)
    except TCMBError as exc:
        raise ValueError(str(exc))

    if currencies:
        available = {r.code for r in response.rates}
        for code in currencies:
            if code not in available:
                raise ValueError(f"Unknown currency code: {code}")
        response.rates = [r for r in response.rates if r.code in currencies]

    return response.model_dump()
