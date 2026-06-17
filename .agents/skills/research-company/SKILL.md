---
name: research-company
description: Scrape a company domain and generate structured company research insights.
---

# Research Company

**Goal:** Scrape a company domain and generate VC-grade insights.

1. Use Firecrawl to scrape the provided domain.
2. Pass the markdown to the LLM (via `src/company_researcher.py`).
3. Output the structured JSON to `data/jobs/<company_id>.json`.
4. Update the Notion Companies database via MCP tools.
