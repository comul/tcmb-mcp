# TCMB MCP Server

[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/downloads/)
[![MCP](https://img.shields.io/badge/MCP-compatible-green.svg)](https://modelcontextprotocol.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![GitLab](https://img.shields.io/badge/GitLab-kaynak-orange.svg)](https://gitlab.com/tools2981243/tcmb-mcp)

> **Not:** Bu proje [GitLab](https://gitlab.com/tools2981243/tcmb-mcp) üzerinde barındırılmaktadır. GitHub deposu salt okunur bir yansıdır. Lütfen issue ve merge request'lerinizi GitLab üzerinden açın.

AI asistanınıza **TCMB döviz kurlarına** gerçek zamanlı erişim sağlayın — güncel kurlar, 1996'ya kadar uzanan geçmiş veriler ve anlık döviz çevirisi.

[Model Context Protocol (MCP)](https://modelcontextprotocol.io) üzerine inşa edilmiştir. Claude Desktop, Claude Code ve MCP destekleyen tüm istemcilerle çalışır.

[English](README.md)

---

## Ne Yapabilir?

AI asistanınıza şunları sorabilirsiniz:

> "Bugünkü dolar kuru ne?"
> "100 USD kaç EUR eder?"
> "2024-01-15 tarihindeki kurları göster"
> "Son iş gününde hangi para birimleri listeleniyor?"

Asistan arka planda ilgili TCMB aracını çağırır ve size cevabı verir.

---

## Araçlar

### `get_rates`

Belirli bir tarih veya bugün için döviz kurlarını getirir.

**Parametreler:**

| Param | Tip | Zorunlu | Varsayılan | Açıklama |
|-------|-----|---------|------------|----------|
| `date` | string | hayır | bugün | `YYYY-MM-DD` formatında tarih |
| `currencies` | string[] | hayır | tümü | Döviz kodu filtresi |

**Örnek — bugünkü USD ve EUR kurları:**

```json
// Girdi
{ "date": null, "currencies": ["USD", "EUR"] }

// Çıktı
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

TCMB kurları ile iki döviz arasında çeviri yapar.

Tüm çeviriler TRY üzerinden çapraz kur hesabıyla yapılır. `forex_selling` (döviz satış) kuru kullanılır.

**Parametreler:**

| Param | Tip | Zorunlu | Açıklama |
|-------|-----|---------|----------|
| `amount` | number | evet | Çevrilecek miktar |
| `from_currency` | string | evet | Kaynak döviz kodu (ör. `USD`, `TRY`) |
| `to_currency` | string | evet | Hedef döviz kodu |
| `date` | string | hayır | Kur tarihi (varsayılan: bugün) |

**Örnek — 1000 USD'yi EUR'ya çevir:**

```json
// Girdi
{ "amount": 1000, "from_currency": "USD", "to_currency": "EUR" }

// Çıktı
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

TCMB tarafından yayımlanan tüm döviz birimlerini listeler. Parametre gerektirmez.

Diğer araçları çağırmadan önce geçerli döviz kodlarını keşfetmek için kullanışlıdır. Genellikle 20-24 arası döviz listelenir.

**Örnek çıktı:**

```json
[
  { "code": "USD", "name": "ABD DOLARI", "currency_name": "US DOLLAR" },
  { "code": "EUR", "name": "EURO", "currency_name": "EURO" },
  { "code": "GBP", "name": "INGILIZ STERLINI", "currency_name": "POUND STERLING" }
]
```

---

## Kurulum

```bash
pip install -e .
```

Python 3.11+ gereklidir.

## Yapılandırma

### Claude Desktop

`claude_desktop_config.json` dosyasına ekleyin:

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

`~/.cursor/mcp.json` dosyasına ekleyin:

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

`~/.codeium/windsurf/mcp_config.json` dosyasına ekleyin:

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

Workspace'inizdeki `.vscode/mcp.json` dosyasına ekleyin:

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

`.cline/mcp_settings.json` dosyasına ekleyin:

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

`~/.continue/config.yaml` dosyasına ekleyin:

```yaml
mcpServers:
  - name: tcmb
    command: python
    args: ["-m", "tcmb_mcp"]
```

### Pi-Agent

Pi-Agent MCP'yi doğrudan desteklemez. Sağlanan uzantıyı kullanın:

```bash
cp contrib/pi-agent/tcmb.ts ~/.pi/agent/extensions/
```

Detaylar için [`contrib/pi-agent/README.md`](contrib/pi-agent/README.md) dosyasına bakın.

### Bağımsız CLI

MCP desteği olmayan ajanlar için `tcmb-cli` kullanın:

```bash
tcmb-cli list-currencies
tcmb-cli get-rates --date 2024-04-02 --currencies USD,EUR
tcmb-cli convert --amount 100 --from USD --to EUR
```

### SDK Entegrasyonları

OpenAI Agents SDK, LangChain ve Google ADK örnekleri için [`docs/integrations.tr.md`](docs/integrations.tr.md) dosyasına bakın.

### HTTP Transport (Docker)

Uzak sunucu dağıtımı için:

```bash
docker build -t tcmb-mcp .
docker run -p 8080:8080 tcmb-mcp
```

Docker olmadan:

```bash
python -m tcmb_mcp --transport streamable-http --host 0.0.0.0 --port 8080
```

---

## Nasıl Çalışır?

### Veri Kaynağı

Tüm veriler doğrudan TCMB'nin açık XML akışlarından gelir:

| Uç Nokta | URL | Notlar |
|----------|-----|--------|
| Güncel kurlar | `https://www.tcmb.gov.tr/kurlar/today.xml` | Son yayımlanan kurlar |
| Geçmiş kurlar | `https://www.tcmb.gov.tr/kurlar/{YYYYMM}/{DDMMYYYY}.xml` | 02.01.1996'dan itibaren |

### Önemli Davranışlar

- **Yalnızca iş günleri** — TCMB kurları hafta içi yayımlar (resmi tatiller hariç). Hafta sonu `today.xml` isteği Cuma verisini döner. Geçmiş tarih istekleri iş günü değilse 404 döner.
- **Sessiz geri dönüş yok** — İstenen tarihte veri yoksa net bir hata mesajı alırsınız. AI asistan farklı bir tarih denemeye karar verebilir.
- **Önbellek yok** — Her istek TCMB'den taze veri çeker. Yanıtlar küçük (~5KB) olduğu için bu yaklaşım basit ve doğru sonuç verir.

### Hata Yönetimi

| Senaryo | Yanıt |
|---------|-------|
| İş günü değil (404) | `"No exchange rate data available for {date}. TCMB only publishes rates on business days."` |
| TCMB sunucu hatası / ağ sorunu | `"Failed to fetch data from TCMB: {details}"` |
| Bilinmeyen döviz kodu | `"Unknown currency code: {code}"` |
| Geçersiz tarih formatı | `"Invalid date format. Use YYYY-MM-DD."` |

---

## Geliştirme

```bash
# Dev bağımlılıklarıyla kur
pip install -e ".[dev]"

# Testleri çalıştır
pytest

# Lint ve format
ruff check src/ tests/
ruff format src/ tests/
```

### Teknoloji Yığını

- **[FastMCP](https://gofastmcp.com)** — MCP sunucu framework'ü
- **httpx** — Asenkron HTTP istemcisi
- **defusedxml** — Güvenli XML ayrıştırma (XXE saldırılarını önler)
- **Pydantic v2** — Yanıt modelleri ve doğrulama
- **pytest + respx** — Mock HTTP ile test

---

## Lisans

MIT
