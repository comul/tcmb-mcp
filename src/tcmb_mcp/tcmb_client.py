import re

import httpx
from defusedxml.ElementTree import fromstring

from tcmb_mcp.models import CurrencyRate, RatesResponse

TCMB_BASE_URL = "https://www.tcmb.gov.tr/kurlar"


class TCMBError(Exception):
    """Raised when TCMB data cannot be fetched or parsed."""


def _parse_float(element, tag: str) -> float | None:
    """Extract a float from an XML child element, returning None if empty."""
    child = element.find(tag)
    if child is None or not child.text:
        return None
    return float(child.text)


def _parse_int(element, tag: str) -> int:
    child = element.find(tag)
    return int(child.text)


def parse_rates_xml(xml_text: str) -> RatesResponse:
    """Parse TCMB XML response into a RatesResponse."""
    root = fromstring(xml_text)

    # Date format in XML: "02.04.2024" → convert to "2024-04-02"
    raw_date = root.attrib["Tarih"]
    day, month, year = raw_date.split(".")
    date = f"{year}-{month}-{day}"

    bulletin_no = root.attrib["Bulten_No"]

    rates: list[CurrencyRate] = []
    for currency in root.findall("Currency"):
        rates.append(
            CurrencyRate(
                code=currency.attrib["CurrencyCode"],
                name=currency.findtext("Isim", ""),
                currency_name=currency.findtext("CurrencyName", ""),
                unit=_parse_int(currency, "Unit"),
                forex_buying=_parse_float(currency, "ForexBuying"),
                forex_selling=_parse_float(currency, "ForexSelling"),
                banknote_buying=_parse_float(currency, "BanknoteBuying"),
                banknote_selling=_parse_float(currency, "BanknoteSelling"),
                cross_rate_usd=_parse_float(currency, "CrossRateUSD"),
            )
        )

    return RatesResponse(date=date, bulletin_no=bulletin_no, rates=rates)


def _validate_date(date: str) -> None:
    """Validate date format is YYYY-MM-DD."""
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", date):
        raise TCMBError("Invalid date format. Use YYYY-MM-DD.")


def _build_url(date: str | None) -> str:
    """Build TCMB URL for today or a specific date."""
    if date is None:
        return f"{TCMB_BASE_URL}/today.xml"
    # date is "YYYY-MM-DD" → need "YYYYMM/DDMMYYYY.xml"
    year, month, day = date.split("-")
    return f"{TCMB_BASE_URL}/{year}{month}/{day}{month}{year}.xml"


async def fetch_rates(date: str | None = None) -> RatesResponse:
    """Fetch exchange rates from TCMB for today or a specific date."""
    if date is not None:
        _validate_date(date)
    url = _build_url(date)
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url)
    except httpx.HTTPError as exc:
        raise TCMBError(f"Failed to fetch data from TCMB: {exc}") from exc

    if response.status_code == 404:
        display_date = date or "today"
        raise TCMBError(
            f"No exchange rate data available for {display_date}. "
            "TCMB only publishes rates on business days."
        )
    if response.status_code >= 400:
        raise TCMBError(f"Failed to fetch data from TCMB: HTTP {response.status_code}")

    try:
        return parse_rates_xml(response.text)
    except Exception as exc:
        raise TCMBError("Failed to parse TCMB response.") from exc
