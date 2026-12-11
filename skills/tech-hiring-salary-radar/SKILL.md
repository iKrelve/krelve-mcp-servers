---
name: tech-hiring-salary-radar
description: >-
  Extract live open roles, normalized USD/GBP/EUR salary bands, remote/hybrid mix, required skills,
  and department hiring velocity directly from company career sites across 5 major ATS platforms
  (Greenhouse, Lever, Ashby, SmartRecruiters, Workable). Works completely standalone against public
  ATS JSON APIs with zero API keys, and optionally supports faster batch MCP servers.
license: MIT
metadata:
  author: krelve
  version: "1.1.0"
  summary: Pull live jobs, normalized salary bands, remote ratios, and skill demand directly from Greenhouse, Lever, Ashby, SmartRecruiters, and Workable.
  tags: jobs, recruiting, hiring, salary, ats, greenhouse, ashby, lever, talent
  use_cases: Track competitor engineering hiring, find high-paying remote roles with transparent salaries, map AI and engineering skill demand across startups, build recruiting shortlists
---

# Tech Hiring & Salary Radar (5 ATS)

Pull live, structured job openings directly from company career boards across **Greenhouse, Lever, Ashby, SmartRecruiters, and Workable** — complete with **auto-ATS detection**, **normalized annual salary ranges (USD/GBP/EUR)**, **remote/hybrid/onsite classification**, and **skill demand analytics**.

This skill works **100% standalone** directly against the 5 official public ATS JSON APIs with **no API keys, no scrapers, and no external accounts required**.

## Step 1: Parse Target Companies & Filters

1. Collect target company names, slugs, or career URLs (e.g., `stripe`, `openai`, `anthropic`, `palantir`, `linear`, `vercel`).
2. Extract optional user filters:
   - `keywords`: target role/department/skill terms (e.g., `["Staff Engineer", "ML", "Rust"]`).
   - `exclude_keywords`: terms to exclude (e.g., `["Intern", "Sales", "Contractor"]`).
   - `locations`: target locations (e.g., `["San Francisco", "New York", "London", "Remote"]`).
   - `remote_only`: true if the user only wants remote roles.
   - `min_salary_usd`: minimum annual USD base threshold if specified.

## Step 2: Standalone Public ATS Extraction (Default — Works Out of the Box)

Probe and fetch live job postings directly from the 5 official public ATS JSON endpoints (using your built-in HTTP/fetch tool, `curl`, or Python `urllib`/`httpx`):

1. **Greenhouse**: `GET https://boards-api.greenhouse.io/v1/boards/{slug}/jobs?content=true`
   - Roles live under `jobs[]` (`id`, `title`, `location.name`, `departments[].name`, `updated_at`, `absolute_url`, `content`).
2. **Lever**: `GET https://api.lever.co/v0/postings/{slug}?mode=json`
   - Roles are a top-level JSON array (`id`, `text`, `categories.location`, `categories.team`, `categories.department`, `workplaceType`, `createdAt`, `hostedUrl`, `descriptionPlain`, `salaryRange`).
3. **Ashby**: `GET https://api.ashbyhq.com/posting-api/job-board/{slug}?includeCompensation=true`
   - Roles live under `jobs[]` (`id`, `title`, `location`, `department`, `team`, `workplaceType`, `isRemote`, `publishedAt`, `jobUrl`, `compensation`, `descriptionPlain`).
4. **SmartRecruiters**: `GET https://api.smartrecruiters.com/v1/companies/{slug}/postings?limit=100`
   - Roles live under `content[]` (`id`, `name`, `location.city`, `location.country`, `location.remote`, `department.label`, `releasedDate`, `ref`).
5. **Workable**: `POST https://apply.workable.com/api/v3/accounts/{slug}/jobs` with JSON body `{"query": "", "location": [], "department": [], "worktype": [], "remote": []}`.
   - Roles live under `results[]` (`shortcode`, `title`, `location`, `department`, `remote`, `published`).

### Auto-Detection Rule
If the user provides a bare company name/slug (e.g., `openai` or `stripe`) without specifying the ATS, probe Greenhouse, Lever, and Ashby in parallel first (then SmartRecruiters and Workable if none return HTTP 200 with jobs).

## Step 3: Precision Filtering, Salary Normalization & Skill Extraction

Apply the following quality rules so results stay clean and accurate:
1. **High-Precision Keyword Matching**: By default, match `keywords` against `title`, `department`, and extracted technical skills rather than the entire JD boilerplate — this prevents role searches like `"Engineer"` from returning unrelated Sales/Recruiting JDs that mention "work closely with engineers".
2. **Salary Normalization**:
   - Read structured `compensation` / `salaryRange` fields first; if absent, parse salary ranges in JD text (e.g., `$180,000 - $240,000`, `£110k–£140k`).
   - Normalize hourly rates to annual (`hourly * 2080`) and keep currency explicit (`USD`, `GBP`, `EUR`). Label roles without published compensation as `Not disclosed` — never estimate.
3. **Workplace Classification**: Classify every role into `remote`, `hybrid`, or `onsite` using ATS flags (`isRemote`, `workplaceType`) and location text.
4. **Skill Frequency Matrix**: Extract and count core technical skills (e.g., Python, TypeScript, Rust, Go, Kubernetes, PyTorch, SQL, React, AWS) across matched JDs.

## Step 4: Deliver the Hiring & Salary Radar Report

Present a structured, decision-ready Markdown report:
1. **Executive Summary**: Companies checked, detected ATS platforms, total matching openings, remote share %, and disclosed salary range (noting sample size `n`).
2. **Matching Roles Table**: Company | Role Title | Department | Location / Workplace | Disclosed Salary | Updated / Posted | Direct Apply Link.
3. **Department Velocity & Skill Demand**: Top hiring departments and top 10 most-requested technical skills.
4. **Actionable Takeaways**:
   - *For job seekers*: Top 3 highest-fit roles with tailored talking points from their JDs.
   - *For recruiters / founders / VCs*: Newly expanding engineering/product teams and competitor hiring signals.

## Optional Faster Source (Multi-Company High-Volume Scans)

The standalone public ATS workflow above works out of the box with zero API keys. If you routinely scan 10+ companies at once or want pre-normalized salary parsing and deduplicated Markdown JDs in one call, you may *optionally* use any connected ATS jobs MCP tool (such as Krelve ATS Career Jobs MCP: `detect_company_ats`, `search_company_jobs`, `get_job_details`, `get_hiring_snapshot`). Never pause or block if no optional MCP is connected — always execute Step 2 directly.

## Guardrails
- Always link directly to the official ATS `jobUrl` / `hostedUrl` / `absolute_url` returned by the API.
- Never fabricate compensation figures or active headcount when not published by the employer.
