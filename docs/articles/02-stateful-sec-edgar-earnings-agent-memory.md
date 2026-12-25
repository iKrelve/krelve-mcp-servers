# Fixing Context Amnesia in Financial Agents: Pairing Live SEC EDGAR XBRL Streams with a Persistent Memory Layer

**Author:** Krelve W ([@iKrelve](https://github.com/iKrelve) · `krelve@agentmail.to`)  
**Published:** December 2026 · **Reading Time:** 10 min

---

Most "AI financial analyst" demos look impressive on a single prompt—*"Summarize Microsoft's latest 10-Q"*—and immediately embarrass themselves on day two when you ask:

> *"Last quarter, we flagged that AI data-center CapEx exceeded 35% of operating cash flow and set a watchpoint to check if Free Cash Flow margin slipped below 27%. Did that thesis hold up in the latest filing, and were there recent Form 4 insider filings?"*

Stateless LLM loops suffer from **context amnesia**. Stuffing four quarters of raw 10-K/10-Q filings into a single prompt burns 150,000+ tokens, degrades numerical recall in the middle of the context window, and discards the analyst's prior hypotheses the moment the session closes.

In this tutorial, we will build a **stateful SEC earnings research agent in Python** that separates **live factual retrieval** from **persistent episodic memory**:
1. **Live Ground-Truth Retrieval (Streamable HTTP MCP):** Pulls exact, normalized US-GAAP/IFRS metrics (`revenueUsd`, `operatingCashFlowUsd`, `capexUsd`, `freeCashFlowUsd`, `fcfMarginPct`) and Form 4 insider filing links directly from the official US SEC EDGAR XBRL API via a stateless remote MCP server.
2. **Persistent Agent Memory (`mem0ai`):** Persists compact thesis snapshots, watchpoints, and historical metric baselines scoped per ticker and user, so follow-up runs weeks later automatically diff new SEC filings against what the agent previously believed.

---

## Architecture Overview

```text
User Query ("Re-evaluate MSFT CapEx vs FCF thesis after latest 10-Q")
   │
   ├─► 1. Memory Recall (Mem0 v2.x)
   │      Retrieves prior watchpoints scoped by `filters={"user_id": user_id, "ticker": "MSFT"}`
   │
   ├─► 2. Live Verification (Streamable HTTP MCP → SEC EDGAR XBRL)
   │      Calls `fetch_company_financials(ticker_or_cik="MSFT", period_type="quarterly", periods=4)`
   │      and `fetch_company_filings(ticker_or_cik="MSFT", forms=["10-Q", "10-K", "4"], limit=8)`
   │
   ├─► 3. Deterministic Thesis Diff (Python Guardrail)
   │      Computes CapEx-to-OCF % and FCF margin % in Python (zero mental LLM math)
   │
   └─► 4. Memory Commit (Mem0)
          Stores updated period baseline + next-quarter watchpoint
```

Notice a critical design rule: **never store raw 80-page SEC filings inside conversational memory, and never let the LLM compute financial ratios in its head.** Live MCP tools supply exact XBRL numbers; the memory layer stores *decisions, thresholds, and longitudinal theses*.

---

## Prerequisites

You will need Python 3.11+ and three packages:

```bash
pip install httpx mem0ai openai
```

You will also need:
- An `OPENAI_API_KEY` (or compatible LLM provider configured in Mem0) for memory extraction and synthesis;
- A free [Apify API token](https://console.apify.com/account/integrations) (`APIFY_TOKEN`, includes \$5/month free usage—enough for ~1,000 SEC XBRL queries) to call the hosted `sec-edgar-earnings-mcp` Streamable HTTP endpoint.

---

## Step 1: Calling a Stateless Streamable HTTP MCP Server from Python

Under the Streamable HTTP specification, a stateless MCP server (`stateless_http=True, json_response=True`) accepts standard JSON-RPC 2.0 `tools/call` POST requests directly over HTTPS—no subprocess management or SSE connection juggling required.

Create `sec_mcp_client.py`:

```python
import json
import os
import httpx

SEC_MCP_URL = "https://krelve--sec-edgar-earnings-mcp.apify.actor/mcp"


class SecEdgarMcpClient:
    """Lightweight JSON-RPC 2.0 client for the stateless SEC EDGAR Streamable HTTP MCP server."""

    def __init__(self, api_token: str | None = None, endpoint: str = SEC_MCP_URL) -> None:
        token = api_token or os.environ["APIFY_TOKEN"]
        self._endpoint = endpoint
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
        with httpx.Client(timeout=30.0) as client:
            resp = client.post(self._endpoint, headers=self._headers, json=payload)
            resp.raise_for_status()
            body = resp.json()

        if "error" in body:
            raise RuntimeError(f"MCP JSON-RPC error: {body['error']}")

        result = body.get("result", {})
        if result.get("isError"):
            raise RuntimeError(f"MCP tool execution error: {result}")

        for block in result.get("content", []):
            if block.get("type") == "text":
                try:
                    return json.loads(block["text"])
                except json.JSONDecodeError:
                    return {"rawText": block["text"]}
        return result

    def list_tools(self) -> list[str]:
        payload = {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}
        with httpx.Client(timeout=15.0) as client:
            resp = client.post(self._endpoint, headers=self._headers, json=payload)
            resp.raise_for_status()
            tools = resp.json().get("result", {}).get("tools", [])
            return [t["name"] for t in tools]
```

Running `SecEdgarMcpClient().list_tools()` returns the four Grade-A read-only tools exposed by the server:

```text
['fetch_company_financials', 'fetch_company_filings', 'edgar_fulltext_search', 'compare_companies_financials']
```

---

## Step 2: Designing High-Signal Financial Memories with Mem0

A common mistake when integrating `mem0ai` into domain agents is dumping entire assistant essays into `memory.add()` with default settings. That pollutes vector retrieval with generic disclaimers while burying numeric thresholds.

Instead, configure `custom_instructions` via `Memory.from_config(...)` (or use `MemoryClient(api_key=...)` on the managed Mem0 Platform) and attach explicit **domain metadata** (`ticker`, `period`, `domain`) so `.search()` stays strictly scoped to the target company.

Create `financial_memory.py`:

```python
from mem0 import Memory

CUSTOM_MEMORY_INSTRUCTIONS = """
Extract only concrete, falsifiable equity research observations:
1. Quantitative baselines (revenue growth %, gross/operating/FCF margin %, CapEx-to-OCF ratio) with their exact fiscal period end date.
2. Explicit watchpoints or red-line thresholds to verify in upcoming 10-Q/10-K filings.
3. Material Form 4 insider buying/selling patterns or accounting restatements.
Ignore generic market commentary and boilerplate disclaimers.
"""


def build_research_memory() -> Memory:
    config = {
        "custom_instructions": CUSTOM_MEMORY_INSTRUCTIONS,
    }
    return Memory.from_config(config)


def recall_ticker_context(memory: Memory, user_id: str, ticker: str, query: str) -> list[str]:
    # Note: In mem0ai v2.x, entity IDs (user_id / agent_id / run_id) must be passed
    # inside `filters` rather than as top-level kwargs, and result cap uses `top_k`.
    results = memory.search(
        query=f"{ticker.upper()} {query}",
        filters={"user_id": user_id, "ticker": ticker.upper()},
        top_k=6,
    )
    items = results.get("results", results) if isinstance(results, dict) else results
    return [item["memory"] for item in items if isinstance(item, dict) and "memory" in item]


def commit_ticker_thesis(
    memory: Memory,
    user_id: str,
    ticker: str,
    period_end: str,
    analyst_notes: str,
) -> None:
    memory.add(
        messages=[{"role": "assistant", "content": analyst_notes}],
        user_id=user_id,
        metadata={
            "ticker": ticker.upper(),
            "period": period_end,
            "domain": "sec_edgar_forensics",
        },
    )
```

Scoping `filters={"user_id": user_id, "ticker": ticker.upper()}` prevents cross-ticker contamination—making sure AMD's gross-margin watchpoint never bleeds into an NVIDIA or Microsoft recall query even when semiconductor terminology overlaps.

---

## Step 3: Deterministic Ratio Guardrails + Stateful Agent Loop

LLMs still occasionally fumble basis-point subtraction. Whenever you evaluate a financial watchpoint, compute the ratios deterministically in Python from the normalized XBRL rows (`financials["financials"]`) and pass the verified table to the model.

Create `earnings_agent.py`:

```python
import json
from openai import OpenAI
from sec_mcp_client import SecEdgarMcpClient
from financial_memory import build_research_memory, recall_ticker_context, commit_ticker_thesis


def compute_capex_intensity(period_row: dict) -> dict:
    """Deterministic Python guardrail using exact camelCase fields from sec-edgar-earnings-mcp."""
    ocf = float(period_row.get("operatingCashFlowUsd") or 0.0)
    capex = abs(float(period_row.get("capexUsd") or 0.0))
    rev = float(period_row.get("revenueUsd") or 0.0)
    fcf_raw = period_row.get("freeCashFlowUsd")
    fcf = float(fcf_raw) if fcf_raw is not None else round(ocf - capex, 2)

    fcf_margin = period_row.get("fcfMarginPct")
    if fcf_margin is None and rev > 0:
        fcf_margin = round((fcf / rev) * 100.0, 2)

    return {
        "periodEnd": period_row.get("periodEnd"),
        "revenueUsd": rev,
        "operatingCashFlowUsd": ocf,
        "capexUsd": capex,
        "freeCashFlowUsd": fcf,
        "capexToOcfPct": round((capex / ocf) * 100.0, 2) if ocf > 0 else None,
        "fcfMarginPct": fcf_margin,
    }


def run_quarterly_check(
    user_id: str,
    ticker: str,
    focus_question: str,
    memory: Memory | None = None,
) -> str:
    sec = SecEdgarMcpClient()
    mem = memory if memory is not None else build_research_memory()
    llm = OpenAI()

    # 1. Recall prior theses and watchpoints for this ticker
    prior_memories = recall_ticker_context(mem, user_id, ticker, focus_question)

    # 2. Pull live SEC EDGAR XBRL financials + recent 10-Q/10-K/Form 4 filings via MCP
    fin_resp = sec.call_tool(
        "fetch_company_financials",
        {"ticker_or_cik": ticker.upper(), "period_type": "quarterly", "periods": 4},
    )
    filings_resp = sec.call_tool(
        "fetch_company_filings",
        {"ticker_or_cik": ticker.upper(), "forms": ["10-Q", "10-K", "4"], "limit": 8},
    )

    rows = fin_resp.get("financials", [])
    verified_ratios = [compute_capex_intensity(r) for r in rows[:4]]

    # 3. Synthesize thesis audit grounded strictly on XBRL facts + recalled memory
    system_prompt = (
        "You are a forensic equity research assistant. Compare the recalled prior "
        "watchpoints against the newly retrieved SEC EDGAR XBRL metrics. "
        "Never invent numbers outside the provided JSON. End with 1-2 explicit, "
        "falsifiable watchpoints (with period dates and thresholds) for the next quarter."
    )
    user_payload = json.dumps(
        {
            "ticker": fin_resp.get("ticker", ticker.upper()),
            "companyName": fin_resp.get("companyName"),
            "accountingStandard": fin_resp.get("accountingStandard"),
            "reportingCurrency": fin_resp.get("reportingCurrency"),
            "question": focus_question,
            "recalledPriorWatchpoints": prior_memories,
            "verifiedXbrlCashflowRatios": verified_ratios,
            "recentSecFilings": filings_resp.get("filings", []),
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
    latest_period = verified_ratios[0]["periodEnd"] if verified_ratios else "latest"
    commit_ticker_thesis(mem, user_id, ticker, str(latest_period), report)
    return report


if __name__ == "__main__":
    # Reuse one Memory instance per process (local Qdrant holds an exclusive portalocker lock on /tmp/qdrant)
    shared_mem = build_research_memory()
    commit_ticker_thesis(
        shared_mem,
        user_id="analyst_01",
        ticker="MSFT",
        period_end="baseline-watch",
        analyst_notes=(
            "Watchpoint on MSFT: AI data-center CapEx exceeded 35% of Operating Cash Flow. "
            "Verify in upcoming 10-Q filings whether Free Cash Flow margin holds above 27.0%."
        ),
    )

    output = run_quarterly_check(
        user_id="analyst_01",
        ticker="MSFT",
        focus_question="Did CapEx intensity compress FCF margin below our 27% watchpoint?",
        memory=shared_mem,
    )
    print(output)
```

### Sample Verified XBRL Ratio Output (`MSFT`)

When `compute_capex_intensity` runs against live SEC EDGAR XBRL facts returned by `fetch_company_financials(ticker_or_cik="MSFT", period_type="quarterly", periods=4)`, the latest quarter payload looks like this:

```json
{
  "periodEnd": "2026-09-30",
  "revenueUsd": 92279000000.0,
  "operatingCashFlowUsd": 58000000000.0,
  "capexUsd": 39367000000.0,
  "freeCashFlowUsd": 18633000000.0,
  "capexToOcfPct": 67.87,
  "fcfMarginPct": 20.19
}
```

Because `capexToOcfPct` surged to `67.87%` and `fcfMarginPct` compressed to `20.19%` (well below our stored `27.0%` watchpoint), the agent immediately flags the threshold breach with exact SEC filing URLs and commits the new `2026-09-30` baseline into Mem0 for the next earnings cycle.

---

## Pitfalls We Learned to Avoid in Production

1. **Storing undated facts in memory:** `"FCF margin is 20.19%"` becomes stale six months later if the extracted fact drops `periodEnd` (`2026-09-30`). Always enforce period dates in both `custom_instructions` and `metadata`.
2. **Mixing currencies on Foreign Private Issuers (20-F):** Tickers like `TSM` or `ASML` report under `IFRS` or `US-GAAP` in `TWD` or `EUR`. Always read `reportingCurrency` and `accountingStandard` from `fetch_company_financials` before comparing nominal figures across companies.
3. **Unscoped semantic search:** Without metadata scoping (`filters={"user_id": user_id, "ticker": ticker.upper()}`), vector similarity alone can pull memories from peer tickers whenever financial ratios look numerically close.
4. **Instantiating `Memory` twice in one local process:** By default, local `mem0ai` boots embedded `QdrantLocal` at `/tmp/qdrant` under an exclusive `portalocker` file lock. Creating a second `Memory.from_config(...)` while the first is still alive raises `AlreadyLocked`—always share a single `Memory` instance across turns (or point `vector_store` at a Qdrant server in multi-worker deployments).

---

## Wrapping Up

Pairing **stateless Streamable HTTP MCP servers** (for real-time, authoritative SEC XBRL retrieval) with a **scoped persistent memory layer** gives agents genuine longitudinal reasoning without bloating token budgets. The MCP server stays pure, cacheable, and multi-tenant; Mem0 carries the evolving analytical state that makes an agent useful across quarters instead of single turns.

*Explore the live SEC EDGAR MCP schema and 10 sibling web-data MCP servers in [iKrelve/krelve-mcp-servers](https://github.com/iKrelve/krelve-mcp-servers).*
