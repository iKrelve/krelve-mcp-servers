"""Minimal Python Streamable HTTP MCP client for Krelve Studio servers."""

import asyncio
import json
import os
import httpx

MCP_URL = os.getenv("KRELVE_MCP_URL", "https://krelve--sec-edgar-earnings-mcp.apify.actor/mcp")
APIFY_TOKEN = os.environ["APIFY_TOKEN"]


async def call_mcp(tool_name: str, arguments: dict) -> dict:
    headers = {
        "Authorization": f"Bearer {APIFY_TOKEN}",
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    }
    async with httpx.AsyncClient(timeout=30.0) as client:
        # 1. Initialize MCP session
        init = await client.post(
            MCP_URL,
            headers=headers,
            json={
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2025-03-26",
                    "capabilities": {},
                    "clientInfo": {"name": "krelve-example", "version": "1.0.0"},
                },
            },
        )
        init.raise_for_status()
        session_id = init.headers.get("mcp-session-id")
        if session_id:
            headers["mcp-session-id"] = session_id

        # 2. Call tool
        resp = await client.post(
            MCP_URL,
            headers=headers,
            json={
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/call",
                "params": {"name": tool_name, "arguments": arguments},
            },
        )
        resp.raise_for_status()
        return resp.json() if resp.headers.get("content-type", "").startswith("application/json") else {"raw": resp.text}


if __name__ == "__main__":
    result = asyncio.run(call_mcp("get_company_financials", {"ticker_or_cik": "NVDA", "periods": 3}))
    print(json.dumps(result, indent=2)[:1500])
