<p align="center">
  <img src="./assets/banner.png" alt="Krelve Studio — 10 Pure-HTTP Apify Actors & 11 Live Streamable HTTP MCP Servers" width="100%" />
</p>

# Krelve Studio — Pure-HTTP Multi-Tenant Remote MCP Servers

[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-ikrelve-krelve-mcp-servers-a85d44df/badge.svg)](https://www.tensorblock.co/mcp/servers/github-ikrelve-krelve-mcp-servers-a85d44df)

Fast, zero-browser **Streamable HTTP** [Model Context Protocol (MCP)](https://modelcontextprotocol.io) servers hosted on Apify Multi-Tenant Standby (256MB RAM, ~400ms–1.5s latency, TDQS Grade-A read-only annotations, pay-per-event pricing with $5/month free Apify tier).

Connect directly from **Claude Code**, **Claude Desktop**, **Cursor**, **VS Code**, **Windsurf**, or **n8n** — zero local installs, zero headless Chrome bloat.

---

## Available Remote MCP Servers (9 Servers · 37 Read-Only Tools)

| Server | Official MCP Registry ID | Direct Streamable HTTP Endpoint | Store / Docs |
| :--- | :--- | :--- | :--- |
| **Douyin 抖音 Data & Live MCP** | `io.github.iKrelve/douyin-data-mcp` | `https://krelve--douyin-data-mcp.apify.actor/mcp` | [Apify Store](https://apify.com/krelve/douyin-data-mcp) |
| **ATS Career Jobs MCP** | `io.github.iKrelve/ats-career-jobs-mcp` | `https://krelve--ats-career-jobs-mcp.apify.actor/mcp` | [Apify Store](https://apify.com/krelve/ats-career-jobs-mcp) |
| **Shopify Store Intel MCP** | `io.github.iKrelve/shopify-store-intel-mcp` | `https://krelve--shopify-store-intel-mcp.apify.actor/mcp` | [Apify Store](https://apify.com/krelve/shopify-store-intel-mcp) |
| **YouTube Transcript Fast MCP** | `io.github.iKrelve/youtube-transcript-fast-mcp` | `https://krelve--youtube-transcript-fast-mcp.apify.actor/mcp` | [Apify Store](https://apify.com/krelve/youtube-transcript-fast-mcp) |
| **SEC EDGAR Financials MCP** | `io.github.iKrelve/sec-edgar-earnings-mcp` | `https://krelve--sec-edgar-earnings-mcp.apify.actor/mcp` | [Apify Store](https://apify.com/krelve/sec-edgar-earnings-mcp) |
| **Bilibili Data MCP** | `io.github.iKrelve/bilibili-data-mcp` | `https://krelve--bilibili-data-mcp.apify.actor/mcp` | [Apify Store](https://apify.com/krelve/bilibili-data-mcp) |
| **Chrome Web Store Intel MCP** | `io.github.iKrelve/chrome-web-store-mcp` | `https://krelve--chrome-web-store-mcp.apify.actor/mcp` | [Apify Store](https://apify.com/krelve/chrome-web-store-mcp) |
| **Google News Real-Time MCP** | `io.github.iKrelve/google-news-realtime-mcp` | `https://krelve--google-news-realtime-mcp.apify.actor/mcp` | [Apify Store](https://apify.com/krelve/google-news-realtime-mcp) |
| **Apple App Store Reviews & ASO MCP** | `io.github.iKrelve/app-store-aso-reviews-mcp` | `https://krelve--app-store-aso-reviews-mcp.apify.actor/mcp` | [Apify Store](https://apify.com/krelve/app-store-aso-reviews-mcp) |
| **All-in-One Suite (OAuth · 9 MCPs)** | `io.github.iKrelve/krelve-web-data-mcp` | `https://mcp.apify.com?tools=krelve/douyin-data-mcp,krelve/ats-career-jobs-mcp,krelve/shopify-store-intel-mcp,krelve/youtube-transcript-fast-mcp,krelve/sec-edgar-earnings-mcp,krelve/chrome-web-store-mcp,krelve/bilibili-data-mcp,krelve/google-news-realtime-mcp,krelve/app-store-aso-reviews-mcp` | [Krelve Studio](https://apify.com/krelve) |

---

## Quick Start

### Option 1: 1-Click OAuth Gateway (All 9 MCPs in One URL)

```bash
claude mcp add --transport http krelve-web-data "https://mcp.apify.com?tools=krelve/douyin-data-mcp,krelve/ats-career-jobs-mcp,krelve/shopify-store-intel-mcp,krelve/youtube-transcript-fast-mcp,krelve/sec-edgar-earnings-mcp,krelve/chrome-web-store-mcp,krelve/bilibili-data-mcp,krelve/google-news-realtime-mcp,krelve/app-store-aso-reviews-mcp"
```

### Option 2: Direct Low-Latency Standby Endpoint (Bearer Token)

Get a free API token ($5/month free credit) at [console.apify.com/account/integrations](https://console.apify.com/account/integrations), then add any server to your `mcp.json` (Cursor, VS Code, Claude Desktop):

```json
{
  "mcpServers": {
    "krelve-douyin-data": {
      "type": "streamable-http",
      "url": "https://krelve--douyin-data-mcp.apify.actor/mcp",
      "headers": {
        "Authorization": "Bearer YOUR_APIFY_TOKEN"
      }
    },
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
    }
  }
}
```

See [examples/claude_cursor_mcp_config.json](./examples/claude_cursor_mcp_config.json) for all 9 endpoints and [examples/python_mcp_client.py](./examples/python_mcp_client.py) for a Python `httpx` example.

---

## What Each Server Does

1. **Douyin 抖音 Data & Live MCP** — Pure-Python cryptographic protocol stack (SM3 + `a_bogus` + `x-secsdk-web-signature` + Chrome 131 TLS + zero-browser guest session bootstrap) extracting 6 live trending boards, 11 category video feeds, unwatermarked HD MP4 URLs, creator analytics, paginated comments, sounds, hashtags, and live broadcast telemetry with zero login.
2. **ATS Career Jobs MCP** — Queries official public JSON APIs of **Greenhouse, Lever, Ashby, SmartRecruiters, and Workable** with auto-ATS detection, normalized USD/GBP/EUR salary parsing, workplace classification, skill extraction, and clean Markdown JDs.
3. **Shopify Store Intel MCP** — Uses Chrome TLS impersonation (`curl_cffi`) to extract `/products.json` catalogs, pricing quartiles, **42+ Shopify app stack fingerprints** (Klaviyo, Gorgias, Judge.me, Recharge, Triple Whale, etc.), themes, emails, and social handles.
4. **YouTube Transcript Fast MCP** — Pure-HTTP Innertube transcript engine returning clean full text, timestamped segments, SRT subtitles, video chapters, and multi-language translation without launching a browser.
5. **SEC EDGAR Financials MCP** — Direct official US SEC EDGAR XBRL API returning multi-year GAAP/IFRS financials, computed Free Cash Flow, gross/operating/net/FCF margins, YoY growth, 10-K/10-Q/20-F/8-K/Form 4 filings, and EFTS full-text search.
6. **Bilibili Data MCP** — Zero-login WBI-signed search, trending video radar, hot comments, and XML danmaku peak-moment burst analytics.
7. **Chrome Web Store Intel MCP** — Extracts exact integer user counts, ratings, developer contact emails, full `manifest.json` MV2/MV3 permission audits, and competitive niche opportunity scores.
8. **Google News Real-Time MCP** — Sub-second Google News search, topic headlines, and geo-localized alerts across 30+ countries and languages with optional publisher URL decoding.
9. **Apple App Store Reviews & ASO MCP** — Extracts iOS App Store metadata, paginated user reviews across 175 storefronts, top charts, and ASO competitive intelligence.

---

## Verified Live Production Benchmarks (AWS US-East, 256MB RAM)

| Server | Real-World Workload Tested on Apify Cloud | Platform Cost | Verified Highlights |
| :--- | :--- | ---: | :--- |
| **Douyin 抖音 Data & Live** | Trending + Tech channel + signed video detail + creator + comments | $0.00019 | Pure-Python SM3/`a_bogus`/`websign` (71–90MB RAM), unwatermarked HD URLs |
| **ATS Career Jobs** | Stripe Greenhouse (`keywords: ["Engineer"]`) | $0.00012 | Precision title/dept/skills filter, zero Sales false positives |
| **Shopify Store Intel** | Allbirds, Ridge, Gymshark (42+ app fingerprints) | $0.00018 | `curl_cffi` Chrome TLS bypasses Cloudflare without residential proxy |
| **YouTube Transcript Fast** | 4 videos incl. 2-hour Karpathy GPT lecture (20,767 words) | $0.00402 | Full text, chapters (32), publishDate, category & SRT |
| **SEC EDGAR Financials** | NVDA (US-GAAP USD), TSM (20-F IFRS USD), ASML (20-F EUR), JPM | $0.00011 | Single-currency consistency across 10-K & 20-F filings |
| **Bilibili Data** | WBI search + hot comments + XML danmaku | $0.00018 | Auto-fallback to legacy reply API & optional proxy on `-412` |
| **Chrome Web Store Intel** | Live search (`json viewer`) + MV3 manifest audit | $0.00015 | Exact user counts, dev emails & permission lists |
| **Google News Real-Time** | Live search (`NVIDIA AI`, `7d`) across global editions | $0.00013 | Pure-HTTP XML feed parser + publisher link extraction |
| **Apple App Store ASO** | Notion reviews + top free US charts + search | $0.00012 | Direct iTunes Lookup + RSS storefront feeds, 0 browser overhead |

## Architecture & Reliability

- **Zero Headless Browsers**: Every server runs pure-HTTP Python in a 256MB container.
- **TDQS Grade-A MCP Metadata**: All 37 tools carry explicit `ToolAnnotations` (`readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint`) and Pydantic `Field` constraints.
- **Automated Daily Canary Monitoring**: All upstream endpoints are continuously verified against live targets.
- **Official MCP Registry Verified**: Manifests in [`servers/`](./servers) are published via GitHub Actions OIDC to `registry.modelcontextprotocol.io`.

## Custom MCP Servers, Private Actors & Pure-HTTP Pipelines

Need a bespoke Model Context Protocol (MCP) server for your internal APIs/databases, an automated Shopify & 1688 sourcing pipeline, or want to refactor slow Playwright/Selenium scrapers into 10x faster 256MB pure-HTTP Python pipelines?

| Service | Starting Price | Link |
| :--- | ---: | :--- |
| **Custom MCP Server (Claude / Cursor / Remote Streamable HTTP)** | $150 | [Order on Fiverr →](https://www.fiverr.com/krelve/build-a-production-mcp-server-for-claude-cursor-or-your-ai-agent) |
| **Automated Shopify & 1688 Product Sourcing Data Pipeline** | $130 | [Order on Fiverr →](https://www.fiverr.com/krelve/build-an-automated-shopify-and-1688-product-sourcing-data-pipeline) |
| **Pure-HTTP Apify Actor or Playwright Scraper Speedup** | $100 | [Order on Fiverr →](https://www.fiverr.com/krelve/build-a-fast-pure-http-apify-actor-or-optimize-your-playwright-scraper) |

- **Fiverr Profile**: [fiverr.com/krelve](https://www.fiverr.com/krelve)
- **Direct Studio Inquiry**: `krelve@agentmail.to`

*Compliance note: Custom engineering covers authorized APIs, your own systems, and publicly accessible web data only.*

## License

MIT © [Krelve Studio](https://apify.com/krelve)
