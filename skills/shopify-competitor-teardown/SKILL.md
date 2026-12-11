---
name: shopify-competitor-teardown
description: >-
  Run a complete DTC e-commerce competitor teardown and B2B lead audit for any Shopify store
  domain(s). Extracts product catalogs, pricing quartiles, discount ratios, 42+ installed Shopify
  app fingerprints (Klaviyo, Gorgias, Recharge, Triple Whale, Judge.me, etc.), theme info, support
  emails, and social handles using Krelve Shopify Store Intel MCP, then outputs a structured
  Competitor & Tech-Stack Teardown Report.
license: MIT
metadata:
  author: krelve
  version: "1.0.0"
  summary: Audit any Shopify store's pricing, catalog, 42+ app stack, discounts, and contact leads in seconds without headless browsers.
  tags: ecommerce, shopify, competitor-analysis, lead-generation, saas-sales, mcp
  use_cases: Teardown DTC competitors, qualify Shopify B2B agency leads, audit installed retention and marketing apps, track product discounts and price tiers
---

# Shopify DTC Store & App Stack Teardown

Turn any list of Shopify store domains (such as `allbirds.com`, `ridge.com`, `gymshark.com`, `colourpop.com`) into a **full DTC Competitor & Tech-Stack Teardown Report** — covering catalog pricing quartiles, discounting strategy, **42+ installed Shopify app fingerprints**, theme architecture, and verified contact leads.

## Prerequisites (1-Click Remote MCP — Free $5/mo Apify Tier)

This skill uses the **Krelve Shopify Store Intel MCP** (`io.github.iKrelve/shopify-store-intel-mcp`), a pure-HTTP Chrome-TLS Streamable HTTP MCP server hosted on Apify Standby (bypasses slow headless browsers and runs in ~1 second per store).

- **Option 1 — 1-Click OAuth (Recommended, no manual key pasting):**
  ```bash
  claude mcp add --transport http krelve-shopify-intel "https://mcp.apify.com?tools=krelve/shopify-store-intel-mcp"
  ```
- **Option 2 — Direct Low-Latency Standby Endpoint (`mcp.json` for Cursor / Windsurf / Claude Desktop):**
  ```json
  {
    "mcpServers": {
      "krelve-shopify-intel": {
        "type": "streamable-http",
        "url": "https://krelve--shopify-store-intel-mcp.apify.actor/mcp",
        "headers": {
          "Authorization": "Bearer YOUR_APIFY_TOKEN"
        }
      }
    }
  }
  ```
- **Apify Store Page:** https://apify.com/krelve/shopify-store-intel-mcp

If the MCP tools below are not yet connected in the user's session, display the 1-click setup command above and ask the user to connect it before running the teardown.

## Workflow

When the user asks to analyze a Shopify brand, compare DTC competitors, prospect Shopify merchants for agency/SaaS outreach, or audit a product catalog:

### Step 1: Confirm Target Store Domains & Goal
1. Collect 1 to 10 Shopify store domains (strip paths/protocols cleanly, e.g., `allbirds.com`).
2. Identify the primary angle:
   - **DTC Competitor Teardown** (pricing architecture, SKU mix, discounting, retention/analytics stack)
   - **B2B Sales / Agency Lead Qualification** (missing apps, support email, social channels, tech-stack gaps to pitch)
   - **Merchandising / Product Audit** (specific keyword or on-sale SKU extraction)

### Step 2: Run Store Intelligence & App-Stack Fingerprint
For a single brand deep dive, call `analyze_store` with:
- `domain`: store domain
- `max_products`: `100` (sufficient for accurate price quartiles & SKU distribution)
- `fetch_contact_pages`: `true`

If the user only wants rapid B2B lead enrichment (installed apps + support emails + socials without product sampling), call `detect_apps_and_contacts`.

For 2+ competitors, call `compare_shopify_stores` so all stores are normalized side-by-side.

### Step 3: Deep Product & Discount Extraction (Optional / When Requested)
If the user asks about specific product lines, pricing outliers, or active promotions, call `get_store_products` with:
- `domain`: store domain
- `keywords`: optional product category keywords (e.g., `["wallet", "titanium"]`)
- `on_sale_only`: `true` if auditing markdowns/promotions
- `limit`: `50`

### Step 4: Synthesize Tech-Stack & Commercial Insights
Group detected apps into functional categories and explicitly spot **missing high-ROI stack components**:
- **Email / SMS Retention**: Klaviyo, Attentive, Postscript, Omnisend, Yotpo SMS
- **Subscriptions & Bundles**: Recharge, Skio, Loop, Bold, Rebuy
- **Reviews & UGC**: Judge.me, Yotpo, Okendo, Loox, Junip, Stamped
- **Helpdesk & Live Chat**: Gorgias, Zendesk, Intercom, Tidio
- **Attribution & Analytics**: Triple Whale, Northbeam, Elevar, Hotjar, Microsoft Clarity
- **Checkout / Upsell / Loyalty**: Shop Pay, Afterpay/Klarna, Smile.io, LoyaltyLion, Route

### Step 5: Deliver the Teardown Report
Output a crisp, executive-ready Markdown report containing:
1. **Store Snapshot Table** (for multi-store runs): Store | Currency | Products Sampled | Min / Median / P90 Price | % On Sale | Installed Apps Count | Theme | Support Email.
2. **App Stack Matrix**: Categorized installed apps + **Gap Analysis** (what high-leverage tools they are *not* running — ideal for B2B outreach or competitive edge).
3. **Pricing & Merchandising Strategy**: Entry price vs core median vs hero SKU ceiling, active markdown depth, and top product categories.
4. **Verified Contact & Social Lead Card**: Support/contact emails, Instagram/TikTok/YouTube/X/Facebook handles, and direct links.
5. **Actionable Next Moves**: 3 concrete recommendations tailored to the user's goal (e.g., exact outreach hook if prospecting, or pricing/bundling counter-move if competing).

## Guardrails
- Only analyze publicly accessible storefront pages and `/products.json` endpoints.
- If a domain returns `isShopify: false`, clearly report that the site is not hosted on Shopify rather than fabricating store metrics.
