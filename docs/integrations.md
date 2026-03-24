# SDK Integrations

Code snippets for using the TCMB MCP server with popular AI agent SDKs.

All examples use the **stdio** transport. For remote deployment, replace with the streamable-http URL.

[Türkçe](integrations.tr.md)

---

## OpenAI Agents SDK

```python
from agents.mcp import MCPServerStdio

async with MCPServerStdio(command="python", args=["-m", "tcmb_mcp"]) as server:
    tools = server.list_tools()
```

[Docs: OpenAI Agents SDK — MCP](https://openai.github.io/openai-agents-python/mcp/)

---

## LangChain

```python
from langchain_mcp_adapters.client import MultiServerMCPClient

async with MultiServerMCPClient(
    {"tcmb": {"command": "python", "args": ["-m", "tcmb_mcp"], "transport": "stdio"}}
) as client:
    tools = client.get_tools()
```

[Docs: LangChain MCP Adapters](https://github.com/langchain-ai/langchain-mcp-adapters)

---

## Google ADK

```python
from google.adk.tools.mcp_tool import MCPToolset, StdioServerParameters

tools, cleanup = await MCPToolset.from_server(
    server_params=StdioServerParameters(command="python", args=["-m", "tcmb_mcp"])
)
```

[Docs: Google ADK — MCP Tools](https://google.github.io/adk-docs/tools/mcp-tools/)

---

## Standalone CLI

For agents without MCP support, use `tcmb-cli` directly:

```bash
tcmb-cli list-currencies
tcmb-cli get-rates --date 2024-04-02 --currencies USD,EUR
tcmb-cli convert --amount 100 --from USD --to EUR
```

Output is JSON. Install with `pip install tcmb-mcp`.
