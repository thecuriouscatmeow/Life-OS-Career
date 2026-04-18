---
name: import-job
description: Import a job posting from a URL into Notion and local storage
arguments:
  - name: url
    description: URL of the job posting to import
    required: true
---

# Import Job Posting

Import a job posting from a URL using Firecrawl for scraping and Claude for structured extraction.

## Steps

### 1. Scrape the job URL with Firecrawl

```bash
mkdir -p .firecrawl && npx -y firecrawl-cli@latest scrape "<url>" --only-main-content --wait-for 3000 -o .firecrawl/job-scrape.md
```

If the command fails (not authenticated), run:
```bash
npx -y firecrawl-cli@latest login --browser
```
Then retry the scrape.

### 2. Extract structured data from the scraped markdown

Read `.firecrawl/job-scrape.md` and extract the following fields using your LLM understanding of the content — do NOT use regex or pattern matching:

| Field | What to extract |
|---|---|
| `company` | Employer / company name |
| `title` | Exact job title |
| `location` | City + country; "Remote" if fully remote; "Hybrid - City" if hybrid |
| `description` | Full job description prose (first 5000 chars) |
| `requirements` | Array of required qualification bullets (strings) |
| `preferred_qualifications` | Array of preferred / nice-to-have bullets (strings) |
| `tags` | Skill/tech keywords — lowercase, hyphenated (e.g. `langchain`, `rag`, `python`) |
| `salary_range` | `{"min": N, "max": N, "currency": "USD"}` or `null` if not stated |
| `job_id` | Extracted from the URL (e.g. `naukri_bh3Mpa0t`, `cutshort_bh3Mpa0t`). If not easily extractable, generate a short string derived from domain and path. |

For tags — go beyond the explicit key skills listed. Also extract tools, frameworks, and methodologies mentioned in the body of the description.

### 3. Fallback: manual entry

If the scrape fails or returns empty content, ask the user for:
- Company name
- Job title
- Location
- Paste of the job description text

Then extract tags from the pasted description.

### 4. Review with user

Show a summary table of extracted data:
- Company, title, location
- Tags (comma-separated)
- Whether requirements and preferred qualifications were found

Ask: "Does this look right? Correct anything before I save."

Apply any corrections the user provides.

### 5. Validate and save locally

Create `data/jobs/` if it doesn't exist. Run Python to validate and save:

```python
import sys
sys.path.insert(0, '.')
from src.job_parser import parse_job_manual
from src.utils import save_json, get_project_root
from pathlib import Path

job_data = parse_job_manual(
    company="<company>",
    title="<title>",
    url="<url>",
    description="<description>",
    tags=["<tag1>", "<tag2>"],
    location="<location>",
    requirements=["<req1>", "<req2>"],
    preferred_qualifications=["<pref1>"],
    job_id="<job_id>",
)

jobs_dir = get_project_root() / "data" / "jobs"
jobs_dir.mkdir(parents=True, exist_ok=True)
save_json(job_data, jobs_dir / f"job-{job_data['id'][:8]}.json")
print(job_data['id'])
```

Capture the printed `id` for use in the next steps.

### 6. Create Notion page in Job Tracker

Use `mcp__plugin_Notion_notion__notion-create-pages` to create a page in the Job Tracker database.

- Database ID: read `NOTION_JOB_TRACKER_DB_ID` from `.env` (value: `2d0f1d7c-ef16-4f29-9797-041e4ff8136d`)
- No auth token needed — Notion MCP uses the plugin connection

Property mapping:

| Notion property | Type | Value |
|---|---|---|
| `Title` | title | `"<title> @ <company>"` |
| `Company` | rich_text | company name |
| `Location` | rich_text | location |
| `userDefined:URL` | url | original job URL |
| `Status` | select | `"bookmarked"` |
| `Tags` | multi_select | list of tag strings (mapped to available Notion options) |
| `Notes` | rich_text | first 500 chars of description + job_id |
| `Narrative Angle` | rich_text | user's narrative angle (optional — ask user if they have one) |

### 7. Sync to SQLite

If `src/notion_sync.py` is available and `.env` contains `NOTION_TOKEN`, run:

```python
from src.notion_sync import sync_all
sync_all()
```

If sync fails due to missing token, skip silently and note it in the report.

### 8. Ask for narrative angle (optional)

Ask: **"What's your narrative angle for this role?"** — the story that connects your background to this specific position.

If the user provides one:
- Save to local JSON: update the `narrative_angle` field in `data/jobs/job-<id[:8]>.json`
- Save to Notion: update the `Narrative Angle` property on the Job Tracker page via `mcp__plugin_Notion_notion__notion-update-page`

### 9. Report results

Tell the user:
- ✅ Notion page created (include the page link)
- 📁 Local JSON saved to `data/jobs/job-<id[:8]>.json`
- 🏷️ Tags extracted: (list them)
- 📖 Narrative angle saved (if provided)
- Suggest next step: `/create-resume` to generate a tailored resume for this job

## Error Handling

- **URL unreachable / scrape empty** → fall back to manual entry (Step 3)
- **Notion MCP unavailable** → skip Notion step, save locally only, inform user
- **Validation error** → show all schema errors to the user, ask them to correct the data
- **SQLite sync fails** → skip, note in report; sync can be run manually later

## Environment

- Project root: `/Users/thecuriousbox/Life_OS/Career`
- `.env` contains database IDs — load with `python-dotenv`
- Notion auth is handled by the Notion plugin — **no `NOTION_TOKEN` needed** for MCP calls
- Firecrawl output lives in `.firecrawl/` (gitignored)


### Company-Centric Architecture Updates
- Query if the company exists in the local SQLite `companies` table.
- If it exists, link the new Job Tracker page via Relation ID.
- If it does not exist, trigger `/research-company` first to establish the anchor record, then associate the job.
