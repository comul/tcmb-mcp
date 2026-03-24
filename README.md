# TCMB MCP Server

[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/downloads/)
[![MCP](https://img.shields.io/badge/MCP-compatible-green.svg)](https://modelcontextprotocol.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![GitLab](https://img.shields.io/badge/GitLab-source-orange.svg)](https://gitlab.com/tools2981243/tcmb-mcp)

> **Note:** This project is hosted on [GitLab](https://gitlab.com/tools2981243/tcmb-mcp). The GitHub repository is a read-only mirror. Please open issues and merge requests on GitLab.

Give your AI assistant real-time access to **Turkey's Central Bank (TCMB) exchange rates** — today's rates, historical data going back to 1996, and instant currency conversion.

Built on the [Model Context Protocol (MCP)](https://modelcontextprotocol.io), this server works with Claude Desktop, Claude Code, and any MCP-compatible client.

[Türkçe](README.tr.md)

---

## What Can It Do?

Ask your AI assistant things like:

> "Bugünkü dolar kuru ne?"
> "100 USD kaç EUR eder?"
> "2024-01-15 tarihindeki kurları göster"
> "Son iş gününde hangi para birimleri listeleniyor?"

The assistant calls the appropriate TCMB tool behind the scenes and gives you the answer.

---

## Tools

### `get_rates`

Fetch exchange rates for a given date or today.

**Parameters:**

| Param | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `date` | string | no | today | Date in `YYYY-MM-DD` format |
| `currencies` | string[] | no | all | Filter by currency codes |

**Example — today's USD and EUR rates:**

```json
// Input
{ "date": null, "currencies": ["USD", "EUR"] }

// Output
{
  "date": "2024-04-02",
  "bulletin_no": "2024/67",
  "rates": [
    {
      "code": "USD",
      "name": "ABD DOLARI",
      "currency_name": "US DOLLAR",
      "unit": 1,
      "forex_buying": 32.1234,
      "forex_selling": 32.5678,
      "banknote_buying": 32.1000,
      "banknote_selling": 32.6000,
      "cross_rate_usd": null
    },
    {
      "code": "EUR",
      "name": "EURO",
      "currency_name": "EURO",
      "unit": 1,
      "forex_buying": 34.5678,
      "forex_selling": 35.0123,
      "banknote_buying": 34.5000,
      "banknote_selling": 35.1000,
      "cross_rate_usd": 1.0898
    }
  ]
}
```

### `convert`

Convert an amount between two currencies using TCMB rates.

All conversions go through TRY as the base currency (cross-rate). Uses `forex_selling` rate by convention.

**Parameters:**

| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `amount` | number | yes | Amount to convert |
| `from_currency` | string | yes | Source currency code (e.g. `USD`, `TRY`) |
| `to_currency` | string | yes | Target currency code |
| `date` | string | no | Date for rates (default: today) |

**Example — 1000 USD to EUR:**

```json
// Input
{ "amount": 1000, "from_currency": "USD", "to_currency": "EUR" }

// Output
{
  "amount": 1000.0,
  "from": "USD",
  "to": "EUR",
  "result": 930.21,
  "rate": 0.930214,
  "date": "2024-04-02"
}
```

### `list_currencies`

List all currencies currently published by TCMB. No parameters needed.

Useful for discovering valid currency codes before calling other tools. Typically ~20-24 currencies are listed.

**Example output:**

```json
[
  { "code": "USD", "name": "ABD DOLARI", "currency_name": "US DOLLAR" },
  { "code": "EUR", "name": "EURO", "currency_name": "EURO" },
  { "code": "GBP", "name": "INGILIZ STERLINI", "currency_name": "POUND STERLING" }
]
```

---

## Installation

```bash
pip install -e .
```

Requires Python 3.11+.

## Configuration

### Claude Desktop

Add to your `claude_desktop_config.json`:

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

### Claude Code

```bash
claude mcp add tcmb -- python -m tcmb_mcp
```

### Cursor

Add to `~/.cursor/mcp.json`:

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

### Windsurf

Add to `~/.codeium/windsurf/mcp_config.json`:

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

### VS Code (GitHub Copilot)

Add to `.vscode/mcp.json` in your workspace:

```json
{
  "servers": {
    "tcmb": {
      "type": "stdio",
      "command": "python",
      "args": ["-m", "tcmb_mcp"]
    }
  }
}
```

### Cline

Add to `.cline/mcp_settings.json`:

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

### Continue.dev

Add to `~/.continue/config.yaml`:

```yaml
mcpServers:
  - name: tcmb
    command: python
    args: ["-m", "tcmb_mcp"]
```

### Pi-Agent

Pi-Agent doesn't support MCP natively. Use the provided extension:

```bash
cp contrib/pi-agent/tcmb.ts ~/.pi/agent/extensions/
```

See [`contrib/pi-agent/README.md`](contrib/pi-agent/README.md) for details.

### Standalone CLI

For agents without MCP support, use `tcmb-cli`:

```bash
tcmb-cli list-currencies
tcmb-cli get-rates --date 2024-04-02 --currencies USD,EUR
tcmb-cli convert --amount 100 --from USD --to EUR
```

### SDK Integrations

For OpenAI Agents SDK, LangChain, and Google ADK examples, see [`docs/integrations.md`](docs/integrations.md).

### HTTP Transport (Docker)

For remote deployment:

```bash
docker build -t tcmb-mcp .
docker run -p 8080:8080 tcmb-mcp
```

Or without Docker:

```bash
python -m tcmb_mcp --transport streamable-http --host 0.0.0.0 --port 8080
```

---

## How It Works

### Data Source

All data comes directly from TCMB's public XML feeds:

| Endpoint | URL | Notes |
|----------|-----|-------|
| Today's rates | `https://www.tcmb.gov.tr/kurlar/today.xml` | Latest published rates |
| Historical rates | `https://www.tcmb.gov.tr/kurlar/{YYYYMM}/{DDMMYYYY}.xml` | Available since 1996-01-02 |

### Important Behaviors

- **Business days only** — TCMB publishes rates on weekdays (excluding Turkish public holidays). Weekend requests to `today.xml` return Friday's data. Historical requests for non-business days return a 404.
- **No silent fallback** — If a requested date has no data, you get a clear error message. The AI assistant can then decide to try a different date.
- **No caching** — Every request fetches fresh data from TCMB. Responses are small (~5KB) so this keeps things simple and accurate.

### Error Handling

| Scenario | Response |
|----------|----------|
| Non-business day (404) | `"No exchange rate data available for {date}. TCMB only publishes rates on business days."` |
| TCMB server error / network issue | `"Failed to fetch data from TCMB: {details}"` |
| Unknown currency code | `"Unknown currency code: {code}"` |
| Invalid date format | `"Invalid date format. Use YYYY-MM-DD."` |

---

## Development

```bash
# Install with dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Lint & format
ruff check src/ tests/
ruff format src/ tests/
```

### Tech Stack

- **[FastMCP](https://gofastmcp.com)** — MCP server framework
- **httpx** — Async HTTP client
- **defusedxml** — Secure XML parsing (prevents XXE attacks)
- **Pydantic v2** — Response models and validation
- **pytest + respx** — Testing with mocked HTTP

---

## License

MIT
