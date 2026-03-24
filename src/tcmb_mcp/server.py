from mcp.server.fastmcp import FastMCP

from tcmb_mcp.models import ConversionResult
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


@mcp.tool(
    annotations={
        "readOnlyHint": True,
        "destructiveHint": False,
        "openWorldHint": True,
    }
)
async def convert(
    amount: float,
    from_currency: str,
    to_currency: str,
    date: str | None = None,
) -> dict:
    """Convert an amount between two currencies using TCMB rates.

    Uses forex_selling rates. TRY is the implicit base — conversions between
    two non-TRY currencies go through TRY as a cross-rate.

    Args:
        amount: Amount to convert.
        from_currency: Source currency code (e.g. "USD", "TRY").
        to_currency: Target currency code.
        date: Date in YYYY-MM-DD format. Omit for today's rates.
    """
    try:
        response = await fetch_rates(date)
    except TCMBError as exc:
        raise ValueError(str(exc))

    rates_by_code = {r.code: r for r in response.rates}

    def get_try_rate(code: str) -> float:
        """Get the forex_selling rate for 1 unit of currency in TRY."""
        if code == "TRY":
            return 1.0
        if code not in rates_by_code:
            raise ValueError(f"Unknown currency code: {code}")
        rate = rates_by_code[code]
        if rate.forex_selling is None:
            raise ValueError(f"No forex selling rate available for {code}")
        return rate.forex_selling / rate.unit

    from_rate = get_try_rate(from_currency)
    to_rate = get_try_rate(to_currency)

    # from_currency → TRY → to_currency
    try_amount = amount * from_rate
    result = try_amount / to_rate
    effective_rate = from_rate / to_rate

    return ConversionResult(
        amount=amount,
        from_currency=from_currency,
        to_currency=to_currency,
        result=round(result, 4),
        rate=round(effective_rate, 6),
        date=response.date,
    ).model_dump(by_alias=True)
