# TCMB MCP Server Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build an MCP server that exposes TCMB exchange rate data as tools (`get_rates`, `convert`, `list_currencies`) for AI assistants.

**Architecture:** FastMCP server with async httpx client for fetching TCMB XML data, defusedxml for secure parsing, and Pydantic models for structured responses. Transport is selected at runtime (stdio for local, streamable-http for Docker).

**Tech Stack:** Python 3.11+, FastMCP (mcp>=1.22), httpx, defusedxml, Pydantic v2, pytest + respx

**Spec:** GitLab wiki `https://gitlab.com/tools2981243/tcmb-mcp/-/wikis/Spec`

---

## File Structure

```
tcmb-mcp/
├── pyproject.toml              # Project metadata, dependencies, entry point
├── CLAUDE.md                   # AI assistant instructions for this repo
├── README.md                   # Project overview and usage instructions
├── Dockerfile                  # HTTP deployment container
├── .gitignore                  # Python gitignore
├── src/
│   └── tcmb_mcp/
│       ├── __init__.py         # Package version
│       ├── __main__.py         # Entry point: parse args, run server
│       ├── server.py           # FastMCP instance + 3 tool definitions
│       ├── tcmb_client.py      # Async HTTP fetch + XML parsing
│       └── models.py           # Pydantic models: CurrencyRate, RatesResponse, ConversionResult
└── tests/
    ├── conftest.py             # Shared fixtures (sample XML, httpx mock setup)
    ├── test_models.py          # Pydantic model validation tests
    ├── test_tcmb_client.py     # Client unit tests (XML parsing, HTTP errors)
    └── test_tools.py           # Tool handler tests (conversion logic, filtering)
```

**Decomposition rationale:**
- `models.py` is standalone — no imports from other project modules. Build first.
- `tcmb_client.py` depends only on `models.py`. Build second.
- `server.py` depends on both `tcmb_client.py` and `models.py`. Build third.
- `__main__.py` is a thin wrapper over `server.py`. Build last.

---

## Task 1: Project Scaffolding

**Files:**
- Create: `pyproject.toml`
- Create: `.gitignore`
- Create: `CLAUDE.md`
- Create: `src/tcmb_mcp/__init__.py`

- [ ] **Step 1: Create `.gitignore`**

```gitignore
__pycache__/
*.py[cod]
*.egg-info/
dist/
build/
.venv/
.eggs/
*.egg
.pytest_cache/
.ruff_cache/
```

- [ ] **Step 2: Create `pyproject.toml`**

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "tcmb-mcp"
version = "0.1.0"
description = "MCP server for TCMB exchange rate data"
requires-python = ">=3.11"
dependencies = [
    "mcp[cli]>=1.22",
    "httpx>=0.27",
    "defusedxml>=0.7",
    "pydantic>=2.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0",
    "pytest-asyncio>=0.24",
    "respx>=0.22",
    "ruff>=0.9",
]

[tool.pytest.ini_options]
asyncio_mode = "auto"
testpaths = ["tests"]

[tool.ruff]
target-version = "py311"
line-length = 100

[tool.hatch.build.targets.wheel]
packages = ["src/tcmb_mcp"]
```

- [ ] **Step 3: Create `src/tcmb_mcp/__init__.py`**

```python
"""TCMB MCP Server — exchange rate data for AI assistants."""

__version__ = "0.1.0"
```

- [ ] **Step 4: Create `CLAUDE.md`**

```markdown
# TCMB MCP Server

## Quick Reference

- **Run:** `python -m tcmb_mcp`
- **Test:** `pytest`
- **Lint:** `ruff check src/ tests/`
- **Format:** `ruff format src/ tests/`

## Architecture

- `src/tcmb_mcp/models.py` — Pydantic response models
- `src/tcmb_mcp/tcmb_client.py` — Async HTTP client + XML parsing
- `src/tcmb_mcp/server.py` — FastMCP tool definitions
- `src/tcmb_mcp/__main__.py` — CLI entry point

## Conventions

- All HTTP done via async httpx
- XML parsed with defusedxml (not stdlib xml.etree)
- Snake case for all response fields
- TDD: write failing test first, then implement
```

- [ ] **Step 5: Install project in dev mode**

Run: `pip install -e ".[dev]"`
Expected: Successful installation with all dependencies

- [ ] **Step 6: Commit**

```bash
git add .gitignore pyproject.toml CLAUDE.md src/tcmb_mcp/__init__.py
git commit -m "chore: project scaffolding with pyproject.toml and dependencies"
```

---

## Task 2: Pydantic Models

**Files:**
- Create: `src/tcmb_mcp/models.py`
- Create: `tests/conftest.py`

- [ ] **Step 1: Create `tests/conftest.py` with XML fixture**

This fixture is reused across all test files.

```python
import pytest

SAMPLE_XML = """\
<?xml version="1.0" encoding="UTF-8"?>
<Tarih_Date Tarih="02.04.2024" Date="04/02/2024" Bulten_No="2024/67">
    <Currency CrossOrder="0" Kod="USD" CurrencyCode="USD">
        <Unit>1</Unit>
        <Isim>ABD DOLARI</Isim>
        <CurrencyName>US DOLLAR</CurrencyName>
        <ForexBuying>32.1234</ForexBuying>
        <ForexSelling>32.5678</ForexSelling>
        <BanknoteBuying>32.1000</BanknoteBuying>
        <BanknoteSelling>32.6000</BanknoteSelling>
        <CrossRateUSD/>
        <CrossRateOther/>
    </Currency>
    <Currency CrossOrder="1" Kod="EUR" CurrencyCode="EUR">
        <Unit>1</Unit>
        <Isim>EURO</Isim>
        <CurrencyName>EURO</CurrencyName>
        <ForexBuying>34.5678</ForexBuying>
        <ForexSelling>35.0123</ForexSelling>
        <BanknoteBuying>34.5000</BanknoteBuying>
        <BanknoteSelling>35.1000</BanknoteSelling>
        <CrossRateUSD>1.0898</CrossRateUSD>
        <CrossRateOther/>
    </Currency>
    <Currency CrossOrder="9" Kod="GBP" CurrencyCode="GBP">
        <Unit>1</Unit>
        <Isim>INGILIZ STERLINI</Isim>
        <CurrencyName>POUND STERLING</CurrencyName>
        <ForexBuying>40.1234</ForexBuying>
        <ForexSelling>40.5678</ForexSelling>
        <BanknoteBuying>40.0000</BanknoteBuying>
        <BanknoteSelling>40.7000</BanknoteSelling>
        <CrossRateUSD>1.2625</CrossRateUSD>
        <CrossRateOther/>
    </Currency>
</Tarih_Date>
"""


@pytest.fixture
def sample_xml() -> str:
    return SAMPLE_XML
```

- [ ] **Step 2: Create `src/tcmb_mcp/models.py`**

```python
from pydantic import BaseModel, Field


class CurrencyRate(BaseModel):
    code: str
    name: str
    currency_name: str
    unit: int
    forex_buying: float | None = None
    forex_selling: float | None = None
    banknote_buying: float | None = None
    banknote_selling: float | None = None
    cross_rate_usd: float | None = None


class RatesResponse(BaseModel):
    date: str
    bulletin_no: str
    rates: list[CurrencyRate]


class ConversionResult(BaseModel):
    amount: float
    from_currency: str = Field(serialization_alias="from")
    to_currency: str = Field(serialization_alias="to")
    result: float
    rate: float
    date: str
```

- [ ] **Step 3: Write model validation tests**

Create `tests/test_models.py`:

```python
from tcmb_mcp.models import CurrencyRate, RatesResponse, ConversionResult


def test_currency_rate_with_all_fields():
    rate = CurrencyRate(
        code="USD",
        name="ABD DOLARI",
        currency_name="US DOLLAR",
        unit=1,
        forex_buying=32.1234,
        forex_selling=32.5678,
        banknote_buying=32.1000,
        banknote_selling=32.6000,
        cross_rate_usd=None,
    )
    assert rate.code == "USD"
    assert rate.forex_selling == 32.5678


def test_currency_rate_with_null_fields():
    rate = CurrencyRate(
        code="USD",
        name="ABD DOLARI",
        currency_name="US DOLLAR",
        unit=1,
    )
    assert rate.forex_buying is None
    assert rate.cross_rate_usd is None


def test_rates_response():
    resp = RatesResponse(
        date="2024-04-02",
        bulletin_no="2024/67",
        rates=[
            CurrencyRate(
                code="USD",
                name="ABD DOLARI",
                currency_name="US DOLLAR",
                unit=1,
                forex_selling=32.5678,
            )
        ],
    )
    assert len(resp.rates) == 1
    assert resp.bulletin_no == "2024/67"


def test_conversion_result():
    result = ConversionResult(
        amount=100.0,
        from_currency="USD",
        to_currency="TRY",
        result=3256.78,
        rate=32.5678,
        date="2024-04-02",
    )
    assert result.result == 3256.78
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_models.py -v`
Expected: 4 tests PASS

- [ ] **Step 5: Commit**

```bash
git add src/tcmb_mcp/models.py tests/conftest.py tests/test_models.py
git commit -m "feat: add Pydantic models for API responses"
```

---

## Task 3: TCMB Client — XML Parsing

**Files:**
- Create: `src/tcmb_mcp/tcmb_client.py`
- Create: `tests/test_tcmb_client.py`

- [ ] **Step 1: Write failing test for XML parsing**

Create `tests/test_tcmb_client.py`:

```python
from tcmb_mcp.tcmb_client import parse_rates_xml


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
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_tcmb_client.py -v`
Expected: FAIL — `cannot import name 'parse_rates_xml'`

- [ ] **Step 3: Implement `parse_rates_xml` in `tcmb_client.py`**

```python
from defusedxml.ElementTree import fromstring

from tcmb_mcp.models import CurrencyRate, RatesResponse

TCMB_BASE_URL = "https://www.tcmb.gov.tr/kurlar"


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
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_tcmb_client.py -v`
Expected: 3 tests PASS

- [ ] **Step 5: Commit**

```bash
git add src/tcmb_mcp/tcmb_client.py tests/test_tcmb_client.py
git commit -m "feat: XML parsing for TCMB exchange rate responses"
```

---

## Task 4: TCMB Client — Async HTTP Fetching

**Files:**
- Modify: `src/tcmb_mcp/tcmb_client.py`
- Modify: `tests/test_tcmb_client.py`

- [ ] **Step 1: Write failing tests for async fetch functions**

Append to `tests/test_tcmb_client.py`:

```python
import httpx
import pytest
import respx

from tcmb_mcp.tcmb_client import fetch_rates, TCMBError

TCMB_TODAY_URL = "https://www.tcmb.gov.tr/kurlar/today.xml"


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
async def test_fetch_rates_server_error(sample_xml):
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
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_tcmb_client.py -v -k "fetch"`
Expected: FAIL — `cannot import name 'fetch_rates'`

- [ ] **Step 3: Implement `fetch_rates` and `TCMBError`**

Add to top of `src/tcmb_mcp/tcmb_client.py`:

```python
import httpx
from defusedxml.ElementTree import fromstring

from tcmb_mcp.models import CurrencyRate, RatesResponse

TCMB_BASE_URL = "https://www.tcmb.gov.tr/kurlar"


class TCMBError(Exception):
    """Raised when TCMB data cannot be fetched or parsed."""
```

Add `fetch_rates` function after `parse_rates_xml`:

```python
def _build_url(date: str | None) -> str:
    """Build TCMB URL for today or a specific date."""
    if date is None:
        return f"{TCMB_BASE_URL}/today.xml"
    # date is "YYYY-MM-DD" → need "YYYYMM/DDMMYYYY.xml"
    year, month, day = date.split("-")
    return f"{TCMB_BASE_URL}/{year}{month}/{day}{month}{year}.xml"


def _validate_date(date: str) -> None:
    """Validate date format is YYYY-MM-DD."""
    import re
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", date):
        raise TCMBError("Invalid date format. Use YYYY-MM-DD.")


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
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_tcmb_client.py -v`
Expected: 10 tests PASS (3 parse + 7 fetch)

- [ ] **Step 5: Commit**

```bash
git add src/tcmb_mcp/tcmb_client.py tests/test_tcmb_client.py
git commit -m "feat: async HTTP fetching with error handling for TCMB API"
```

---

## Task 5: MCP Tool — `list_currencies`

**Files:**
- Create: `src/tcmb_mcp/server.py`
- Create: `tests/test_tools.py`

- [ ] **Step 1: Write failing test**

Create `tests/test_tools.py`:

```python
import httpx
import respx

from conftest import SAMPLE_XML
from tcmb_mcp.server import mcp

TCMB_TODAY_URL = "https://www.tcmb.gov.tr/kurlar/today.xml"


@respx.mock
async def test_list_currencies():
    respx.get(TCMB_TODAY_URL).mock(return_value=httpx.Response(200, text=SAMPLE_XML))
    result = await mcp.call_tool("list_currencies", {})
    # FastMCP returns list of content blocks; first block has text
    import json
    data = json.loads(result[0].text)
    assert len(data) == 3
    assert data[0]["code"] == "USD"
    assert data[0]["name"] == "ABD DOLARI"
    assert data[0]["currency_name"] == "US DOLLAR"
    # Should NOT contain rate fields
    assert "forex_buying" not in data[0]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_tools.py::test_list_currencies -v`
Expected: FAIL — `cannot import name 'mcp' from 'tcmb_mcp.server'`

- [ ] **Step 3: Implement `server.py` with `list_currencies`**

```python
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
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_tools.py::test_list_currencies -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/tcmb_mcp/server.py tests/test_tools.py
git commit -m "feat: add list_currencies MCP tool"
```

---

## Task 6: MCP Tool — `get_rates`

**Files:**
- Modify: `src/tcmb_mcp/server.py`
- Modify: `tests/test_tools.py`

- [ ] **Step 1: Write failing tests**

Append to `tests/test_tools.py`:

```python
@respx.mock
async def test_get_rates_today():
    respx.get(TCMB_TODAY_URL).mock(return_value=httpx.Response(200, text=SAMPLE_XML))
    result = await mcp.call_tool("get_rates", {})
    import json
    data = json.loads(result[0].text)
    assert data["date"] == "2024-04-02"
    assert data["bulletin_no"] == "2024/67"
    assert len(data["rates"]) == 3


@respx.mock
async def test_get_rates_with_currency_filter():
    respx.get(TCMB_TODAY_URL).mock(return_value=httpx.Response(200, text=SAMPLE_XML))
    result = await mcp.call_tool("get_rates", {"currencies": ["USD", "EUR"]})
    import json
    data = json.loads(result[0].text)
    assert len(data["rates"]) == 2
    codes = [r["code"] for r in data["rates"]]
    assert codes == ["USD", "EUR"]


@respx.mock
async def test_get_rates_historical():
    url = "https://www.tcmb.gov.tr/kurlar/202404/02042024.xml"
    respx.get(url).mock(return_value=httpx.Response(200, text=SAMPLE_XML))
    result = await mcp.call_tool("get_rates", {"date": "2024-04-02"})
    import json
    data = json.loads(result[0].text)
    assert data["date"] == "2024-04-02"


@respx.mock
async def test_get_rates_invalid_currency():
    respx.get(TCMB_TODAY_URL).mock(return_value=httpx.Response(200, text=SAMPLE_XML))
    result = await mcp.call_tool("get_rates", {"currencies": ["XYZ"]})
    assert result[0].is_error or "Unknown currency code" in result[0].text


@respx.mock
async def test_get_rates_404():
    url = "https://www.tcmb.gov.tr/kurlar/202404/06042024.xml"
    respx.get(url).mock(return_value=httpx.Response(404))
    result = await mcp.call_tool("get_rates", {"date": "2024-04-06"})
    assert "No exchange rate data available" in result[0].text
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_tools.py -v -k "get_rates"`
Expected: FAIL — no tool named `get_rates`

- [ ] **Step 3: Implement `get_rates` tool**

Add to `src/tcmb_mcp/server.py`:

```python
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
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_tools.py -v -k "get_rates"`
Expected: 5 tests PASS

- [ ] **Step 5: Commit**

```bash
git add src/tcmb_mcp/server.py tests/test_tools.py
git commit -m "feat: add get_rates MCP tool with date and currency filtering"
```

---

## Task 7: MCP Tool — `convert`

**Files:**
- Modify: `src/tcmb_mcp/server.py`
- Modify: `tests/test_tools.py`

- [ ] **Step 1: Write failing tests**

Append to `tests/test_tools.py`:

```python
@respx.mock
async def test_convert_try_to_usd():
    """100 TRY → USD using forex_selling rate."""
    respx.get(TCMB_TODAY_URL).mock(return_value=httpx.Response(200, text=SAMPLE_XML))
    result = await mcp.call_tool(
        "convert", {"amount": 100, "from_currency": "TRY", "to_currency": "USD"}
    )
    import json
    data = json.loads(result[0].text)
    # 100 TRY / 32.5678 (USD forex_selling) ≈ 3.0705
    assert abs(data["result"] - 100 / 32.5678) < 0.01
    # Output uses spec field names "from" and "to" via serialization aliases
    assert data["from"] == "TRY"
    assert data["to"] == "USD"


@respx.mock
async def test_convert_usd_to_try():
    """100 USD → TRY using forex_selling rate."""
    respx.get(TCMB_TODAY_URL).mock(return_value=httpx.Response(200, text=SAMPLE_XML))
    result = await mcp.call_tool(
        "convert", {"amount": 100, "from_currency": "USD", "to_currency": "TRY"}
    )
    import json
    data = json.loads(result[0].text)
    # 100 * 32.5678 = 3256.78
    assert abs(data["result"] - 3256.78) < 0.01


@respx.mock
async def test_convert_usd_to_eur():
    """Cross-rate conversion: USD → TRY → EUR."""
    respx.get(TCMB_TODAY_URL).mock(return_value=httpx.Response(200, text=SAMPLE_XML))
    result = await mcp.call_tool(
        "convert", {"amount": 100, "from_currency": "USD", "to_currency": "EUR"}
    )
    import json
    data = json.loads(result[0].text)
    # 100 USD * 32.5678 TRY/USD / 35.0123 TRY/EUR ≈ 93.02
    expected = 100 * 32.5678 / 35.0123
    assert abs(data["result"] - expected) < 0.01


@respx.mock
async def test_convert_invalid_currency():
    respx.get(TCMB_TODAY_URL).mock(return_value=httpx.Response(200, text=SAMPLE_XML))
    result = await mcp.call_tool(
        "convert", {"amount": 100, "from_currency": "XYZ", "to_currency": "TRY"}
    )
    assert "Unknown currency code" in result[0].text
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_tools.py -v -k "convert"`
Expected: FAIL — no tool named `convert`

- [ ] **Step 3: Implement `convert` tool**

Add to `src/tcmb_mcp/server.py`:

```python
from tcmb_mcp.models import ConversionResult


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
```

**Note on `from`/`to` naming:** The spec uses `from` and `to`, but `from` is a Python keyword. Python parameters use `from_currency`/`to_currency`. The `ConversionResult` model uses `Field(serialization_alias="from")` and `Field(serialization_alias="to")` so the JSON output matches the spec's field names. `model_dump(by_alias=True)` activates the aliases.

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_tools.py -v -k "convert"`
Expected: 4 tests PASS

- [ ] **Step 5: Run full test suite**

Run: `pytest -v`
Expected: All tests PASS

- [ ] **Step 6: Commit**

```bash
git add src/tcmb_mcp/server.py tests/test_tools.py
git commit -m "feat: add convert MCP tool with cross-rate support"
```

---

## Task 8: Entry Point & Transport

**Files:**
- Create: `src/tcmb_mcp/__main__.py`

- [ ] **Step 1: Create `__main__.py`**

```python
"""Entry point for tcmb-mcp server."""

from tcmb_mcp.server import mcp

mcp.run()
```

FastMCP's `run()` handles CLI argument parsing for `--transport`, `--host`, `--port` automatically.

- [ ] **Step 2: Verify stdio startup**

Run: `echo '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"test","version":"0.1"}}}' | timeout 5 python -m tcmb_mcp 2>/dev/null | head -1`

Expected: A JSON-RPC response with `"result"` containing server info (or at minimum, no crash).

- [ ] **Step 3: Commit**

```bash
git add src/tcmb_mcp/__main__.py
git commit -m "feat: add __main__.py entry point with transport support"
```

---

## Task 9: README.md

**Files:**
- Create: `README.md`

- [ ] **Step 1: Create `README.md`**

```markdown
# TCMB MCP Server

An MCP (Model Context Protocol) server that exposes Turkey's Central Bank (TCMB) exchange rate data as tools for AI assistants.

## Features

- **get_rates** — Fetch exchange rates for today or any historical date (since 1996)
- **convert** — Convert between currencies using current TCMB rates
- **list_currencies** — Discover available currency codes

## Installation

```bash
pip install -e .
```

## Usage

### Claude Desktop / Claude Code (stdio)

```bash
python -m tcmb_mcp
```

Add to your MCP config:

```json
{
  "mcpServers": {
    "tcmb": {
      "command": "python",
      "args": ["-m", "tcmb_mcp"]
    }
  }
}
```

### HTTP Transport (Docker)

```bash
docker build -t tcmb-mcp .
docker run -p 8080:8080 tcmb-mcp
```

## Development

```bash
pip install -e ".[dev]"
pytest
ruff check src/ tests/
```
```

- [ ] **Step 2: Commit**

```bash
git add README.md
git commit -m "docs: add README with installation and usage instructions"
```

---

## Task 10: Dockerfile

**Files:**
- Create: `Dockerfile`

- [ ] **Step 1: Create `Dockerfile`**

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml .
COPY src/ src/

RUN pip install --no-cache-dir .

CMD ["python", "-m", "tcmb_mcp", "--transport", "streamable-http", "--host", "0.0.0.0", "--port", "8080"]
```

- [ ] **Step 2: Verify Docker build**

Run: `docker build -t tcmb-mcp .`
Expected: Successful build

- [ ] **Step 3: Commit**

```bash
git add Dockerfile
git commit -m "chore: add Dockerfile for HTTP deployment"
```

---

## Task 11: Lint & Final Verification

**Files:**
- Potentially modify any file with lint issues

- [ ] **Step 1: Run ruff linter**

Run: `ruff check src/ tests/`
Expected: No errors (or fix any that appear)

- [ ] **Step 2: Run ruff formatter**

Run: `ruff format --check src/ tests/`
Expected: No formatting changes needed (or run `ruff format src/ tests/` to fix)

- [ ] **Step 3: Run full test suite**

Run: `pytest -v`
Expected: All tests PASS

- [ ] **Step 4: Commit any fixes**

```bash
git add -A
git commit -m "chore: fix lint and formatting issues"
```

(Skip if no changes needed.)
