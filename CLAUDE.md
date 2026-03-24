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
