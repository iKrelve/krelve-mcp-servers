---
name: sec-edgar-earnings-forensic
description: >-
  Run an institutional-grade US stock earnings and SEC filing forensic teardown for any US-listed
  company (10-K/10-Q US-GAAP or 20-F IFRS). Works completely standalone by querying official public
  US SEC EDGAR JSON APIs (companyfacts XBRL, submissions, and EFTS search) with zero API keys, and
  optionally supports faster pre-normalized MCP servers. Delivers a verified Forensic Earnings Memo.
license: MIT
metadata:
  author: krelve
  version: "1.1.0"
  summary: Turn any US stock ticker into a verified SEC EDGAR financial, Free Cash Flow, Form 4 insider, and risk-disclosure memo using official SEC APIs.
  tags: finance, sec-edgar, earnings, stocks, investing, xbrl, equity-research
  use_cases: Analyze quarterly and annual earnings, audit Free Cash Flow vs net income, track Form 4 insider activity, compare peer margins across US public companies
---

# US Stock SEC EDGAR Earnings Analyst

Turn any US-listed stock ticker (such as `NVDA`, `GOOGL`, `MSFT`, `AAPL`, `TSM`, `ASML`, or `JPM`) into an **audit-grade Forensic Earnings & Filing Memo** backed 100% by official **US SEC EDGAR** primary filings — never stale web summaries or hallucinated numbers.

This skill works **100% standalone** directly against the official public US SEC EDGAR JSON APIs (`data.sec.gov` / `efts.sec.gov`) with **zero API keys or paid subscriptions required**.

## Step 1: Clarify Ticker Scope & Horizon

1. Identify the primary ticker(s) (e.g., `NVDA`) and period granularity: **annual (10-K / 20-F)** or **quarterly (10-Q)** (default: last 5 annual fiscal years).
2. If the user asks for a peer comparison, include 2–3 relevant peer tickers.

## Step 2: Standalone SEC EDGAR Extraction (Default — Official Public SEC APIs)

Send every HTTP request with a descriptive `User-Agent` header as required by SEC EDGAR fair-access guidelines (e.g., `User-Agent: ResearchAgent/1.0 (research@example.com)`), keeping requests under 8 req/sec:

### 2A. Resolve Ticker to 10-Digit CIK
Fetch `https://www.sec.gov/files/company_tickers.json` and match `ticker` (case-insensitive) to obtain `cik_str`, then zero-pad to 10 digits (`CIK0001045810` for `NVDA`).

### 2B. Pull Multi-Year XBRL Financial Facts
Fetch `https://data.sec.gov/api/xbrl/companyfacts/CIK{cik10}.json`.
Extract annual (`form` in `10-K`, `20-F`, `40-F`) or quarterly (`10-Q`) facts across the last 5 fiscal periods using standard US-GAAP tags (with `ifrs-full` fallbacks for Foreign Private Issuers like `TSM` or `ASML`):
- **Revenue**: `us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax`, `Revenues`, `SalesRevenueNet`, or `ifrs-full:Revenue`.
- **Gross Profit**: `us-gaap:GrossProfit` or `ifrs-full:GrossProfit` (note: banks/insurers such as `JPM` do not report standard Gross Profit; mark `N/A`).
- **Operating Income**: `us-gaap:OperatingIncomeLoss` or `ifrs-full:ProfitLossFromOperatingActivities`.
- **Net Income**: `us-gaap:NetIncomeLoss` or `ifrs-full:ProfitLoss`.
- **Operating Cash Flow**: `us-gaap:NetCashProvidedByUsedInOperatingActivities` or `ifrs-full:CashFlowsFromUsedInOperatingActivities`.
- **Capital Expenditures (CapEx)**: `us-gaap:PaymentsToAcquirePropertyPlantAndEquipment` or `ifrs-full:PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities`.
- **Balance Sheet Cash & Debt**: `CashAndCashEquivalentsAtCarryingValue` and `LongTermDebt` + `LongTermDebtCurrent` / `ShortTermBorrowings`.
- **Single-Currency Consistency Rule**: For 20-F filers that emit multiple reporting currencies (e.g., both TWD and USD), lock `reportingCurrency` to the primary currency observed on the `Revenue` series and select all other monetary lines in that exact same currency so margins are never distorted.
- **Deduplication**: Deduplicate facts by fiscal period `end` date, preferring the most recently filed (`filed`) value for full-year (`~350–380` day duration for annual; `~80–100` day duration for quarterly) flow metrics.

### 2C. Pull Recent Regulatory Filings & Form 4 Insider Activity
Fetch `https://data.sec.gov/submissions/CIK{cik10}.json` and read `filings.recent` (`form`, `filingDate`, `reportDate`, `accessionNumber`, `primaryDocument`).
- Filter the most recent 15 filings across `10-K`, `10-Q`, `20-F`, `8-K`, and `4` (insider transactions).
- Build direct clickable filing URLs: `https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession_no_hyphens}/{primaryDocument}`.
- Flag clusters of **Form 4** filings and recent **8-K** material event disclosures.

### 2D. Full-Text Disclosure Search (When User Asks About a Specific Risk/Theme)
If the user asks about AI CapEx, export controls, antitrust, buybacks, customer concentration, or debt covenants, query:
`https://efts.sec.gov/LATEST/search-index?q=<url_encoded_query>&forms=10-K,10-Q,8-K&entityName=<ticker>`
Extract matching filing dates, form types, snippets, and direct SEC document links.

## Step 3: Compute Forensic Financial Quality Checks

From the extracted XBRL numbers, calculate and evaluate:
1. **Free Cash Flow (FCF)**: `Operating Cash Flow - abs(CapEx)`.
2. **Cash Conversion Ratio**: `FCF / Net Income` across each period. Flag multi-year divergence where GAAP Net Income expands while FCF stalls or turns negative.
3. **Margin Trajectory**: `Gross Margin %`, `Operating Margin %`, `Net Margin %`, and `FCF Margin %`. Highlight >200 bps expansion or compression.
4. **Growth Regime**: Consecutive `Revenue YoY %` and `Net Income YoY %` acceleration or deceleration.
5. **Balance Sheet Cushion**: `Net Cash = Cash & Equivalents - Total Debt`.

## Step 4: Deliver the Forensic Earnings Memo

Present the findings in a crisp, audit-ready Markdown structure citing exact fiscal period end dates and `reportingCurrency`:
1. **Executive Verdict (3 bullets)**: Growth regime, cash-conversion quality grade, and #1 filing watch item.
2. **Multi-Year Financial Table**: Period End | Revenue | YoY % | Gross Margin % | Op Margin % | Net Income | Free Cash Flow | FCF / NI.
3. **Forensic Highlights & Red Flags**: Cash conversion quality, CapEx intensity, net cash/debt cushion, and notable 8-K / Form 4 signals.
4. **Source Filings**: Direct clickable SEC EDGAR document links for every filing referenced.

## Optional Faster Source (Pre-Normalized Multi-Company Batching)

The standalone SEC EDGAR workflow above works completely out of the box with zero API keys. If you routinely compare many tickers or want pre-normalized XBRL/IFRS margins and Form 4 feeds in a single tool call, you may *optionally* use any connected SEC EDGAR MCP tool (such as Krelve SEC EDGAR Financials MCP: `fetch_company_financials`, `compare_companies_financials`, `fetch_company_filings`, `edgar_fulltext_search`). Never pause or require an optional server — always run Step 2 directly when none is connected.

## Guardrails & Compliance
- **Informational research only**: Report factual SEC filing metrics and objective ratios; never give personalized buy/sell recommendations or price targets.
- **Zero fabricated numbers**: If an XBRL tag is unavailable for a company, clearly print `N/A` instead of estimating.
