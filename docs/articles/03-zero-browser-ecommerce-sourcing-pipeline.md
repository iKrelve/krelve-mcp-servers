# Building a Sub-4-Second Cross-Border Product Intelligence Pipeline with Streamable HTTP MCP and Python

**Author:** Krelve W ([@iKrelve](https://github.com/iKrelve) · `krelve@agentmail.to`)  
**Published:** December 2026 · **Reading Time:** 9 min

---

Cross-border e-commerce teams spend hours every week doing a repetitive three-tab dance:
1. Spot a rising product on **Amazon** and inspect customer review pain points to see what buyers dislike about current listings;
2. Paste the product photo into **1688.com** (Alibaba's domestic Chinese wholesale marketplace) to find actual source factories, minimum order quantities (MOQs), and RMB unit quotes;
3. Inspect top DTC competitors on **Shopify** to see how they price bundles and which retention/review apps (Klaviyo, Recharge, Judge.me, Triple Whale) power their storefront.

Automating those three steps traditionally meant maintaining three brittle Selenium/Playwright clusters with logged-in cookies that expire every 48 hours.

In this guide, we will wire all three stages into a **single deterministic Python pipeline under 130 lines of code**, calling pure-HTTP remote Model Context Protocol (MCP) endpoints—and walk through the real protocol quirks (pixel-bomb-safe RGB JPEG normalization for 1688 MTOP visual search, Amazon `k-injected k+b64` AI review sentiment decoding, and gross-margin unit economics) that keep it reliable in production.

---

## Pipeline Flow & Latency Budget

```text
Keyword ("wireless earbuds")
  │
  ├─► Stage 1: Amazon FBA & AI Review Sentiment MCP (~900ms)
  │     `search_amazon_products` → ASINs, retail price, 1000px `hiResImageUrl`
  │     `get_amazon_product` → BSR ranks + decoded `mixedOrNegativeAspects`
  │
  ├─► Stage 2: 1688 Visual Factory Match MCP (~1,200ms)
  │     `reverse_image_search_1688` → normalizes Amazon photo into RGB JPEG data URI,
  │     queries 1688 anonymous MTOP visual search (`appId=32517`), returns RMB factory `matches`
  │
  └─► Stage 3: Landed FBA Gross Margin Screen (local Python, <1ms)
        Converts CNY → USD, adds freight + 15% referral + FBA pick/pack fees,
        and ranks SKU candidates by net contribution margin
```

Because none of the remote MCP servers boot a headless browser, the entire multi-server fan-out completes in **2 to 4 seconds per ASIN**.

---

## Step 1: A Reusable Async Client for Multiple Remote MCP Endpoints

When fanning out across multiple stateless Streamable HTTP MCP servers concurrently, `asyncio.gather` with `httpx.AsyncClient` keeps wall-clock latency flat.

Create `sourcing_pipeline.py`:

```python
import asyncio
import json
import os
from dataclasses import dataclass
import httpx

AMAZON_MCP = "https://krelve--amazon-fba-product-intel-mcp.apify.actor/mcp"
ALIBABA_1688_MCP = "https://krelve--1688-sourcing-image-search-mcp.apify.actor/mcp"
SHOPIFY_MCP = "https://krelve--shopify-store-intel-mcp.apify.actor/mcp"


async def mcp_call(
    client: httpx.AsyncClient,
    endpoint: str,
    tool_name: str,
    arguments: dict,
    token: str,
) -> dict:
    resp = await client.post(
        endpoint,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        },
        json={
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {"name": tool_name, "arguments": arguments},
        },
    )
    resp.raise_for_status()
    payload = resp.json()
    if "error" in payload:
        raise RuntimeError(f"{tool_name} JSON-RPC error: {payload['error']}")

    result = payload.get("result", {})
    if result.get("isError"):
        raise RuntimeError(f"{tool_name} tool error: {result}")

    for item in result.get("content", []):
        if item.get("type") == "text":
            return json.loads(item["text"])
    return result
```

---

## Step 2: Protocol Lesson — Why Raw Marketplace Photos Crash 1688 Visual Search

While building `1688-sourcing-image-search-mcp`, we hit two failure modes that trip up almost anyone integrating Alibaba's MTOP image-upload gateway (`mtop.cbu.overseas.site.image.search.image.upload` on `h5api.m.1688.com`):

1. **Format & Alpha-Channel Rejections:** Amazon and Shopify CDNs frequently serve product images as **WebP** or **RGBA PNGs with transparent backgrounds**. Forwarding raw bytes directly triggers opaque MTOP decode errors rather than telling you alpha channels are unsupported.
2. **Decompression Bombs Inside 256MB Containers:** A 3MB compressed PNG can unpack into a 40-megapixel bitmap consuming >160MB of raw RGBA memory, threatening OOM kills under concurrent multi-tenant load.

Enforcing a `25_000_000` pixel ceiling and compositing transparency onto a white `(255, 255, 255)` RGB canvas before encoding a `1024px` JPEG data URI eliminated 100% of upload errors:

```python
import base64
import io
from PIL import Image

MAX_IMAGE_BYTES = 10 * 1024 * 1024
MAX_IMAGE_PIXELS = 25_000_000


def convert_image_bytes_to_jpeg_data_uri(raw_bytes: bytes, *, max_dim: int = 1024, quality: int = 85) -> str:
    """Convert PNG/WebP/RGBA bytes into a 1688-compatible RGB JPEG data URI with pixel-bomb guards."""
    if not raw_bytes or len(raw_bytes) > MAX_IMAGE_BYTES:
        raise ValueError("Invalid or oversized image payload")

    Image.MAX_IMAGE_PIXELS = MAX_IMAGE_PIXELS
    with Image.open(io.BytesIO(raw_bytes)) as src_img:
        w, h = src_img.size
        if w <= 0 or h <= 0 or (w * h) > MAX_IMAGE_PIXELS:
            raise ValueError(f"Image dimensions {w}x{h} exceed 25MP container safety limit")
        if src_img.mode in ("RGBA", "LA") or (src_img.mode == "P" and "transparency" in src_img.info):
            bg = Image.new("RGB", src_img.size, (255, 255, 255))
            rgba = src_img.convert("RGBA")
            bg.paste(rgba, mask=rgba.split()[3])
            img = bg
        elif src_img.mode != "RGB":
            img = src_img.convert("RGB")
        else:
            img = src_img.copy()

    try:
        if max(img.size) > max_dim:
            img.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=quality, optimize=True)
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        return f"data:image/jpeg;base64,{b64}"
    finally:
        img.close()
```

Because `reverse_image_search_1688` runs this normalization server-side (and `search_amazon_products` automatically upgrades low-res `_AC_UY218_` thumbnails into clean `_AC_SL1000_` `hiResImageUrl` links), your pipeline simply pipes the URL straight across.

---

## Step 3: Wiring Amazon Demand + 1688 Factory Matches + Unit Economics

Append the margin evaluator and concurrent orchestration loop to `sourcing_pipeline.py`:

```python
@dataclass
class SourcingCandidate:
    asin: str
    title: str
    amazon_price_usd: float
    factory_price_cny: float
    estimated_landed_cost_usd: float
    gross_margin_pct: float
    supplier_url: str
    defect_complaints: list[str]


def evaluate_unit_economics(
    retail_usd: float,
    factory_cny: float,
    weight_kg: float = 0.35,
    fx_usd_cny: float = 7.25,
) -> tuple[float, float]:
    """Conservative FBA unit-economics screen before human review."""
    fob_usd = factory_cny / fx_usd_cny
    freight_and_duty_usd = weight_kg * 4.50
    amazon_referral_usd = retail_usd * 0.15
    fba_fulfillment_usd = 4.50

    total_cost = fob_usd + freight_and_duty_usd + amazon_referral_usd + fba_fulfillment_usd
    margin_pct = ((retail_usd - total_cost) / retail_usd) * 100.0 if retail_usd > 0 else 0.0
    return round(total_cost, 2), round(margin_pct, 1)


async def screen_niche(keyword: str, min_margin_pct: float = 25.0) -> list[SourcingCandidate]:
    token = os.environ["APIFY_TOKEN"]

    async with httpx.AsyncClient(timeout=35.0) as client:
        # 1. Search Amazon US for top listings with retail pricing & 1000px hi-res images
        amz = await mcp_call(
            client,
            AMAZON_MCP,
            "search_amazon_products",
            {"keyword": keyword, "marketplace": "US", "max_results": 5},
            token,
        )
        products = [
            p for p in amz.get("products", [])
            if p.get("price") and (p.get("hiResImageUrl") or p.get("mainImageUrl"))
        ][:3]

        # 2. Fan out ASIN review sentiment + 1688 reverse-image factory matching in parallel
        async def inspect_product(prod: dict) -> SourcingCandidate | None:
            asin = prod["asin"]
            img_url = prod.get("hiResImageUrl") or prod["mainImageUrl"]

            detail_task = mcp_call(
                client,
                AMAZON_MCP,
                "get_amazon_product",
                {"asin_or_url": asin, "marketplace": "US"},
                token,
            )
            factory_task = mcp_call(
                client,
                ALIBABA_1688_MCP,
                "reverse_image_search_1688",
                {
                    "image_url_or_base64": img_url,
                    "max_results": 8,
                    "retail_price_usd": float(prod["price"]),
                },
                token,
            )
            detail, factories = await asyncio.gather(detail_task, factory_task)

            matches = [
                m for m in factories.get("matches", [])
                if isinstance(m.get("priceCny"), (int, float)) and m["priceCny"] > 0
            ]
            if not matches:
                return None

            # Use the 2nd lowest factory quote to skip ¥0.01/¥1.00 sample-bait listings
            matches.sort(key=lambda x: x["priceCny"])
            best_match = matches[min(1, len(matches) - 1)]

            landed_usd, margin_pct = evaluate_unit_economics(
                retail_usd=float(prod["price"]),
                factory_cny=float(best_match["priceCny"]),
            )
            if margin_pct < min_margin_pct:
                return None

            neg_aspects = detail.get("mixedOrNegativeAspects") or []
            return SourcingCandidate(
                asin=asin,
                title=prod.get("title", "")[:80],
                amazon_price_usd=float(prod["price"]),
                factory_price_cny=float(best_match["priceCny"]),
                estimated_landed_cost_usd=landed_usd,
                gross_margin_pct=margin_pct,
                supplier_url=best_match.get("offerUrl", ""),
                defect_complaints=neg_aspects[:4],
            )

        results = await asyncio.gather(*(inspect_product(p) for p in products))
        winners = [r for r in results if r is not None]
        winners.sort(key=lambda x: x.gross_margin_pct, reverse=True)
        return winners


if __name__ == "__main__":
    shortlist = asyncio.run(screen_niche("wireless earbuds"))
    for item in shortlist:
        print(
            f"[{item.asin}] Amazon ${item.amazon_price_usd:.2f} | "
            f"1688 ¥{item.factory_price_cny:.2f} ({item.supplier_url}) | "
            f"Est. Margin {item.gross_margin_pct}% | "
            f"Pain points to fix: {item.defect_complaints}"
        )
```

---

## Bonus: Benchmarking DTC Competitors on Shopify

Once a product passes the FBA margin screen, one extra MCP call (`analyze_store` on `SHOPIFY_MCP` with `{"domain_or_url": "allbirds.com", "max_products": 50}`) or a multi-brand matrix call (`compare_shopify_stores`) reveals:
- Their catalog `medianPrice` and `onSalePct` directly from `/products.json`;
- Their `installedApps` and `appsByCategory` across **42+ storefront app fingerprints** (spotting `Recharge` confirms repeat-subscription economics; spotting `Triple Whale` or `Klaviyo` signals mature paid-acquisition and lifecycle retention).

---

## Key Engineering Lessons
1. **Never pick `matches[0]` blindly on wholesale marketplaces:** Source listings occasionally place `¥0.01` custom-mold deposit SKUs at index zero. Selecting the second-lowest quote (or inspecting `sourcingSummary` p25/median wholesale prices) avoids false margin spikes.
2. **Pair margin math with decoded `mixedOrNegativeAspects`:** High gross margin on an undifferentiated commodity only buys a price war. Feeding Amazon's verified negative review aspects directly into your 1688 supplier spec sheet turns web data into an actual product moat.

*Full n8n workflow JSON and MCP server endpoints are open-sourced at [iKrelve/krelve-mcp-servers](https://github.com/iKrelve/krelve-mcp-servers/tree/main/templates/n8n).*
