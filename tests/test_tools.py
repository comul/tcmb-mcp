import httpx
import respx

from conftest import SAMPLE_XML
from tcmb_mcp.server import mcp

TCMB_TODAY_URL = "https://www.tcmb.gov.tr/kurlar/today.xml"


@respx.mock
async def test_list_currencies():
    respx.get(TCMB_TODAY_URL).mock(return_value=httpx.Response(200, text=SAMPLE_XML))
    content, structured = await mcp.call_tool("list_currencies", {})
    data = structured["result"]
    assert len(data) == 3
    assert data[0]["code"] == "USD"
    assert data[0]["name"] == "ABD DOLARI"
    assert data[0]["currency_name"] == "US DOLLAR"
    # Should NOT contain rate fields
    assert "forex_buying" not in data[0]
