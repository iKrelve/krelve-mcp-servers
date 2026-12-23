# n8n Automation Template: Amazon FBA + Rufus AI Sentiment → 1688 Reverse-Image Factory Sourcing

Import [`amazon_fba_to_1688_sourcing_workflow.json`](./amazon_fba_to_1688_sourcing_workflow.json) directly into **n8n** (`Workflows → Import from File`) to automate end-to-end Amazon FBA / Shopify private-label product sourcing in ~15 seconds — **zero headless browsers, zero proxies, zero 1688 account required**.

---

## Pipeline Flow (8 Nodes · Pure-HTTP · 256MB RAM)

```text
[Manual Trigger]
       │
[1. Configure Sourcing Niche]  (keyword, marketplace, cnyPerUsd, APIFY_TOKEN)
       │
[2. Search Amazon FBA Products]  (krelve/amazon-fba-product-intel-mcp · mode=search)
       │
[3. Pick Top 3 Candidates ($15-$120 w/ Hi-Res Photo)]
       ├───────────────────────────────────────────────┐
       ▼                                               ▼
[4. BSR & Rufus AI Review Sentiment]        [5. 1688 Reverse-Image Factory Match]
(krelve/amazon-fba-product-intel-mcp)       (krelve/1688-sourcing-image-search-mcp)
       └───────────────────────┬───────────────────────┘
                               ▼
                [6. Merge Amazon + 1688 Data]
                               │
                [7. Build FBA Arbitrage & Margin Scorecard]
                    (Ready for Google Sheets / Airtable / Slack)
```

---

## 60-Second Setup

1. Grab a free Apify API token ($5/month free credit included — covers ~50+ full runs):
   [console.apify.com/account/integrations](https://console.apify.com/account/integrations)
2. Download [`amazon_fba_to_1688_sourcing_workflow.json`](./amazon_fba_to_1688_sourcing_workflow.json) and import it into n8n (`Import from File`).
3. Open node **`1. Configure Sourcing Niche`** and replace `REPLACE_WITH_YOUR_APIFY_TOKEN` with your Apify API token (or switch the HTTP Request headers to an n8n Bearer Auth credential).
4. Set `keyword` (e.g., `wireless earbuds`, `silicone kitchen mat`, `portable espresso maker`) and `marketplace` (`US`, `UK`, `DE`, `JP`, `CA`, `FR`, `IT`, `ES`, `MX`, `AU`).
5. Click **Execute Workflow**.

---

## Output Fields (Ready for Google Sheets / Airtable)

Each output row represents one ranked Amazon product enriched with Chinese factory pricing and customer pain points:

| Field | Description |
| :--- | :--- |
| `asin` / `productTitle` / `amazonUrl` | Amazon product identifier and direct listing URL |
| `retailPriceUsd` / `rating` / `bsrTop` | Current selling price, star rating, and top Best Sellers Rank |
| `rufusCustomersSay` | Decoded Amazon Rufus "Customers say" AI review summary |
| `productImprovementAngles` | `mixedOrNegativeAspects` (top complaints to solve with your supplier) |
| `matched1688Factories` / `bestFactoryName` | Count of visually matched Chinese factories + lowest-cost supplier |
| `bestFactoryPriceCny` / `bestFactoryPriceUsd` | Direct 1688 wholesale quote in CNY & USD |
| `bestFactoryOfferUrl` | Direct `detail.1688.com` factory offer link |
| `estLandedUnitCostUsd` / `estAmazonFeesUsd` | Landed cost estimate (1.25x factory) + 15% referral + FBA fee estimate |
| `estNetProfitUsd` / `estNetMarginPct` | Net unit profit & margin % (sorted highest margin first) |

---

## Prefer Running Inside an AI Agent Instead? (MCP Client Tool)

Both Actors are also hosted as live **Streamable HTTP MCP Servers** on Apify Multi-Tenant Standby — drop them straight into **n8n AI Agent (MCP Client Tool)**, **Claude Code**, or **Cursor**:

- Amazon FBA + Rufus AI Sentiment MCP: `https://krelve--amazon-fba-product-intel-mcp.apify.actor/mcp`
- 1688 Wholesale & Reverse-Image Search MCP: `https://krelve--1688-sourcing-image-search-mcp.apify.actor/mcp`

---

## Need a Custom Sourcing Pipeline (Shopify / Airtable / Slack / Private Actor)?

Built by **[Krelve Studio](https://apify.com/krelve)** — custom sourcing pipelines & n8n/MCP automation available via **[Fiverr @krelve](https://www.fiverr.com/krelve/build-an-automated-shopify-and-1688-product-sourcing-data-pipeline)** (`krelve@agentmail.to`).
