from mcp.server.fastmcp import FastMCP

from tcmb_mcp.tcmb_client import fetch_rates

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
