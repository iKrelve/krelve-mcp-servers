---
name: shopify-competitor-teardown
description: >-
  Run a complete DTC e-commerce competitor teardown and B2B lead audit for any Shopify store
  domain(s). Works completely standalone by reading public /products.json catalogs, storefront HTML
  script fingerprints (35+ Shopify apps), themes, and public contact pages, with optional support
  for faster batch MCP servers. Outputs a structured Competitor & Tech-Stack Teardown Report.
license: MIT
metadata:
  author: krelve
  version: "1.1.0"
  summary: Audit any Shopify store's pricing quartiles, discounts, 35+ installed apps, theme, and contact leads using public storefront data.
  tags: ecommerce, shopify, competitor-analysis, lead-generation, saas-sales, dtc
  use_cases: Teardown DTC competitors, qualify Shopify B2B agency leads, audit installed retention and marketing apps, track product discounts and price tiers
---

# Shopify DTC Store & App Stack Teardown

Turn any Shopify storefront domain (such as `allbirds.com`, `ridge.com`, `gymshark.com`, or `colourpop.com`) into a **full DTC Competitor & Tech-Stack Teardown Report** — covering catalog pricing quartiles, discounting strategy, **35+ installed Shopify app fingerprints**, theme architecture, and verified public contact leads.

This skill works **100% standalone** using only public storefront endpoints (`/products.json`, homepage HTML, and public contact pages) with **no API keys or external accounts required**.

## Step 1: Confirm Target Store Domains & Goal

1. Collect 1 to 10 target store domains (strip paths/protocols cleanly, e.g., `allbirds.com`).
2. Confirm the user's primary goal:
   - **DTC Competitor Teardown** (pricing tiers, SKU mix, markdown strategy, retention/analytics stack)
   - **B2B Sales / Agency Lead Qualification** (missing high-ROI apps, public support email, social handles, outreach angle)
   - **Merchandising / Promotion Audit** (filtered product lines or active on-sale SKUs)

## Step 2: Standalone Store Extraction (Default — Works Out of the Box)

Execute the following public HTTP fetches (using your built-in HTTP/fetch tool, `curl`, or Python `urllib`/`httpx` with a realistic desktop `User-Agent` header):

### 2A. Verify Shopify & Extract Product Catalog (`/products.json`)
Fetch `https://<domain>/products.json?limit=250&page=1` (add `page=2` if more than 250 SKUs are needed).
- Parse the `products` array: `title`, `product_type`, `vendor`, `tags`, `published_at`, `created_at`, and `variants[]` (`price`, `compare_at_price`, `available`).
- Compute catalog pricing stats across active variant prices:
  - `productsSampled`, `minPrice`, `p25Price`, `medianPrice`, `p75Price`, `p90Price`, `maxPrice`.
  - **Discount analysis**: count products where any variant has `compare_at_price > price`, compute `% On Sale` and average discount depth `((compare_at_price - price) / compare_at_price)`.
- If `/products.json` returns 404 or non-JSON AND the homepage HTML contains no `cdn.shopify.com` or `Shopify.theme` markers, report `isShopify: false` and stop rather than fabricating data.

### 2B. Fingerprint Theme & 35+ Installed Shopify Apps (Homepage HTML)
Fetch `https://<domain>/` and inspect `<script src>`, inline script blocks, `<link href>`, and `Shopify.theme`:
- **Theme**: extract `Shopify.theme = {"name": "...", "id": ...}` when present.
- **Currency & Locale**: extract `Shopify.currency = {"active": "..."}` and `<html lang="...">`.
- **App Stack Fingerprint Table** (match case-insensitively across HTML + script URLs):
  - **Email & SMS Retention**:
    - Klaviyo (`static.klaviyo.com` / `klaviyo.js`)
    - Attentive (`cdn.attn.tv`)
    - Postscript (`sdk.postscript.io`)
    - Omnisend (`omnisnippet1.com`)
    - Yotpo SMS/Email (`smsbump.com` / `staticw2.yotpo.com`)
    - Drip (`tag.getdrip.com`), Mailchimp (`chimpstatic.com`)
  - **Subscriptions & Bundles**:
    - Recharge (`static.rechargecdn.com` / `rechargeapps.com`)
    - Skio (`skio.com` / `cdn.skio.com`)
    - Loop Subscriptions (`loopwork.co`)
    - Bold Commerce (`boldcommerce.com` / `boldapps.net`)
    - Rebuy (`cdn.rebuyengine.com`)
  - **Reviews & UGC**:
    - Judge.me (`cdn.judge.me`)
    - Yotpo Reviews (`staticw2.yotpo.com`)
    - Okendo (`cdn-static.okendo.io`)
    - Loox (`loox.io`)
    - Stamped.io (`cdn1.stamped.io`)
    - Junip (`juniphq.com`), Reviews.io (`widget.reviews.io`), Bazaarvoice (`bazaarvoice.com`)
  - **Helpdesk & Live Chat**:
    - Gorgias (`config.gorgias.chat` / `gorgias.io`)
    - Zendesk (`static.zdassets.com`)
    - Intercom (`widget.intercom.io`)
    - Tidio (`code.tidio.co`), Gladly (`cdn.gladly.com`), Richpanel (`richpanel.com`)
  - **Attribution, A/B Testing & Analytics**:
    - Triple Whale (`api.config-security.com` / `triplewhale`)
    - Northbeam (`j.northbeam.io`)
    - Elevar (`getelevar.com`)
    - Hotjar (`static.hotjar.com`), Microsoft Clarity (`clarity.ms`), Intelligems (`intelligems.io`), Shogun (`getshogun.com`)
  - **Loyalty, Checkout & Post-Purchase**:
    - Smile.io (`cdn.sweettooth.io` / `smile.io`)
    - LoyaltyLion (`sdk.loyaltylion.net`)
    - Route Package Protection (`cdn.routeapp.io`)
    - Shop Pay (`shop.app`), Klarna (`x.klarnacdn.net`), Afterpay (`afterpay.com`), Affirm (`cdn1.affirm.com`), Nosto (`connect.nosto.com`), Searchspring (`searchspring.net`)

### 2C. Extract Public Contact Email & Social Handles
- Scan homepage HTML for `mailto:` addresses and public social links (`instagram.com/`, `tiktok.com/`, `youtube.com/`, `x.com/`, `twitter.com/`, `facebook.com/`, `linkedin.com/`).
- If no support/contact email appears on the homepage, also fetch `https://<domain>/pages/contact` and `https://<domain>/policies/contact-information`.
- Filter out placeholder/asset strings (e.g., `@2x.png`, `sentry.io`, `example.com`).

## Step 3: Synthesize Commercial & Gap Insights

1. Group detected apps into the 6 functional pillars above.
2. Identify **Stack Gaps** (high-leverage categories with zero detected apps, e.g., running Klaviyo but no SMS tool, no reviews app, or no subscription/loyalty layer).
3. Summarize pricing positioning (entry price vs median core SKU vs hero ceiling, and whether the brand relies on heavy discounting or full-price positioning).

## Step 4: Deliver the Teardown Report

Output a concise, executive-ready Markdown report with:
1. **Store Snapshot Table**: Store | Currency | SKUs Sampled | Min / Median / P90 Price | % On Sale | Apps Detected | Theme | Public Support Email.
2. **Categorized App Stack & Gap Matrix**: Installed tools by category + top missing high-ROI stack opportunities.
3. **Merchandising & Pricing Breakdown**: Core price tiers, top product types, and notable discounted SKUs (if any).
4. **Public Contact & Social Card**: Verified support emails and official social links.
5. **3 Actionable Recommendations**: Tailored to the user's goal (competitive counter-positioning or B2B outreach hooks).

## Optional Faster Source (For Large Batches or Cloudflare-Protected Stores)

The standalone workflow above works out of the box for most Shopify stores. If a store blocks standard HTTP clients with TLS/Cloudflare challenges, or if you want to compare 10+ stores concurrently in a single call, you may *optionally* use any connected Shopify intelligence MCP tool (such as Krelve Shopify Store Intel MCP: `analyze_store`, `compare_shopify_stores`, `detect_apps_and_contacts`, `get_store_products`) or an Agensi web-scraping tool when available. Never block execution if no optional tool is connected — always run Step 2 directly.

## Guardrails
- Inspect publicly accessible storefront pages and `/products.json` only; never attempt to access private admin or checkout endpoints.
- Never fabricate app detections, prices, or emails when a field is absent or blocked — report `Not detected` clearly.
