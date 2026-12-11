---
name: tech-hiring-salary-radar
description: >-
  Extract live open roles, normalized USD/GBP/EUR salaries, remote/hybrid mix, required skills, and
  department hiring velocity directly from company career sites across 5 major ATS platforms
  (Greenhouse, Lever, Ashby, SmartRecruiters, Workable) using Krelve ATS Career Jobs MCP. Delivers
  a structured Hiring & Compensation Intelligence Report for job seekers, recruiters, and VCs.
license: MIT
metadata:
  author: krelve
  version: "1.0.0"
  summary: Pull live jobs, normalized salary bands, remote ratios, and skill demand straight from Greenhouse, Lever, Ashby, SmartRecruiters, and Workable.
  tags: jobs, recruiting, hiring, salary, ats, greenhouse, ashby, lever, mcp
  use_cases: Track competitor engineering hiring, find high-paying remote roles with transparent salaries, map AI/LLM skill demand across top startups, build recruiting pipelines
---

# Tech Hiring & Salary Radar (5 ATS)

Pull live, structured job openings straight from company career boards across **Greenhouse, Lever, Ashby, SmartRecruiters, and Workable** — complete with **auto-ATS detection**, **normalized annual salary ranges (USD/GBP/EUR)**, **remote/hybrid/onsite classification**, **extracted technical skills**, and **clean Markdown JDs**.

## Prerequisites (1-Click Remote MCP — Free $5/mo Apify Tier)

This skill uses the **Krelve ATS Career Jobs MCP** (`io.github.iKrelve/ats-career-jobs-mcp`), a direct pure-HTTP JSON API Streamable HTTP MCP server hosted on Apify Standby (no stale job aggregators, no browser bloat).

- **Option 1 — 1-Click OAuth (Recommended, no manual key pasting):**
  ```bash
  claude mcp add --transport http krelve-ats-jobs "https://mcp.apify.com?tools=krelve/ats-career-jobs-mcp"
  ```
- **Option 2 — Direct Low-Latency Standby Endpoint (`mcp.json` for Cursor / Windsurf / Claude Desktop):**
  ```json
  {
    "mcpServers": {
      "krelve-ats-jobs": {
        "type": "streamable-http",
        "url": "https://krelve--ats-career-jobs-mcp.apify.actor/mcp",
        "headers": {
          "Authorization": "Bearer YOUR_APIFY_TOKEN"
        }
      }
    }
  }
  ```
- **Apify Store Page:** https://apify.com/krelve/ats-career-jobs-mcp

If the MCP tools below are not yet connected in the user's current session, display the 1-click setup command above and ask the user to connect it before running the query.

## Workflow

When the user asks to find open roles at target tech companies, benchmark salaries, track a competitor's hiring roadmap, or map in-demand skills:

### Step 1: Parse Target Companies & Filters
1. Extract target company names, slugs, or career URLs (e.g., `stripe`, `openai`, `anthropic`, `palantir`, `linear`, `vercel`, `https://boards.greenhouse.io/stripe`).
2. Extract optional filters:
   - `keywords` (precision-matched against title, department, and skills by default so `"Engineer"` will not return false-positive Sales roles)
   - `exclude_keywords` (e.g., `["Intern", "Sales"]`)
   - `locations` (e.g., `["San Francisco", "New York", "London", "Remote"]`)
   - `remote_only`: `true` if user wants remote-only roles
   - `min_salary_usd`: minimum annual USD compensation threshold if specified

### Step 2: Detect ATS & Fetch Live Openings
- If the user wants a high-level hiring velocity & department breakdown for a company first, call `get_hiring_snapshot`.
- To pull filtered roles across one or more companies, call `search_company_jobs` with the exact filters from Step 1 (keep `include_description: false` for fast wide scans of 50+ roles; call `get_job_details` on shortlisted roles for full Markdown JDs and skill breakdowns).
- If a company's ATS provider is unknown, pass the bare slug (e.g., `"anthropic"`) or call `detect_company_ats` — the server automatically probes Greenhouse, Lever, Ashby, SmartRecruiters, and Workable in parallel.

### Step 3: Analyze Hiring & Compensation Signals
From the returned structured roles, compute:
1. **Compensation Benchmarks**: Min / Median / Max base salary across roles that disclose salary bands (always note sample size `n` and currency).
2. **Department & Strategic Focus**: Top hiring departments (e.g., AI/Infra vs GTM/Sales vs Security) — reveals where a competitor is investing headcount.
3. **Workplace Policy Mix**: Exact count & share of `remote`, `hybrid`, and `onsite` roles.
4. **Top Technical Skills**: Frequency-ranked skills extracted from matched JDs (e.g., Python, Rust, Kubernetes, PyTorch, TypeScript).

### Step 4: Deliver the Hiring & Salary Radar Report
Present a clean, decision-ready output:
1. **Executive Summary**: Total matching roles across companies, detected ATS providers, remote share, and disclosed salary range.
2. **Top Matching Roles Table**: Company | Role Title | Department | Location / Workplace | Disclosed Salary | Posted Date | Direct Apply Link.
3. **Compensation & Skill Demand Breakdown**: Salary band percentiles (where disclosed) + top 10 most-requested skills.
4. **Strategic Signal / Next Step**:
   - *For job seekers*: Top 3 highest-fit roles with tailored application talking points from their JDs.
   - *For recruiters / founders / VCs*: Competitor hiring spikes and newly opened product/geo teams.

## Guardrails
- Never invent salary figures for roles where the employer did not publish compensation; clearly label them `Not disclosed`.
- Always link directly to the official company ATS `jobUrl` returned by the tool.
