---
name: sec-edgar-earnings-forensic
description: >-
  Run an institutional-grade US stock earnings and SEC filing forensic teardown for any US-listed
  company (10-K/10-Q US-GAAP or 20-F IFRS). Extracts multi-year revenue, operating income, net income,
  Free Cash Flow, margin bridges, YoY growth, Form 4 insider trading clusters, and EDGAR full-text
  disclosure searches using Krelve SEC EDGAR MCP, then delivers a structured Forensic Earnings Memo.
license: MIT
metadata:
  author: krelve
  version: "1.0.0"
  summary: Turn any US stock ticker into a verified SEC EDGAR financial, FCF, insider-trading, and risk-disclosure memo in seconds.
  tags: finance, sec-edgar, earnings, stocks, investing, mcp, xbrl
  use_cases: Analyze quarterly earnings, audit Free Cash Flow vs net income, track Form 4 insider buying, compare peer margins across Magnificent 7 or SaaS tickers
---

# US Stock SEC EDGAR Earnings Analyst

Turn any US-listed stock ticker (such as `NVDA`, `GOOGL`, `MSFT`, `AAPL`, `TSM`, `ASML`, `JPM`) into an **audit-grade Forensic Earnings & Filing Memo** backed 100% by official **US SEC EDGAR XBRL** data — never hallucinated numbers or stale web summaries.

## Prerequisites (1-Click Remote MCP — Free $5/mo Apify Tier)

This skill uses the **Krelve SEC EDGAR Financials MCP** (`io.github.iKrelve/sec-edgar-earnings-mcp`), a zero-browser pure-HTTP Streamable HTTP MCP server hosted on Apify Standby.

- **Option 1 — 1-Click OAuth (Recommended, no manual key pasting):**
  ```bash
  claude mcp add --transport http krelve-sec-edgar "https://mcp.apify.com?tools=krelve/sec-edgar-earnings-mcp"
  ```
- **Option 2 — Direct Low-Latency Standby Endpoint (`mcp.json` for Cursor / Windsurf / Claude Desktop):**
  ```json
  {
    "mcpServers": {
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
- **Apify Store Page:** https://apify.com/krelve/sec-edgar-earnings-mcp

If the MCP tools below are not yet connected in the user's current session, display the 1-click setup command above and ask the user to connect it before continuing.

## Workflow

When the user asks to analyze a US stock, audit an earnings release, compare peer financials, or inspect SEC filings:

### Step 1: Clarify Scope & Peers
1. Identify the primary ticker(s) (e.g., `NVDA`) and whether the user wants **annual (10-K / 20-F)** or **quarterly (10-Q)** history (default: `annual`, `periods: 5`).
2. If the user asks for a comparison or peer check, include 2–3 relevant peer tickers in the same run.

### Step 2: Pull Official SEC XBRL Financial Statements
For a single ticker, call `fetch_company_financials` with:
- `ticker`: target ticker symbol (or 10-digit CIK)
- `period_type`: `"annual"` (or `"quarterly"` if requested)
- `periods`: `5` (or user-specified count)

For multi-company peer benchmarking (2+ tickers), call `compare_companies_financials` with the list of tickers to pull normalized side-by-side revenue, margins, and FCF in one call.

Verify and note `reportingCurrency` (handles both US-GAAP USD and Foreign Private Issuer 20-F IFRS currencies like EUR/USD consistently without mixing currencies).

### Step 3: Pull Recent Regulatory Filings & Form 4 Insider Activity
Call `fetch_company_filings` with:
- `ticker`: target ticker symbol
- `forms`: `["10-K", "10-Q", "20-F", "8-K", "4"]`
- `limit`: `15`

Flag any cluster of **Form 4** insider transactions (especially C-suite buys or unusual selling bursts) and recent **8-K** material event filings.

### Step 4: Targeted Full-Text Disclosure Search (When Relevant)
If the user asks about a specific theme (such as AI CapEx, export controls, antitrust, share buybacks, debt covenants, or customer concentration), call `edgar_fulltext_search` with:
- `query`: focused phrase (e.g., `"capital expenditure" AI` or `"customer concentration"`)
- `ticker`: target ticker symbol
- `forms`: `["10-K", "10-Q", "8-K"]`
- `limit`: `10`

### Step 5: Compute Forensic Quality Checks
From the returned XBRL records, explicitly check and calculate:
1. **Cash Conversion Quality**: `Free Cash Flow / Net Income` across the last 3–5 periods. Highlight divergence where Net Income rises while FCF stalls or turns negative (often driven by CapEx surges or working-capital drag).
2. **Margin Trajectory**: Track `grossMarginPct`, `operatingMarginPct`, `netMarginPct`, and `fcfMarginPct` across periods — flag >200 bps expansion or compression.
3. **Growth Acceleration / Deceleration**: Compare consecutive `revenueYoyPct` and `netIncomeYoyPct`.
4. **Balance Sheet Cushion**: Compare `cashAndEquivalents` vs `totalDebt` (`netCash = cash - debt`).

### Step 6: Deliver the Forensic Earnings Memo
Present the output in the following crisp structure (always citing exact fiscal period end dates and `reportingCurrency`):

1. **Executive Verdict (3 bullets)**: Growth regime, profitability/cash-quality grade, and #1 watch item from filings.
2. **Multi-Year Financial Table**: Period End | Revenue | YoY % | Gross Margin % | Op Margin % | Net Income | Free Cash Flow | FCF / NI.
3. **Forensic Highlights & Red Flags**: Cash conversion, CapEx intensity, balance-sheet net cash/debt, and key 8-K / Form 4 signals.
4. **Source Filings & Links**: Direct clickable SEC EDGAR URLs for the exact 10-K / 10-Q / 8-K / Form 4 filings cited.

## Guardrails & Compliance
- **Informational research only**: Present verified factual filing data and objective financial ratios. Never issue personalized buy/sell recommendations or price targets.
- **Zero fabricated numbers**: If a specific XBRL tag is absent for a company (e.g., gross profit for banks like `JPM`), explicitly state `N/A (bank/financial reporting format)` rather than estimating.
