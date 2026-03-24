# TCMB Extension for Pi-Agent

Adds TCMB exchange rate tools to [Pi-Agent](https://github.com/badlogic/pi-mono/tree/main/packages/coding-agent).

## Prerequisites

```bash
pip install tcmb-mcp
```

Ensure `tcmb-cli` is available on your PATH after installation.

## Installation

Copy the extension file to your Pi-Agent extensions directory:

```bash
# Global
cp tcmb.ts ~/.pi/agent/extensions/

# Or project-local
cp tcmb.ts .pi/extensions/
```

Or load directly:

```bash
pi -e ./contrib/pi-agent/tcmb.ts
```

## Tools

| Tool | Description |
|------|-------------|
| `tcmb_list_currencies` | List all currencies published by TCMB |
| `tcmb_get_rates` | Fetch exchange rates (today or historical) |
| `tcmb_convert` | Convert between currencies using TCMB rates |

## Usage Examples

Once loaded, ask Pi-Agent:

- "What's the current USD/TRY rate?"
- "Convert 500 EUR to GBP"
- "List all available currencies from TCMB"
- "Show me the exchange rates from 2024-01-15"
