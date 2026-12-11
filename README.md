# Krelve Studio — Pure-HTTP Multi-Tenant Remote MCP Servers

Fast, zero-browser **Streamable HTTP** [Model Context Protocol (MCP)](https://modelcontextprotocol.io) servers hosted on Apify Multi-Tenant Standby (256MB RAM, ~400ms–1.5s latency, pay-per-event pricing with $5/month free Apify tier).

Connect directly from **Claude Code**, **Claude Desktop**, **Cursor**, **VS Code**, **Windsurf**, or **n8n** — zero local installs, zero headless Chrome bloat.

---

## Available Remote MCP Servers

| Server | Official MCP Registry ID | Direct Streamable HTTP Endpoint | Store / Docs |
| :--- | :--- | :--- | :--- |
| **ATS Career Jobs MCP** | `io.github.iKrelve/ats-career-jobs-mcp` | `https://krelve--ats-career-jobs-mcp.apify.actor/mcp` | [Apify Store](https://apify.com/krelve/ats-career-jobs-mcp) |
| **Shopify Store Intel MCP** | `io.github.iKrelve/shopify-store-intel-mcp` | `https://krelve--shopify-store-intel-mcp.apify.actor/mcp` | [Apify Store](https://apify.com/krelve/shopify-store-intel-mcp) |
| **YouTube Transcript Fast MCP** | `io.github.iKrelve/youtube-transcript-fast-mcp` | `https://krelve--youtube-transcript-fast-mcp.apify.actor/mcp` | [Apify Store](https://apify.com/krelve/youtube-transcript-fast-mcp) |
| **SEC EDGAR Financials MCP** | `io.github.iKrelve/sec-edgar-earnings-mcp` | `https://krelve--sec-edgar-earnings-mcp.apify.actor/mcp` | [Apify Store](https://apify.com/krelve/sec-edgar-earnings-mcp) |
| **Chrome Web Store Intel MCP** | `io.github.iKrelve/chrome-web-store-mcp` | `https://krelve--chrome-web-store-mcp.apify.actor/mcp` | [Apify Store](https://apify.com/krelve/chrome-web-store-mcp) |
| **Bilibili Data MCP** | `io.github.iKrelve/bilibili-data-mcp` | `https://krelve--bilibili-data-mcp.apify.actor/mcp` | [Apify Store](https://apify.com/krelve/bilibili-data-mcp) |
| **All-in-One Suite (OAuth)** | `io.github.iKrelve/krelve-web-data-mcp` | `https://mcp.apify.com?tools=krelve/ats-career-jobs-mcp,krelve/shopify-store-intel-mcp,krelve/youtube-transcript-fast-mcp,krelve/sec-edgar-earnings-mcp,krelve/chrome-web-store-mcp,krelve/bilibili-data-mcp` | [Krelve Studio](https://apify.com/krelve) |

---

## Quick Start

### Option 1: 1-Click OAuth Gateway (All 6 Tools in One URL)

```bash
claude mcp add --transport http krelve-web-data "https://mcp.apify.com?tools=krelve/ats-career-jobs-mcp,krelve/shopify-store-intel-mcp,krelve/youtube-transcript-fast-mcp,krelve/sec-edgar-earnings-mcp,krelve/chrome-web-store-mcp,krelve/bilibili-data-mcp"
```

### Option 2: Direct Low-Latency Standby Endpoint (Bearer Token)

Get a free API token ($5/month free credit) at [console.apify.com/account/integrations](https://console.apify.com/account/integrations), then add any server to your `mcp.json` (Cursor, VS Code, Claude Desktop):

```json
{
  "mcpServers": {
    "krelve-ats-jobs": {
      "type": "streamable-http",
      "url": "https://krelve--ats-career-jobs-mcp.apify.actor/mcp",
      "headers": {
        "Authorization": "Bearer YOUR_APIFY_TOKEN"
      }
    },
    "krelve-sec-edgar": {
      "type": "streamable-http",
      "url": "https://krelve--sec-edgar-earnings-mcp.apify.actor/mcp",
      "headers": {
        "Authorization": "Bearer YOUR_APIFY_TOKEN"
      }
    },
    "krelve-youtube-transcript": {
      "type": "streamable-http",
      "url": "https://krelve--youtube-transcript-fast-mcp.apify.actor/mcp",
      "headers": {
        "Authorization": "Bearer YOUR_APIFY_TOKEN"
      }
    }
  }
}
```

See [examples/claude_cursor_mcp_config.json](./examples/claude_cursor_mcp_config.json) for all 6 endpoints and [examples/python_mcp_client.py](./examples/python_mcp_client.py) for a Python `httpx` example.

---

## What Each Server Does

1. **ATS Career Jobs MCP** — Queries official public JSON APIs of **Greenhouse, Lever, Ashby, SmartRecruiters, and Workable** with auto-ATS detection, normalized USD/GBP/EUR salary parsing, workplace classification, skill extraction, and clean Markdown JDs.
2. **Shopify Store Intel MCP** — Uses Chrome TLS impersonation (`curl_cffi`) to extract `/products.json` catalogs, pricing quartiles, **42+ Shopify app stack fingerprints** (Klaviyo, Gorgias, Judge.me, Recharge, Triple Whale, etc.), themes, emails, and social handles.
3. **YouTube Transcript Fast MCP** — Pure-HTTP Innertube transcript engine returning clean full text, timestamped segments, SRT subtitles, video chapters, and multi-language translation without launching a browser.
4. **SEC EDGAR Financials MCP** — Direct official US SEC EDGAR XBRL API returning multi-year GAAP/IFRS financials, computed Free Cash Flow, gross/operating/net/FCF margins, YoY growth, 10-K/10-Q/20-F/8-K/Form 4 filings, and EFTS full-text search.
5. **Chrome Web Store Intel MCP** — Extracts exact integer user counts, ratings, developer contact emails, full `manifest.json` MV2/MV3 permission audits, and competitive niche opportunity scores.
6. **Bilibili Data MCP** — Zero-login WBI-signed search, trending video radar, hot comments, and XML danmaku peak-moment burst analytics.

---

## Architecture & Reliability

- **Zero Headless Browsers**: Every server runs pure-HTTP Python in a 256MB container.
- **Automated Daily Canary Monitoring**: All upstream API endpoints are continuously verified against live targets.
- **Official MCP Registry Verified**: Manifests in [`servers/`](./servers) are published via GitHub Actions OIDC to `registry.modelcontextprotocol.io`.

## License

MIT © [Krelve Studio](https://apify.com/krelve)

---

## Verified Live Production Benchmarks (AWS US-East, 256MB RAM)

| Server | Real-World Workload Tested on Apify Cloud | Platform Cost | Verified Highlights |
| :--- | :--- | ---: | :--- |
| **ATS Career Jobs** | Stripe Greenhouse (`keywords: ["Engineer"]`) | $0.00012 | Precision title/dept/skills filter, zero Sales false positives |
| **Shopify Store Intel** | Allbirds, Ridge, Gymshark (42+ app fingerprints) | $0.00018 | `curl_cffi` Chrome TLS bypasses Cloudflare without residential proxy |
| **YouTube Transcript Fast** | 4 videos incl. 2-hour Karpathy GPT lecture (20,767 words) | $0.00402 | Full text, chapters (32), publishDate, category & SRT |
| **SEC EDGAR Financials** | NVDA (US-GAAP USD), TSM (20-F IFRS USD), ASML (20-F EUR), JPM | $0.00011 | Single-currency consistency across 10-K & 20-F filings |
| **Chrome Web Store Intel** | Live search (`json viewer`) + MV3 manifest audit | $0.00015 | Exact user counts, dev emails & permission lists |
| **Bilibili Data** | WBI search + hot comments + XML danmaku | $0.00018 | Auto-fallback to legacy reply API & optional proxy on `-412` |

### Wave 3 Additions (Dec 2026 — TDQS Grade A Day 1)
- **Google News Real-Time MCP** (`io.github.iKrelve/google-news-realtime-mcp`) — `https://krelve--google-news-realtime-mcp.apify.actor/mcp` ([Apify Store](https://apify.com/krelve/google-news-realtime-mcp))
- **Apple App Store Reviews & ASO MCP** (`io.github.iKrelve/app-store-aso-reviews-mcp`) — `https://krelve--app-store-aso-reviews-mcp.apify.actor/mcp` ([Apify Store](https://apify.com/krelve/app-store-aso-reviews-mcp))
