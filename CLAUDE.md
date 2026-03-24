# CLAUDE.md

Behavioral guidelines and architectural overview for TCMB MCP Server.

---

## Behavioral Rules

### 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

- State your assumptions explicitly before implementing. If uncertain, ask.
- If multiple interpretations exist, present them — don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

### 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- If you write 200 lines and it could be 50, rewrite it.

### 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- Remove imports/variables/functions that YOUR changes made unused.
- Every changed line should trace directly to the user's request.

### 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"

---

## Project Overview

TCMB MCP Server is an MCP (Model Context Protocol) server that exposes Turkey's Central Bank exchange rate data as tools for AI assistants. It provides three tools: `get_rates`, `convert`, and `list_currencies`.

## Tech Stack

- **Runtime:** Python 3.11+
- **MCP Framework:** FastMCP (`mcp[cli]>=1.22`)
- **HTTP Client:** httpx (async)
- **XML Parsing:** defusedxml
- **Models:** Pydantic v2
- **Testing:** pytest + pytest-asyncio + respx
- **Linting:** ruff

## Quick Reference

```bash
python -m tcmb_mcp                    # Run (stdio)
pytest                                # Test
ruff check src/ tests/                # Lint
ruff format src/ tests/               # Format
```

## Architecture

```
src/tcmb_mcp/
├── models.py          # Pydantic response models
├── tcmb_client.py     # Async HTTP client + XML parsing
├── server.py          # FastMCP tool definitions
└── __main__.py        # CLI entry point
```

**Critical Rules:**

- **defusedxml only** — Never use stdlib `xml.etree.ElementTree`. TCMB XML is external input; use `defusedxml` to prevent XXE attacks.
- **No caching** — TCMB responses are small (~5KB). No SQLite, no in-memory cache. Fetch fresh every time.
- **No holiday calendar** — Don't hardcode Turkish holidays. If TCMB returns 404, report it to the caller. The AI assistant decides what to do.
- **Snake case everywhere** — `forex_buying` not `forexBuying`. Pydantic handles serialization.
- **`forex_selling` for conversions** — Always use `forex_selling` rate for currency conversion.

## Coding Conventions

- All HTTP via async `httpx.AsyncClient`
- Tool handlers are async functions decorated with `@mcp.tool()`
- All tools have annotations: `readOnlyHint=True`, `destructiveHint=False`, `openWorldHint=True`
- Errors raised as `ValueError` (tool level) or `TCMBError` (client level)
- `from`/`to` are Python keywords — use `from_currency`/`to_currency` as params, `Field(serialization_alias=...)` for JSON output

## Testing

- **TDD:** Write failing test first, then implement
- **HTTP mocking:** Use `respx` with `@respx.mock` decorator — never hit live TCMB in tests
- **XML fixtures:** Shared `SAMPLE_XML` in `tests/conftest.py`
- **No integration tests against live TCMB** in CI — endpoint is external and unreliable on weekends

## Commit Strategy

```bash
git commit -m "type: description"
```

Types: `feat`, `fix`, `chore`, `docs`, `test`, `refactor`

One commit per logical change. Never commit if tests fail.

## When Blocked

1. **Missing files/data:** Stop and ask — do NOT guess
2. **Unclear requirements:** Ask user for clarification
3. **External service unavailable:** Use mocks, document assumption
4. **After 10 failed attempts:** Document what was tried, ask user

## Project Status

Issue tracker: https://gitlab.com/tools2981243/tcmb-mcp/-/issues

| Phase | Status |
|-------|--------|
| Scaffolding + Models (#1) | Done |
| TCMB Client (#2) | Open |
| MCP Tools (#3, #4, #5) | Open |
| Packaging & Deployment (#6) | Open |
