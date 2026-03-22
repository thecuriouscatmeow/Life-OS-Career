# Career OS — Software Requirements Specification

**Version:** 1.0
**Date:** 2026-03-09
**Status:** Phase 1 (MVP)

---

## 1. Introduction

### 1.1 Purpose
Career OS is a personal career management system that automates job application workflows, resume tailoring, networking CRM, and portfolio generation. It uses Notion as the primary human-facing data layer, SQLite as a portable mirror, and Claude Code skills as the automation interface.

### 1.2 Scope
The system manages the full job-search lifecycle:
- **Achievement cataloging** — structured inventory of professional accomplishments
- **Job tracking** — import postings, track application status, deadlines
- **Resume generation** — select achievements by relevance, produce tailored resumes
- **CRM** — track networking contacts, follow-ups, referrals
- **Portfolio generation** — curate project showcases for web presentation
- **Analytics** — track resume effectiveness, response rates

### 1.3 Definitions
| Term | Definition |
|---|---|
| Achievement | A structured record of a professional accomplishment with quantified impact |
| Persona | A role-specific lens (e.g., "Backend Engineer", "ML Engineer") that filters achievements |
| Tag | A normalized keyword (skill, domain, tool) used for filtering and matching |
| Variant | A generated resume/portfolio tailored to a specific job or persona |
| CRM Contact | A networking contact with interaction history and follow-up schedule |
| Narrative Angle | A story arc connecting achievements to a target role's requirements |

### 1.4 System Context
- **User:** Single user (job seeker)
- **Data authority:** Notion (human-editable, relational)
- **Data mirror:** SQLite (portable, scriptable, future-proof)
- **Automation:** Claude Code skills (slash commands) + standalone Python scripts
- **Resume output:** LaTeX → PDF (via Overleaf)
- **Portfolio output:** Next.js/React website (Phase 4)

---

## 2. Overall Description

### 2.1 System Architecture

```
┌─────────────────────────────────────────────────┐
│                   User Interface                 │
│  ┌──────────┐  ┌──────────┐  ┌──────────────┐  │
│  │  Notion   │  │  Claude   │  │  Python CLI  │  │
│  │  (edit)   │  │  Code     │  │  (scripts)   │  │
│  └────┬──────┘  └────┬──────┘  └──────┬───────┘  │
│       │              │               │           │
│  ┌────▼──────────────▼───────────────▼───────┐  │
│  │              Python Backend                │  │
│  │  ┌────────┐ ┌────────┐ ┌────────────────┐ │  │
│  │  │ Notion │ │ Schema │ │ Resume/Portfolio│ │  │
│  │  │ Sync   │ │ Valid. │ │ Builder        │ │  │
│  │  └────────┘ └────────┘ └────────────────┘ │  │
│  └────────────────────┬──────────────────────┘  │
│                       │                          │
│  ┌────────────────────▼──────────────────────┐  │
│  │              Data Layer                    │  │
│  │  ┌────────┐ ┌────────┐ ┌──────────────┐  │  │
│  │  │ Notion │ │ SQLite │ │ JSON Schemas │  │  │
│  │  │  DBs   │ │  .db   │ │ + Data Files │  │  │
│  │  └────────┘ └────────┘ └──────────────┘  │  │
│  └───────────────────────────────────────────┘  │
└─────────────────────────────────────────────────┘
```

### 2.2 Data Flow
1. **Notion → SQLite** (manual sync via `src/notion_sync.py`)
   - Notion is authoritative; SQLite is a read mirror
   - Sync is one-directional until reliability is proven
2. **Job Import:** URL → `src/job_parser.py` → validated JSON → Notion page
3. **Resume Build:** Persona + Job → achievement selection → `resume.json` → `.tex`
4. **CRM:** Contact interactions → Notion CRM DB → follow-up scheduling

### 2.3 User Characteristics
- Technical user comfortable with CLI, Python, LaTeX
- Primary interaction via Claude Code slash commands
- Manual Notion editing for data curation

---

## 3. Functional Requirements

### 3.1 Achievement Management (FR-ACH)

**FR-ACH-01:** Store achievements with the following fields:
- `id` (UUID)
- `title` (string, required)
- `situation` (string) — STAR context
- `task` (string) — STAR task
- `action` (string, required) — what the user did
- `result` (string, required) — quantified outcome
- `tags` (array of strings) — normalized skill/domain tags
- `category` (enum: technical, leadership, communication, process, research)
- `impact_score` (integer 1-10) — self-assessed significance
- `date_range` (object: start, end) — when this occurred
- `company` (string)
- `role` (string)
- `bullet_variants` (array of strings) — pre-written resume bullet options
- `evidence_links` (array of strings) — URLs to supporting artifacts
- `created_at`, `updated_at` (ISO 8601 timestamps)

**FR-ACH-02:** Validate all achievement records against `schemas/achievement.schema.json`.

**FR-ACH-03:** Support filtering achievements by tags, category, company, role, date range, and impact score.

**FR-ACH-04:** Support bulk import from existing JSON files (`data/source/portfolio.json`, `data/source/resume.json`).

### 3.2 Job Tracking (FR-JOB)

**FR-JOB-01:** Parse job posting URLs to extract:
- `company` (string)
- `title` (string)
- `location` (string)
- `url` (string)
- `description` (string) — full posting text
- `requirements` (array of strings)
- `preferred_qualifications` (array of strings)
- `salary_range` (object: min, max, currency)
- `tags` (array of strings) — extracted skill tags
- `posted_date` (ISO 8601)
- `deadline` (ISO 8601, nullable)

**FR-JOB-02:** Track application status with enum:
`bookmarked → preparing → applied → interviewing → offer → accepted → rejected → withdrawn`

**FR-JOB-03:** Store application metadata:
- `applied_date` (ISO 8601)
- `resume_variant_id` (reference)
- `cover_letter_path` (string)
- `referral_contact_id` (reference to CRM, nullable)
- `notes` (string)
- `follow_up_dates` (array of ISO 8601)
- `narrative_angle` (string) — the story connecting user to this role

**FR-JOB-04:** Validate all job records against `schemas/job_application.schema.json`.

### 3.3 Resume Generation (FR-RES)

**FR-RES-01:** Select achievements relevant to a target job based on:
- Tag overlap between achievements and job requirements
- Persona filter (role-specific lens)
- Impact score weighting
- Category distribution (ensure variety)

**FR-RES-02:** Generate `resume.json` conforming to `schemas/resume_version.schema.json` containing:
- Selected achievements with chosen bullet variants
- Header info (name, contact, links)
- Education, certifications
- Skills summary (derived from selected achievement tags)
- Metadata (target job reference, persona used, generation timestamp)

**FR-RES-03:** Render `resume.json` → LaTeX using Jinja2 templates (Phase 2).

**FR-RES-04:** Store each generated resume as a variant in `resume_variants/<variant_name>/`.

**FR-RES-05:** Apply style guide rules from `data/style/resume/style.json`:
- Maximum bullet count per role
- Preferred action verbs
- Formatting preferences
- Section ordering

### 3.4 CRM — Contact Relationship Management (FR-CRM, Phase 3)

**FR-CRM-01:** Store contacts with:
- Name, company, role, email, LinkedIn URL
- Relationship type (recruiter, hiring_manager, peer, mentor, referral)
- Interaction log (date, type, notes)
- Follow-up schedule
- Linked job applications

**FR-CRM-02:** Generate follow-up reminders based on:
- Days since last interaction
- Application status changes
- Scheduled follow-up dates

### 3.5 Daily Workflow (FR-WKF, Phase 3)

**FR-WKF-01:** Aggregate daily priorities from:
- Overdue CRM follow-ups
- Upcoming job deadlines
- Application status transitions needed
- Resume variants to create

### 3.6 Portfolio Generation (FR-PRT, Phase 4)

**FR-PRT-01:** Select and structure achievements/projects for web portfolio.
**FR-PRT-02:** Generate portfolio metadata for Next.js/React consumption.

### 3.7 Analytics (FR-ANL, Phase 5)

**FR-ANL-01:** Track per-variant: applications sent, responses received, interviews obtained.
**FR-ANL-02:** Identify high-performing achievement combinations.

---

## 4. Data Requirements

### 4.1 Notion Databases
| Database | Fields (Key) | Phase |
|---|---|---|
| Achievements | title, action, result, tags, category, impact_score, company, role | 1 |
| Job Tracker | company, title, status, url, applied_date, resume_variant, tags | 1 |
| Resume Versions | name, target_job, persona, achievement_ids, created_at | 1 |
| CRM Contacts | name, company, role, relationship_type, last_contact, follow_up | 3 |

### 4.2 SQLite Schema
Mirror of Notion databases with additional indices for query performance.
- Achievements table
- Job Tracking table
- Resume Versions table
- CRM Contacts table (Phase 3)
- Tags table (normalized)
- Achievement-Tag junction table

### 4.3 JSON Schemas
All data entering the system must validate against JSON Schema definitions in `schemas/`.
Validation is fail-fast: invalid data is rejected with human-readable error messages.

### 4.4 Local Data Files
- `data/source/` — user's raw input files (gitignored, personal data)
- `data/style/resume/style.json` — resume formatting preferences
- `data/tag_canon.json` — tag canonicalization dictionary (e.g., "JS" → "JavaScript")
- `data/personas/*.json` — persona definitions with tag weights and filters

---

## 5. Interface Requirements

### 5.1 Claude Code Skills (Slash Commands)

| Skill | Phase | Input | Output |
|---|---|---|---|
| `/create-resume` | 1 | persona, target job (optional) | `resume.json` in `resume_variants/` |
| `/import-job` | 1 | URL | Notion page + validated JSON |
| `/update-crm` | 3 | contact name + interaction | Notion CRM entry |
| `/today-todo` | 3 | (none) | prioritized action list |
| `/create-portfolio` | 4 | persona, project filter | portfolio metadata |

### 5.2 Standalone Scripts
| Script | Purpose |
|---|---|
| `scripts/init_sqlite.py` | Create SQLite DB from `db/schema.sql` |
| `scripts/init_notion_dbs.py` | Create Notion databases via API |
| `scripts/import_portfolio.py` | One-time import from `portfolio.json` |
| `scripts/import_resume.py` | One-time import from `resume.json` |

### 5.3 Notion MCP Integration
- Connection via stdio MCP server with `NOTION_TOKEN` environment variable
- Used for creating pages, querying databases, updating properties
- Notion is the authoritative data source

---

## 6. Non-Functional Requirements

### 6.1 Data Integrity
- All data validated against JSON Schema before storage
- SQLite foreign key constraints enforced
- Notion sync includes checksum verification

### 6.2 Portability
- SQLite database is a single file, easily backed up
- All configuration in dotfiles and JSON
- No external service dependencies beyond Notion API

### 6.3 Privacy
- `.env` and personal data files gitignored
- No data sent to external services except Notion (user's own workspace)
- Resume variants may contain personal info — user decides what to commit

### 6.4 Extensibility
- JSON Schema definitions allow adding fields without breaking existing data
- Persona system allows unlimited role-specific configurations
- Tag canonicalization supports evolving taxonomy
- LLM adapter interface (Phase 5) supports multiple providers

### 6.5 Performance
- SQLite queries should return in <100ms for typical dataset sizes (<10K records)
- Resume generation should complete in <30s including LLM calls
- Notion sync should handle full database refresh in <60s

---

## 7. Phasing Summary

| Phase | Name | Key Deliverable |
|---|---|---|
| 1 | MVP | Skeleton + `/import-job` + `/create-resume` (JSON only) |
| 2 | Data Population | Real data import + LaTeX rendering |
| 3 | Job Tracking + CRM | Full lifecycle + `/update-crm` + `/today-todo` |
| 4 | Portfolio + Website | `/create-portfolio` + Next.js site |
| 5 | Analytics + Multi-LLM | Effectiveness tracking + LLM adapter |

---

## 8. Acceptance Criteria

### Phase 1
- [ ] `python scripts/init_sqlite.py` creates `db/career.db` with correct tables
- [ ] Notion MCP tools visible in `/mcp`
- [ ] `/import-job <url>` creates Notion page with extracted fields
- [ ] `/create-resume` produces validated `resume.json`

### Phase 2
- [ ] All achievements from source JSONs visible in Notion + SQLite
- [ ] `/create-resume` produces `resume.json` + `resume.tex` that compiles on Overleaf
- [ ] At least one complete resume variant in `resume_variants/`

### Phase 3
- [ ] `/update-crm "Name"` creates/updates Notion CRM entries
- [ ] `/today-todo` returns items when CRM/job follow-ups exist
- [ ] Tags normalized across all databases

### Phase 4
- [ ] `/create-portfolio` generates portfolio variant metadata
- [ ] Next.js site renders portfolio from generated data

### Phase 5
- [ ] Analytics dashboard shows per-variant performance
- [ ] LLM adapter supports at least two providers
