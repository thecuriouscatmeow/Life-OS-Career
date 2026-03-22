# Career OS

A personal career management system. Notion is the authoritative data layer, SQLite is a portable mirror, and Claude Code slash commands are the automation interface.

---

## What it does

| Feature | Status | Description |
|---|---|---|
| Achievement catalog | ✅ Live | Structured STAR-format records of professional accomplishments |
| Job tracking | ✅ Live | Import postings from URLs, track status, deadlines, and narrative angles |
| Resume generation | ✅ Live | Select achievements by relevance → tailored `resume.json` → LaTeX → PDF |
| CRM | ✅ Live | Track networking contacts, log interactions, auto-schedule follow-ups |
| Daily brief | ✅ Live | One command shows your full job search priority list for the day |
| Portfolio generation | ✅ Live | Select achievements → portfolio JSON (Next.js-ready) + LaTeX → PDF |
| Analytics | ⬜ Phase 5 | Track resume effectiveness and response rates |

---

## Setup

### 1. Install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[latex]"
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env — set NOTION_TOKEN (from notion.so/my-integrations)
# The Notion database IDs are pre-filled in .env.example
```

### 3. Initialize the database

```bash
python scripts/init_sqlite.py
```

### 4. Seed achievements (optional — skip if syncing from Notion)

```bash
python scripts/seed_achievements.py
```

---

## Everyday workflow

### Morning check-in

Run once each morning to see everything that needs attention today:

```
/today-todo
```

This produces a prioritized list covering:
- **CRM overdue** — contacts you haven't reached out to within their relationship threshold (recruiters: 7 days, hiring managers: 5 days, peers: 14 days, mentors: 21 days, referrals: 10 days). Thresholds shorten automatically when you have an active job in process with that contact (e.g. interviewing → 2 days).
- **Interview prep** — all jobs currently in `interviewing` status
- **Offer decisions** — all jobs with `offer` status
- **Upcoming deadlines** — applications due within 5 days
- **Stale applications** — applied 14+ days ago with no status change
- **Stale preparing** — spent 7+ days in preparing without applying

### Logging a contact interaction

After any email, call, or meeting with a networking contact:

```
/update-crm
```

Claude will ask for the contact's name and what happened, then:
1. Finds the contact by name (case-insensitive partial match)
2. Appends the interaction to their log
3. Auto-schedules the next follow-up date based on relationship type and active job stage
4. Syncs the update to Notion

### Importing a job posting

```
/import-job <url>
```

Parses the posting, extracts company, role, requirements, and deadline, validates against schema, and writes to both SQLite and Notion Job Tracker.

### Generating a tailored resume

```
/create-resume
```

Claude will ask which job you're targeting, then:
1. Selects the most relevant achievements from your catalog (by tag overlap and impact score)
2. Groups them by role
3. Produces `resume_variants/<variant-name>/resume.json` and `resume.tex`
4. Upload the `.tex` file to Overleaf to generate the PDF

### Generating a portfolio

```
/create-portfolio
```

Claude will ask which persona/angle to use, then:
1. Selects achievements from your catalog and splits them into two buckets:
   - **Experience** — roles listed in `portfolio_config.experience_companies` (Medjeex, Ayla, ECOWELL by default), with a one-line italic context per role
   - **Projects** — everything else (freelance work, research, side projects), each with a narrative overview derived from the achievement's situation/task
2. Produces `portfolio_variants/<variant-name>/portfolio.json` — flat JSON consumable directly by a Next.js site
3. Optionally renders `portfolio.tex` for Overleaf → PDF

### Syncing Notion → SQLite

All data is authoritative in Notion. Run this after editing anything in Notion directly:

```bash
python -c "from src.notion_sync import sync_all; sync_all()"
```

---

## Slash command reference

| Command | When to use |
|---|---|
| `/today-todo` | Morning — see all job search priorities for the day |
| `/update-crm` | After any contact with a networking connection |
| `/import-job <url>` | When you find a job worth tracking |
| `/create-resume` | When applying to a specific role |
| `/create-portfolio` | When building or refreshing your web portfolio |
| `/new-adr` | After any significant architectural decision |
| `/update-status` | End of any dev session |
| `/update-research` | After decisions are made or options evaluated |

---

## CRM — how follow-up scheduling works

Follow-up thresholds by relationship type (default, days since last contact):

| Relationship | Default threshold |
|---|---|
| Hiring manager | 5 days |
| Recruiter | 7 days |
| Referral | 10 days |
| Peer | 14 days |
| Mentor | 21 days |

When a contact is linked to an active job, the threshold shortens automatically:

| Job stage | Override threshold |
|---|---|
| Offer | 1 day |
| Interviewing | 2 days |
| Applied | 4 days |
| Preparing | 5 days |

A contact is flagged overdue if either: (a) their explicit `follow_up_date` has passed, or (b) their last logged interaction exceeds their effective threshold.

---

## Resume generation — how achievement selection works

1. Each achievement has `tags` (e.g. `python`, `ml-ops`, `cost-reduction`) and an `impact_score` (1–10)
2. When you run `/create-resume`, you describe the target role
3. Claude selects achievements with the highest tag overlap to the role's requirements, weighted by impact score
4. Achievements are grouped by employer role in the output

LaTeX templates live in `templates/resume/v1/`. To use a new design, create `templates/resume/v2/` — never edit existing version folders.

---

## Portfolio generation — how it works

1. Achievements are split into two pools:
   - **Experience** — companies listed in `portfolio_config.experience_companies` in `data/personas/default.json`; each role gets a one-line `context` string (configured in `portfolio_config.experience_contexts`)
   - **Projects** — everything else; overview text is derived from the achievement's `situation`/`task` fields
2. When you run `/create-portfolio`, Claude builds both pools, assembles `portfolio.json`, and validates it against `schemas/portfolio.schema.json`
3. The JSON output is flat and directly consumable by a Next.js site — no transformation needed
4. LaTeX rendering is optional (same pipeline as resume — renders `portfolio.tex` for Overleaf)

To add a new experience context or reclassify a company as a project showcase, edit `data/personas/default.json` → `portfolio_config`.

---

## Project structure

```
Career/
├── src/                      # Python modules (importable)
│   ├── crm.py                # CRM CRUD + follow-up scheduling
│   ├── daily_brief.py        # Daily job search priority aggregator
│   ├── job_parser.py         # Job posting URL parser
│   ├── notion_sync.py        # Notion → SQLite sync (all tables)
│   ├── portfolio_builder.py  # Portfolio JSON generation
│   ├── resume_builder.py     # Achievement selection + LaTeX rendering
│   ├── schema_validator.py
│   └── utils.py
├── scripts/                  # Standalone CLI scripts
│   ├── init_sqlite.py        # Create the SQLite database
│   ├── init_notion_dbs.py
│   ├── seed_achievements.py
│   ├── render_resume.py      # Resume → LaTeX CLI
│   ├── render_portfolio.py   # Portfolio → LaTeX CLI
│   ├── test_crm_e2e.py
│   └── test_portfolio_e2e.py
├── schemas/                  # JSON Schema definitions (validate before every write)
├── data/                     # Style guide, tag canon, persona definitions
├── db/                       # SQLite schema + database (career.db gitignored)
├── templates/                # Jinja2 LaTeX templates (resume, portfolio, cover letter)
├── resume_variants/          # Generated resume output (gitignored)
├── portfolio_variants/       # Generated portfolio output (gitignored)
└── docs/                     # Project tracking (STATUS, RESEARCH, CHANGELOG, ADRs)
```

---

## Key conventions

- **Notion is authoritative.** All human editing happens in Notion. SQLite is a read-only mirror.
- **Tags** must be lowercase and hyphenated: `machine-learning`, not `Machine Learning`.
- **All data is validated** against JSON schemas in `schemas/` before any write.
- **Never commit** `.env`, `career.db`, or files in `data/source/`.
- **Commits** follow conventional commit format: `feat:`, `fix:`, `docs:`, `refactor:`, `chore:`.

---

## Development tracking

| File | Purpose |
|---|---|
| `docs/INDEX.md` | Navigation map — read first each session |
| `docs/STATUS.md` | Current phase, resume point, blockers |
| `docs/RESEARCH.md` | Decisions, findings, open questions |
| `docs/CHANGELOG.md` | Append-only audit log |
| `docs/KNOWN_ISSUES.md` | Ongoing bugs, workarounds |
| `docs/DEPENDENCY_MAP.md` | Component → files → phases |
| `docs/adrs/ADR_TIMELINE.md` | Architectural decision log |

**Current status:** Phase 4 complete (4/4). Next: Phase 5 — Analytics.
