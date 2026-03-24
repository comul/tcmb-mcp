# SDK Entegrasyonları

TCMB MCP sunucusunu popüler AI ajan SDK'ları ile kullanmak için kod örnekleri.

Tüm örnekler **stdio** transport kullanır. Uzak sunucu dağıtımı için streamable-http URL'si ile değiştirin.

[English](integrations.md)

---

## OpenAI Agents SDK

```python
from agents.mcp import MCPServerStdio

async with MCPServerStdio(command="python", args=["-m", "tcmb_mcp"]) as server:
    tools = server.list_tools()
```

[Dokümantasyon: OpenAI Agents SDK — MCP](https://openai.github.io/openai-agents-python/mcp/)

---

## LangChain

```python
from langchain_mcp_adapters.client import MultiServerMCPClient

async with MultiServerMCPClient(
    {"tcmb": {"command": "python", "args": ["-m", "tcmb_mcp"], "transport": "stdio"}}
) as client:
    tools = client.get_tools()
```

[Dokümantasyon: LangChain MCP Adapters](https://github.com/langchain-ai/langchain-mcp-adapters)

---

## Google ADK

```python
from google.adk.tools.mcp_tool import MCPToolset, StdioServerParameters

tools, cleanup = await MCPToolset.from_server(
    server_params=StdioServerParameters(command="python", args=["-m", "tcmb_mcp"])
)
```

[Dokümantasyon: Google ADK — MCP Tools](https://google.github.io/adk-docs/tools/mcp-tools/)

---

## Bağımsız CLI

MCP desteği olmayan ajanlar için `tcmb-cli`'yi doğrudan kullanın:

```bash
tcmb-cli list-currencies
tcmb-cli get-rates --date 2024-04-02 --currencies USD,EUR
tcmb-cli convert --amount 100 --from USD --to EUR
```

Çıktı JSON formatındadır. `pip install tcmb-mcp` ile kurun.
