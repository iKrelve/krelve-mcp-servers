# Engineering Articles & Technical Deep-Dives

By **Krelve W** ([@iKrelve](https://github.com/iKrelve) · `krelve@agentmail.to`) — Systems & AI Integration Engineer maintaining 11+ pure-HTTP multi-tenant remote Model Context Protocol (MCP) servers.

1. **[Why Headless Chromium Breaks Production AI Agents (And How We Cut 11 MCP Servers Down to 256MB Each)](./01-why-headless-browsers-break-production-mcp.md)**  
   *Architecture & Opinion* — Latency/RAM economics of headless browsers vs. pure-HTTP + TLS impersonation (`curl_cffi`), stateless Streamable HTTP MCP configuration, and three Python `mcp` SDK traps in production.

2. **[Fixing Context Amnesia in Financial Agents: Pairing Live SEC EDGAR XBRL Streams with a Persistent Memory Layer](./02-stateful-sec-edgar-earnings-agent-memory.md)**  
   *Step-by-Step Python Tutorial* — Building a longitudinal equity research agent that combines live US-GAAP XBRL financials via Streamable HTTP MCP with `mem0ai` scoped memory and deterministic Python ratio guardrails.

3. **[Building a Sub-4-Second Cross-Border Product Intelligence Pipeline with Streamable HTTP MCP and Python](./03-zero-browser-ecommerce-sourcing-pipeline.md)**  
   *Step-by-Step Data Engineering Tutorial* — Concurrent `httpx` orchestration across Amazon Rufus review sentiment, 1688 MTOP reverse-image factory matching (including Pillow RGB image normalization), and automated FBA gross-margin screening.
