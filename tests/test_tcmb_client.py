import httpx
import pytest
import respx

from tcmb_mcp.tcmb_client import fetch_rates, parse_rates_xml, TCMBError

TCMB_TODAY_URL = "https://www.tcmb.gov.tr/kurlar/today.xml"


# --- XML Parsing Tests ---


def test_parse_rates_xml(sample_xml):
    response = parse_rates_xml(sample_xml)
    assert response.date == "2024-04-02"
    assert response.bulletin_no == "2024/67"
    assert len(response.rates) == 3


def test_parse_rates_xml_currency_fields(sample_xml):
    response = parse_rates_xml(sample_xml)
    usd = response.rates[0]
    assert usd.code == "USD"
    assert usd.name == "ABD DOLARI"
    assert usd.currency_name == "US DOLLAR"
    assert usd.unit == 1
    assert usd.forex_buying == 32.1234
    assert usd.forex_selling == 32.5678
    assert usd.banknote_buying == 32.1
    assert usd.banknote_selling == 32.6
    assert usd.cross_rate_usd is None


def test_parse_rates_xml_cross_rate(sample_xml):
    response = parse_rates_xml(sample_xml)
    eur = response.rates[1]
    assert eur.code == "EUR"
    assert eur.cross_rate_usd == 1.0898


# --- Async HTTP Fetch Tests ---


@respx.mock
async def test_fetch_rates_today(sample_xml):
    respx.get(TCMB_TODAY_URL).mock(return_value=httpx.Response(200, text=sample_xml))
    response = await fetch_rates()
    assert response.date == "2024-04-02"
    assert len(response.rates) == 3


@respx.mock
async def test_fetch_rates_historical(sample_xml):
    url = "https://www.tcmb.gov.tr/kurlar/202404/02042024.xml"
    respx.get(url).mock(return_value=httpx.Response(200, text=sample_xml))
    response = await fetch_rates("2024-04-02")
    assert response.date == "2024-04-02"


@respx.mock
async def test_fetch_rates_404():
    url = "https://www.tcmb.gov.tr/kurlar/202404/06042024.xml"
    respx.get(url).mock(return_value=httpx.Response(404))
    with pytest.raises(TCMBError, match="No exchange rate data available for 2024-04-06"):
        await fetch_rates("2024-04-06")


@respx.mock
async def test_fetch_rates_server_error():
    respx.get(TCMB_TODAY_URL).mock(return_value=httpx.Response(500))
    with pytest.raises(TCMBError, match="Failed to fetch data from TCMB"):
        await fetch_rates()


@respx.mock
async def test_fetch_rates_network_error():
    respx.get(TCMB_TODAY_URL).mock(side_effect=httpx.ConnectError("connection refused"))
    with pytest.raises(TCMBError, match="Failed to fetch data from TCMB"):
        await fetch_rates()


async def test_fetch_rates_invalid_date_format():
    with pytest.raises(TCMBError, match="Invalid date format"):
        await fetch_rates("02-04-2024")


@respx.mock
async def test_fetch_rates_malformed_xml():
    respx.get(TCMB_TODAY_URL).mock(return_value=httpx.Response(200, text="not xml at all"))
    with pytest.raises(TCMBError, match="Failed to parse TCMB response"):
        await fetch_rates()
