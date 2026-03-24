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
