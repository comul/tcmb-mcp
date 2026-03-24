import json

import httpx
import pytest
import respx
from mcp.server.fastmcp.exceptions import ToolError

from conftest import SAMPLE_XML
from tcmb_mcp.server import mcp

TCMB_TODAY_URL = "https://www.tcmb.gov.tr/kurlar/today.xml"


def parse_result(result):
    """Extract structured data from call_tool result."""
    if isinstance(result, tuple):
        # (content_list, structured_dict) — e.g. list return
        return result[1]["result"]
    # list of TextContent — e.g. dict return
    return json.loads(result[0].text)


@respx.mock
async def test_list_currencies():
    respx.get(TCMB_TODAY_URL).mock(return_value=httpx.Response(200, text=SAMPLE_XML))
    result = await mcp.call_tool("list_currencies", {})
    data = parse_result(result)
    assert len(data) == 3
    assert data[0]["code"] == "USD"
    assert data[0]["name"] == "ABD DOLARI"
    assert data[0]["currency_name"] == "US DOLLAR"
    assert "forex_buying" not in data[0]


@respx.mock
async def test_get_rates_today():
    respx.get(TCMB_TODAY_URL).mock(return_value=httpx.Response(200, text=SAMPLE_XML))
    result = await mcp.call_tool("get_rates", {})
    data = parse_result(result)
    assert data["date"] == "2024-04-02"
    assert data["bulletin_no"] == "2024/67"
    assert len(data["rates"]) == 3


@respx.mock
async def test_get_rates_with_currency_filter():
    respx.get(TCMB_TODAY_URL).mock(return_value=httpx.Response(200, text=SAMPLE_XML))
    result = await mcp.call_tool("get_rates", {"currencies": ["USD", "EUR"]})
    data = parse_result(result)
    assert len(data["rates"]) == 2
    codes = [r["code"] for r in data["rates"]]
    assert codes == ["USD", "EUR"]


@respx.mock
async def test_get_rates_historical():
    url = "https://www.tcmb.gov.tr/kurlar/202404/02042024.xml"
    respx.get(url).mock(return_value=httpx.Response(200, text=SAMPLE_XML))
    result = await mcp.call_tool("get_rates", {"date": "2024-04-02"})
    data = parse_result(result)
    assert data["date"] == "2024-04-02"


@respx.mock
async def test_get_rates_invalid_currency():
    respx.get(TCMB_TODAY_URL).mock(return_value=httpx.Response(200, text=SAMPLE_XML))
    with pytest.raises(ToolError, match="Unknown currency code"):
        await mcp.call_tool("get_rates", {"currencies": ["XYZ"]})


@respx.mock
async def test_get_rates_404():
    url = "https://www.tcmb.gov.tr/kurlar/202404/06042024.xml"
    respx.get(url).mock(return_value=httpx.Response(404))
    with pytest.raises(ToolError, match="No exchange rate data available"):
        await mcp.call_tool("get_rates", {"date": "2024-04-06"})
