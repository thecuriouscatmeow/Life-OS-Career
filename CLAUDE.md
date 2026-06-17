# Career OS — Project Instructions

## Project Overview
Career OS is a personal career management system. Notion is the primary data layer, SQLite is the portable mirror, and Claude Code skills are the automation interface.

## Personal Context & Stable URLs
- **Candidate Name:** Saahil Basak
- **Email:** saahilbasak@gmail.com
- **Phone:** +91 90512 62211
- **Stable Resume URL:** `https://saahilbasak.vercel.app/resume`
- **Stable Portfolio URL:** `https://saahilbasak.vercel.app`
- **LinkedIn Profile:** `https://linkedin.com/in/saahilbasak`
- **GitHub Profile:** `https://github.com/thecuriouscatmeow`

## Key Conventions

### Data Authority
- **Notion is authoritative.** All human edits happen in Notion.
- **SQLite is a read mirror.** Sync direction: Notion → SQLite only.
- **JSON Schema validates all data** before it enters any store.

### File Organization
- `src/` — Python modules (importable, no `if __name__` blocks except for testing)
- `scripts/` — Standalone Python scripts (have `if __name__` blocks, run from CLI)
- `schemas/` — JSON Schema definitions (all data must validate)
- `data/` — Local data files (source files gitignored, config files committed)
- `templates/` — LaTeX/HTML templates for rendering
- `resume_variants/` — Generated resume output (one folder per variant)
- `infra_docs/` — System documentation (SRS, setup guides, status, changelog)

### Python Style
- Python 3.11+
- Use type hints on all function signatures
- Use `pathlib.Path` for file paths, not string concatenation
- Use `python-dotenv` to load `.env` — never hardcode tokens
- Use `jsonschema` for validation — always validate before write
- Imports: stdlib → third-party → local (separated by blank lines)
- Error messages should be human-readable and actionable

### Notion MCP
- Access Notion via MCP tools — available as `mcp__plugin_Notion_notion__notion-*` in Claude Code
- Connected via the **Notion plugin** (not a manual integration token) — no `NOTION_TOKEN` needed in `.env`
- Database IDs stored in `.env` (e.g., `NOTION_ACHIEVEMENTS_DB_ID`) for Python scripts that use `notion-client`
- `.mcp.json` is present but not the active connection method — plugin handles auth

### Schema Validation
- Every data object must validate against its JSON Schema before being written
- Schemas live in `schemas/` with naming convention `<entity>.schema.json`
- Use `src/schema_validator.py` for all validation calls
- Validation errors should list all failures, not just the first one

### Resume Generation
- Achievements are selected based on tag overlap, persona filter, and impact score
- Output goes to `resume_variants/<variant_name>/resume.json`
- LaTeX rendering produces `.tex` alongside `.json` via `render_latex()` — see below
- Style preferences come from `data/style/resume/style.json`

### LaTeX Rendering (`src/resume_builder.py`)
- **`render_latex(template_type, data, output_path, template_version="v1")`** — renders a Jinja2 LaTeX template with data, writes `.tex` to `output_path`
  - `template_type`: `"resume"` | `"portfolio"` | `"cover_letter"`
  - `data`: dict matching the template's `required_data_keys` (see `templates/<type>/v1/meta.json`)
  - `output_path`: destination `.tex` file (e.g. `resume_variants/my-variant/resume.tex`)
- **`latex_escape(text)`** — escapes plain-text strings for LaTeX; call on simple fields (name, company, location) but NOT on pre-formatted bullet strings that already contain `\textbf{}`, `\href{}`, etc.
- **Jinja2 delimiters** (LaTeX-safe, avoids `{}` conflicts): `(((var)))` for variables, `((* block *))` for logic, `((# comment #))` for comments
- **Template versioning**: templates live at `templates/<type>/v<N>/`. To redesign, create a new version folder — never edit an existing version. Each version has a `meta.json` with required/optional keys.
- **Rule**: generation time = data in, `.tex` out. No design decisions during generation. All design lives in the template.

### Tags
- All tags must be lowercase, hyphenated (e.g., `machine-learning`, not `Machine Learning`)
- Canonical tag mapping in `data/tag_canon.json`
- Always canonicalize tags before comparison or storage

### Git Practices
- Never commit `.env`, `career.db`, or files in `data/source/`
- Commit schemas, scripts, src modules, templates, and config files
- Use conventional commits: `feat:`, `fix:`, `docs:`, `refactor:`, `chore:`

### Environment Variables
In `.env`:
- `NOTION_ACHIEVEMENTS_DB_ID` — `eb570f80-f99f-4116-8967-5eba1f544750`
- `NOTION_JOB_TRACKER_DB_ID` — `2d0f1d7c-ef16-4f29-9797-041e4ff8136d`
- `NOTION_RESUME_VERSIONS_DB_ID` — `c0ee4677-50be-4cd9-9de4-be204e4e0dbb`
- `NOTION_CRM_DB_ID` — Phase 3
- `NOTION_TOKEN` — only needed if switching to direct API / `notion-client` SDK

## Running the System
```bash
# Activate virtual environment
source .venv/bin/activate

# First-time setup
python scripts/init_sqlite.py        # Create SQLite database
python scripts/init_notion_dbs.py    # Create Notion databases (already done via MCP plugin)

# Sync Notion → SQLite
python -c "from src.notion_sync import sync_all; sync_all()"

# Skills (via Claude Code)
/import-job <url>                     # Import a job posting
/create-resume                        # Generate a resume variant
```

## Current Phase
**Phase 1 — MVP**: Skeleton + data foundation + core automation skills.
See `docs/STATUS.md` for detailed progress (canonical). `infra_docs/STATUS.md` is superseded.

## Documentation & Tracking System

This project uses a 3-dimension tracking system. Always consult it.

**Before starting any work session:**
1. Read `docs/INDEX.md` (navigation map)
2. Read `docs/STATUS.md` (current phase, resume point, blockers)
3. Read `docs/adrs/ADR_TIMELINE.md` (what was decided + what it affects)
4. Read `docs/DEPENDENCY_MAP.md` if touching any non-trivial component
5. For planning/decisions context: read `docs/RESEARCH.md`

**Before ending any significant work session:**
- Run `/update-status` to sync development docs
- Run `/update-research` if any decisions or findings came up this session

**When context approaches token limit:**
- Run `/update-status` BEFORE the conversation compacts
- Run `/update-research` if decisions were made

**For a status report:** Read `docs/STATUS.md` only.
**For planning context:** Read `docs/RESEARCH.md` only.
**For audit trail:** Read `docs/CHANGELOG.md`.

## Slash Command Reference

| Command | When to run | Purpose |
|---|---|---|
| `/update-status` | End of any dev session / context limit approaching | Syncs STATUS, CHANGELOG, phase files, KNOWN_ISSUES, memory |
| `/update-research` | After decisions made, options evaluated, or research discussed | Syncs RESEARCH.md, DEPENDENCY_MAP |
| `/revise-plan` | After plan is updated with new phases or significant restructuring | Archives old plan, creates new phase files, updates INDEX |
| `/new-adr` | After any significant architectural decision | Creates local ADR file with auto-incremented ID |

## Tracking Conventions
- Task symbols: `✅` done · `🔄` in progress · `⬜` not started · `⏳` waiting on user
- Changelog: one line per atomic change, `[DATE] Ph{N} St{N} — description | files`
- Phase files are the source of truth for task status
