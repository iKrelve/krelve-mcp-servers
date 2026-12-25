# Fixing Context Amnesia in Financial Agents: Pairing Live SEC EDGAR XBRL Streams with a Persistent Memory Layer

**Author:** Krelve W ([@iKrelve](https://github.com/iKrelve) · `krelve@agentmail.to`)  
**Published:** December 2026 · **Reading Time:** 10 min

---

Most "AI financial analyst" demos look impressive on a single prompt—*"Summarize NVIDIA's latest 10-Q"*—and immediately embarrass themselves on day two when you ask:

> *"Last quarter, we flagged that CapEx was growing faster than operating cash flow across two cloud hyperscalers, and promised to re-check once Q3 filings landed. Did that thesis hold up, and did any executives sell shares in the meantime?"*

Stateless LLM loops suffer from **context amnesia**. Stuffing four quarters of raw 10-K/10-Q filings into a single prompt burns 150,000+ tokens, degrades numerical recall in the middle of the context window, and discards the analyst's prior hypotheses the moment the session closes.

In this tutorial, we will build a **stateful SEC earnings research agent in Python** that separates **live factual retrieval** from **persistent episodic memory**:
1. **Live Ground-Truth Retrieval (Streamable HTTP MCP):** Pulls exact, normalized US-GAAP metrics, computed Free Cash Flow (FCF) margins, and Form 4 insider transactions directly from the US SEC EDGAR XBRL API via a zero-install remote MCP endpoint.
2. **Persistent Agent Memory (`mem0ai` / structured memory store):** Persists compact thesis snapshots, watchpoints, and historical metric baselines per ticker and user, so follow-up runs weeks later automatically diff new SEC filings against what the agent previously believed.

---

## Architecture Overview

```text
User Query ("Re-evaluate MSFT CapEx vs FCF thesis after latest 10-Q")
   │
   ├─► 1. Memory Recall (Mem0)
   │      Retrieves prior watchpoints: "2026-Q2 watch: MSFT CapEx/OCF hit 38%; check if FCF margin < 28%"
   │
   ├─► 2. Live Verification (Streamable HTTP MCP → SEC EDGAR XBRL)
   │      Calls `get_company_financials(ticker="MSFT")` & `get_recent_filings(form="4")`
   │
   ├─► 3. Deterministic Thesis Diff
   │      Compares exact XBRL numbers against recalled baseline (zero LLM math)
   │
   └─► 4. Memory Commit (Mem0)
          Stores updated Q3 baseline + new watchpoint for next quarter
```

Notice a critical design rule: **never store raw 80-page SEC filings inside conversational memory, and never let the LLM compute financial ratios in its head.** Live MCP tools supply exact XBRL numbers; the memory layer stores *decisions, thresholds, and longitudinal theses*.

---

## Prerequisites

You will need Python 3.11+ and three packages:

```bash
pip install httpx mem0ai openai
```

You will also need:
- An LLM API key (OpenAI, Gemini OpenAI-compatible endpoint, or local Ollama) for Mem0's memory extraction and synthesis;
- A free [Apify API token](https://console.apify.com/account/integrations) (includes \$5/month free usage, enough for ~1,000 SEC XBRL queries) to call the hosted `sec-edgar-earnings-mcp` Streamable HTTP endpoint—or any compatible SEC MCP server.

---

## Step 1: Calling a Stateless Streamable HTTP MCP Server from Python

Under the Streamable HTTP specification, a stateless MCP server (`json_response=True`) accepts standard JSON-RPC 2.0 `tools/call` POST requests directly over HTTPS—no subprocess management or SSE connection juggling required.

Create `sec_mcp_client.py`:

```python
import os
import json
import httpx

SEC_MCP_URL = "https://krelve--sec-edgar-earnings-mcp.apify.actor/mcp"


class SecEdgarMcpClient:
    """Lightweight JSON-RPC 2.0 client for a stateless Streamable HTTP MCP server."""

    def __init__(self, api_token: str | None = None) -> None:
        token = api_token or os.environ["APIFY_TOKEN"]
        self._headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        }

    def call_tool(self, name: str, arguments: dict) -> dict:
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {"name": name, "arguments": arguments},
        }
        with httpx.Client(timeout=25.0) as client:
            resp = client.post(SEC_MCP_URL, headers=self._headers, json=payload)
            resp.raise_for_status()
            body = resp.json()

        if "error" in body:
            raise RuntimeError(f"MCP error: {body['error']}")

        content = body.get("result", {}).get("content", [])
        for block in content:
            if block.get("type") == "text":
                try:
                    return json.loads(block["text"])
                except json.JSONDecodeError:
                    return {"raw_text": block["text"]}
        return body.get("result", {})

    def list_tools(self) -> list[str]:
        payload = {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}
        with httpx.Client(timeout=15.0) as client:
            resp = client.post(SEC_MCP_URL, headers=self._headers, json=payload)
            resp.raise_for_status()
            tools = resp.json().get("result", {}).get("tools", [])
            return [t["name"] for t in tools]
```

Quick sanity check before wiring up memory:

```python
if __name__ == "__main__":
    sec = SecEdgarMcpClient()
    print("Available SEC tools:", sec.list_tools())
```

---

## Step 2: Designing High-Signal Financial Memories with Mem0

A common mistake when integrating `mem0ai` into domain agents is dumping the entire assistant response into `memory.add()`. That pollutes vector retrieval with polite filler phrases while burying numeric thresholds.

Instead, guide memory extraction with explicit **domain metadata** (`ticker`, `as_of_period`, `category="watchpoint"`) and custom instructions so Mem0 extracts falsifiable financial claims.

Create `financial_memory.py`:

```python
from mem0 import Memory

CUSTOM_MEMORY_PROMPT = """
Extract only concrete, falsifiable equity research observations:
1. Quantitative baselines (e.g., revenue growth %, gross/operating/FCF margin %, CapEx-to-OCF ratio) with their exact fiscal period.
2. Explicit watchpoints or red-line thresholds to verify in future 10-Q/10-K filings.
3. Material Form 4 insider buying/selling patterns or accounting red flags.
Ignore generic market commentary or boilerplate disclaimers.
"""


def build_research_memory() -> Memory:
    config = {
        "custom_fact_extraction_prompt": CUSTOM_MEMORY_PROMPT,
        "version": "v1.1",
    }
    return Memory.from_config(config)


def recall_ticker_context(memory: Memory, user_id: str, ticker: str, query: str) -> list[str]:
    results = memory.search(
        query=f"{ticker} {query}",
        user_id=user_id,
        filters={"ticker": ticker.upper()},
        limit=6,
    )
    items = results.get("results", results) if isinstance(results, dict) else results
    return [item["memory"] for item in items if isinstance(item, dict) and "memory" in item]


def commit_ticker_thesis(
    memory: Memory,
    user_id: str,
    ticker: str,
    period_label: str,
    analyst_notes: str,
) -> None:
    memory.add(
        messages=[{"role": "assistant", "content": analyst_notes}],
        user_id=user_id,
        metadata={
            "ticker": ticker.upper(),
            "period": period_label,
            "domain": "sec_edgar_forensics",
        },
    )
```

Filtering by `{"ticker": ticker.upper()}` prevents cross-ticker contamination—for example, making sure AMD's gross-margin watchpoint never bleeds into an NVIDIA recall query even though both share semiconductor terminology.

---

## Step 3: Deterministic Ratio Guardrails + Stateful Agent Loop

LLMs still occasionally fumble basis-point subtraction (`31.4% - 28.9%`). Whenever you evaluate a financial watchpoint, compute the delta in Python first and hand the verified delta table to the model.

Create `earnings_agent.py`:

```python
import json
from openai import OpenAI
from sec_mcp_client import SecEdgarMcpClient
from financial_memory import build_research_memory, recall_ticker_context, commit_ticker_thesis


def compute_capex_intensity(period_row: dict) -> dict:
    """Deterministic Python guardrail so the LLM never does mental division."""
    ocf = float(period_row.get("operating_cash_flow") or 0.0)
    capex = abs(float(period_row.get("capital_expenditures") or 0.0))
    rev = float(period_row.get("revenue") or 0.0)
    fcf = ocf - capex
    return {
        "period": period_row.get("period_end") or period_row.get("fiscal_period"),
        "revenue_usd": rev,
        "ocf_usd": ocf,
        "capex_usd": capex,
        "fcf_usd": fcf,
        "capex_to_ocf_pct": round((capex / ocf) * 100, 2) if ocf > 0 else None,
        "fcf_margin_pct": round((fcf / rev) * 100, 2) if rev > 0 else None,
    }


def run_quarterly_check(user_id: str, ticker: str, focus_question: str) -> str:
    sec = SecEdgarMcpClient()
    memory = build_research_memory()
    llm = OpenAI()

    # 1. Recall prior theses and watchpoints for this ticker
    prior_memories = recall_ticker_context(memory, user_id, ticker, focus_question)

    # 2. Pull live SEC EDGAR XBRL financials + recent Form 4 filings via MCP
    financials = sec.call_tool(
        "get_company_financials",
        {"ticker": ticker.upper(), "timeframe": "quarterly", "limit": 4},
    )
    filings = sec.call_tool(
        "get_recent_filings",
        {"ticker": ticker.upper(), "forms": ["10-Q", "10-K", "4"], "limit": 8},
    )

    periods = financials.get("periods", [])
    verified_ratios = [compute_capex_intensity(p) for p in periods[:4]]

    # 3. Synthesize thesis audit grounded strictly on XBRL facts + prior memory
    system_prompt = (
        "You are a forensic equity research assistant. Compare the recalled prior "
        "watchpoints against the newly retrieved SEC EDGAR XBRL metrics. "
        "Never invent numbers outside the provided JSON. End with 1-2 explicit, "
        "falsifiable watchpoints for the next fiscal quarter."
    )
    user_payload = json.dumps(
        {
            "ticker": ticker.upper(),
            "question": focus_question,
            "recalled_prior_watchpoints": prior_memories,
            "verified_xbrl_cashflow_ratios": verified_ratios,
            "recent_sec_filings": filings,
        },
        indent=2,
    )

    completion = llm.chat.completions.create(
        model="gpt-4.1-mini",
        temperature=0.1,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_payload},
        ],
    )
    report = completion.choices[0].message.content or ""

    # 4. Persist updated baseline & watchpoints for next quarter
    latest_period = verified_ratios[0]["period"] if verified_ratios else "latest"
    commit_ticker_thesis(memory, user_id, ticker, str(latest_period), report)
    return report


if __name__ == "__main__":
    # Session 1: Seed an initial watchpoint
    mem = build_research_memory()
    commit_ticker_thesis(
        mem,
        user_id="analyst_01",
        ticker="MSFT",
        period_label="baseline-note",
        analyst_notes=(
            "Watchpoint on MSFT: AI infrastructure CapEx exceeded 35% of Operating Cash Flow. "
            "Verify in upcoming quarters whether Free Cash Flow margin holds above 27.0%."
        ),
    )

    # Session 2: Run live SEC XBRL audit against stored memory
    output = run_quarterly_check(
        user_id="analyst_01",
        ticker="MSFT",
        focus_question="Did CapEx intensity compress FCF margin below our 27% watchpoint?",
    )
    print(output)
```

---

## Pitfalls We Learned to Avoid in Production

1. **Storing un-dated facts in memory:** `"Gross margin is 74.5%"` becomes poison six months later if the extracted fact drops the fiscal period (`FY26 Q2`). Always enforce period labels in both your `custom_fact_extraction_prompt` and `metadata`.
2. **Mixing GAAP units across amendments:** Companies occasionally restate prior quarters in subsequent 10-Q comparative columns. Always sort XBRL facts by `filed` date descending for the same `(fy, fp)` key so your agent reads the restated figure rather than the superseded one.
3. **Unscoped semantic search:** Without metadata scoping (`filters={"ticker": ticker}`), vector similarity alone will retrieve memories from competitors in the same sector whenever thresholds look numerically similar.

---

## Wrapping Up

Pairing **stateless Streamable HTTP MCP servers** (for real-time, authoritative external data) with a **scoped persistent memory layer** gives agents genuine longitudinal reasoning without bloating token budgets. The MCP server stays pure, cacheable, and multi-tenant; the memory layer carries the evolving analytical state that makes an agent useful over months instead of minutes.

*Explore the live SEC EDGAR MCP schema and 10 sibling web-data MCP servers in [iKrelve/krelve-mcp-servers](https://github.com/iKrelve/krelve-mcp-servers).*
