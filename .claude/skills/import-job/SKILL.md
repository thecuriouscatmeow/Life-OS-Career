---
name: import-job
description: Import a job posting from a URL into Notion and SQLite via structured subagent pipeline
arguments:
  - name: url
    description: URL of the job posting to import
    required: true
---

# Import Job Posting — v2

Import a job posting via Firecrawl scrape → structured subagent extraction → user review gate → SQLite + Notion write.

**No inline LLM judgment in main context.** All synthesis routes through named subagents. Schema validation is mandatory before any write.

## Steps

### Step 1 — Scrape the job URL

Run Firecrawl CLI:
```bash
mkdir -p .firecrawl && npx -y firecrawl-cli@latest scrape "<url>" --only-main-content --wait-for 3000 -o .firecrawl/job-scrape.md
```

If auth fails: `npx -y firecrawl-cli@latest login --browser`, then retry.
If scrape returns empty content (< 200 chars): skip to Step 1b.

**Step 1b — Fallback: manual paste**
Ask: "Scrape failed. Paste the job description text:" — use the pasted text as the markdown input for Step 2.

### Step 2 — Dispatch `job-parse-extract` subagent (Sonnet)

Dispatch the `job-parse-extract` subagent. Read `.firecrawl/job-scrape.md` and pass its full contents as `scraped_markdown`.

Expected output schema:
```json
{
  "company": "string",
  "title": "string", 
  "location": "string|null",
  "employment_type": "string|null",
  "seniority": "string|null",
  "salary_min": "number|null",
  "salary_max": "number|null",
  "salary_currency": "string",
  "description": "string",
  "requirements": ["string"],
  "preferred_qualifications": ["string"],
  "raw_tags": ["string"],
  "posted_date": "string|null",
  "application_url": "string|null"
}
```

**Validation:** `company` and `title` must be non-empty strings. If missing: re-dispatch with diff hint. Max 2 retries. If still missing after 2 retries: ask user to provide company name and title manually, then continue.

### Step 3 — Dispatch `tag-canonicaliser` subagent (Haiku)

Dispatch the `tag-canonicaliser` subagent with:
- `raw_tags`: the `raw_tags` array from Step 2 output
- `tag_canon`: read `data/tag_canon.json` (key→value alias map)

Expected output: `{"canonical_tags": ["string"]}` — lowercase, hyphenated, deduplicated.

### Step 4 — Company linkage

Query SQLite:
```python
import sqlite3
conn = sqlite3.connect('db/career.db')
company = conn.execute(
    "SELECT id, name FROM companies WHERE lower(name) = lower(?)",
    [job_data["company"]]
).fetchone()
conn.close()
```

- **Found:** Use existing company_id. Note: "Linked to existing company: {name}".
- **Not found:** Run `/research-company {company_name}` to create the anchor record, then re-query.

### Step 5 — Dispatch `archetype-selector` subagent (Haiku)

Dispatch the `archetype-selector` subagent with:
- `job_tags`: canonical_tags from Step 3
- `job_title`: title from Step 2
- `seniority`: seniority from Step 2
- `archetypes`: read all files from `data/archetypes/*.json`, pass as array of {id, name, priority_tags, description}

Output: `{archetype_id, archetype_name, confidence, reasons}`. Store as **preliminary suggestion** — not committed to DB until `/create-resume`.

### Step 6 — User review gate

Present a summary table:

| Field | Value |
|---|---|
| Company | {company} |
| Title | {title} |
| Location | {location} |
| Seniority | {seniority} |
| Employment Type | {employment_type} |
| Tags | {canonical_tags joined by ", "} |
| Archetype (preliminary) | {archetype_name} ({confidence:.0%} confidence) |
| Salary | {salary_min}–{salary_max} {salary_currency} or "Not stated" |

Ask: **"Does this look right? Type corrections or press Enter to save."**

Apply any corrections. If tags are corrected, re-run `tag-canonicaliser` on the new tags.

### Step 7 — Save to SQLite and Notion

**SQLite write:**
```python
from src.job_parser import parse_job_manual
from src.utils import save_json, get_project_root
import json

job_data = parse_job_manual(
    company=company_name,
    title=title,
    url=url,
    description=description,
    tags=canonical_tags,
    location=location,
    requirements=requirements,
    preferred_qualifications=preferred_qualifications,
    job_id=None,  # auto-generated
)
jobs_dir = get_project_root() / "data" / "jobs"
jobs_dir.mkdir(parents=True, exist_ok=True)
save_json(job_data, jobs_dir / f"job-{job_data['id'][:8]}.json")
print(job_data['id'])
```

**Notion write:** Use `mcp__plugin_Notion_notion__notion-create-pages` with database ID from `NOTION_JOB_TRACKER_DB_ID` in `.env`.

Property mapping:
- `Title` (title): "{title} @ {company}"
- `Company` (rich_text): company name
- `Location` (rich_text): location
- `URL` (url): original job URL
- `Status` (select): "bookmarked"
- `Tags` (multi_select): canonical_tags list
- `Notes` (rich_text): description (first 500 chars) + " [job_id: {id}]"

Store the returned Notion page ID for the sync_metadata record.

### Step 8 — Optional narrative selection

Dispatch the `narrative-selector` subagent with:
- `job`: {title, description, tags: canonical_tags}
- `archetype_name`: from Step 5
- `company`: {name, size_signal: "unknown"} (update if company research found size)
- `narratives`: read all `data/narratives/*.json` as array
- `achievement_categories`: query `SELECT DISTINCT category FROM achievements` from SQLite

Present the suggested narrative:
> **Suggested narrative:** {narrative_name}
> "{narrative_text}"

Ask: **"Use this narrative, provide your own, or skip? [use/custom/skip]"**
- `use`: save `narrative_angle = narrative_text` to local JSON
- `custom`: ask user to paste their angle, save it
- `skip`: leave narrative_angle empty

### Step 9 — Report

```
✅ Job imported successfully
   Job ID: {job_data['id'][:8]}
   Notion: {notion_page_url}
   Local:  data/jobs/job-{id[:8]}.json
   Tags:   {canonical_tags joined by ", "}
   Narrative: {narrative_angle[:80] + "..." if narrative_angle else "Not set"}

Next step: /create-resume --job_id={job_data['id']} to generate a tailored resume
```

## Error Handling

| Error | Action |
|---|---|
| Scrape empty | Step 1b fallback — manual paste |
| Subagent schema invalid after 2 retries | Halt, show errors, ask user for direction |
| Company not found after /research-company | Create minimal company record manually, warn user |
| Notion MCP unavailable | Save locally only, note in report |
| SQLite write fails | Show full error, ask user to fix and retry |
