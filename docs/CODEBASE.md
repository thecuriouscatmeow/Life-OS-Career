# Codebase Map
> Flat reference: what every file does. Read this when you need to know where something lives.
> Last updated: 2026-04-23

---

## src/ — Python modules (importable, no `__main__` blocks)

| Module | What it does |
|---|---|
| `schema_validator.py` | `validate(data, schema_name)` — validates any dict against `schemas/<name>.schema.json`; raises with all errors listed |
| `resume_builder.py` | Core resume engine: `fetch_achievements()` (archetype-weighted), `group_by_role()` (FK joins, date-sort), `derive_skills()`, `build_resume()`, `render_latex()`, `bold_apply()` Jinja2 filter, `latex_escape()`, `prepare_template_data()` |
| `resume_auditor.py` | `audit_resume(resume, job_tags)` — 6-point rule-based check (generic title, skills dump, unsegmented skills, wrong chronological order, empty projects, raw fallback bullets) |
| `notion_sync.py` | `sync_all()` — pulls Notion → SQLite for all tables; individual functions: `sync_companies()`, `sync_roles()`, `sync_achievements()`, `sync_bullet_variants()`, `sync_archetypes()`, `sync_narratives()`, `sync_jobs()`, `sync_resume_versions()`, `sync_crm_contacts()` |
| `job_parser.py` | `parse_job_posting(url_or_text)` — extracts structured job fields (title, company, description, requirements) from raw text |
| `crm.py` | `create_contact()`, `find_contact_by_name()`, `log_interaction()`, `set_follow_up()`, `get_overdue_followups()` — CRM operations against SQLite + Notion |
| `daily_brief.py` | `get_daily_brief()` — aggregates overdue follow-ups + job deadlines/stale statuses for `/today-todo` |
| `portfolio_builder.py` | `build_portfolio()` — selects and enriches achievements/projects for portfolio output; produces JSON for Next.js and LaTeX |
| `company_researcher.py` | `analyze_company_markdown(markdown)` — extracts structured company insights (product, culture, tech stack, signals) from scraped web markdown |
| `utils.py` | `canonicalize_tag(tag)` — normalises raw tags via `data/tag_canon.json`; misc shared helpers |

---

## scripts/ — CLI tools (have `__main__`, run directly)

| Script | What it does | Key args |
|---|---|---|
| `init_sqlite.py` | Creates `db/career.db` from `db/schema.sql` — run once on setup | — |
| `init_notion_dbs.py` | Creates all Notion databases via MCP — run once on setup | — |
| `migrate_v2.py` | Idempotent v2 migration: creates roles, bullet_variants, archetypes, narratives, benchmarks tables; backfills role_id FKs and bullet_variant rows from legacy columns; parity-checks before marking safe to drop | — |
| `seed_achievements.py` | Bulk-inserts achievements into SQLite from cached Notion data — workaround for MCP-only setups without NOTION_TOKEN | — |
| `seed_archetypes.py` | Upserts `data/archetypes/*.json` + `data/narratives/*.json` into SQLite | `--archetypes`, `--narratives`, `--dry-run` |
| `render_tex.py` | Renders a named resume variant to `.tex` via `resume_builder.render_latex()` | `<variant_name>` |
| `render_resume.py` | Full build: SQLite achievements → `resume.json` → `.tex`; copies logo for Overleaf | `--persona`, `--variant` |
| `render_portfolio.py` | Builds portfolio variant: JSON for Next.js + LaTeX rendering | `--variant` |
| `validate_template.py` | Checks `templates/resume/v1/resume.tex.j2` for common Jinja2/LaTeX errors | `--template` |
| `benchmark.py` | Runs 5 quality metrics (audit score, bullet density, role count, skills count, ATS coverage) on one or all resume variants; stores results in `benchmarks` table; detects regressions vs stored baseline | `[variant_names]`, `--baseline`, `--no-tags`, `--json` |
| `test_render.py` | Step 19 manual e2e: SQLite → resume.json → resume.tex (smoke test for render pipeline) | — |
| `test_crm_e2e.py` | Step 27 e2e: create_contact → log_interaction → set_follow_up → Notion sync | — |
| `test_portfolio_e2e.py` | Phase 4 e2e: build_portfolio → schema validate → render | — |
| `test_notion_sync.py` | Unit test for `sync_companies()` with mock Notion client | — |
| `test_researcher.py` | Unit test for `analyze_company_markdown()` | — |

---

## .claude/skills/ — User-facing slash commands

| Skill | Trigger | What it does |
|---|---|---|
| `import-job` | `/import-job <url>` | Scrapes job URL → dispatches 3 subagents (job-parse-extract, tag-canonicaliser, company-research-synth) → inserts job + company into SQLite + Notion → suggests archetype |
| `create-resume` | `/create-resume --job_id=<id>` | Loads job + archetype → scores achievements → picks/generates bullet variants → assembles resume.json → audits → renders .tex → persists resume_versions |
| `create-cover-letter` | `/create-cover-letter --job_id=<id>` | Uploads resume PDF to Vercel Blob → dispatches outreach-message-gen → validates char counts → per-message Accept/Revise loop → updates Notion status |
| `update-crm` | `/update-crm` | Finds contact → logs interaction → sets follow-up date → checks overdue → syncs to Notion |
| `today-todo` | `/today-todo` | Shows daily priorities: overdue follow-ups, job deadlines, stale applications |
| `create-portfolio` | `/create-portfolio` | Builds portfolio variant from SQLite → renders JSON + LaTeX |
| `research-company` | `/research-company <name>` | Scrapes company site → dispatches company-research-synth → stores insights |
| `add-achievement` | `/add-achievement` | Guided flow to capture a new achievement with STAR format → validates → writes to Notion + SQLite |
| `import-job` | `/import-job` | (see above) |
| `new-adr` | `/new-adr` | Creates `docs/adrs/ADR-NNN-<slug>.md` with next ID; appends row to ADR_TIMELINE.md |
| `checkpoint` | `/checkpoint` | Dumps plain-text session state summary for context hand-off |

---

## .claude/subagents/ — Cold subagents with JSON I/O contracts

| Subagent | Model | What it does |
|---|---|---|
| `job-parse-extract` | Sonnet | Raw job posting markdown → structured JSON (title, company, description, requirements, seniority, tags) |
| `tag-canonicaliser` | Haiku | Raw tag list + alias map → deduplicated canonical tag list |
| `company-research-synth` | Sonnet | Scraped company markdown → structured insights (product, culture, tech stack, red/green flags) |
| `archetype-selector` | Haiku | Job tags + title + available archetypes → best-match archetype name + confidence score |
| `narrative-selector` | Sonnet | Job details + archetype + available narratives → ranked narrative selection + optional draft angle |
| `bullet-variant-picker` | Haiku | Achievement + job context + existing bullet variants → pick best variant_id or flag none_suitable |
| `bullet-variant-generator` | Sonnet | Achievement + archetype + ATS keywords → new bullet text + bold_spans + ats_keywords (to insert into bullet_variants) |
| `resume-auditor-v2` | Haiku | Resume dict + job tags + archetype → score (0–1) + warnings list + pass/fail |
| `ats-bolding-check` | Haiku | Bullet text + bold_spans → coherence check (spans are meaningful ATS terms, not filler) |
| `outreach-message-gen` | Sonnet | Job + narrative + archetype + contacts → portal cover letter + LinkedIn messages (≤300 chars) + emails |

---

## schemas/ — JSON Schema definitions (validate before every write)

| Schema | Covers |
|---|---|
| `achievement.schema.json` | Achievement record — title, action, result, tags, impact_score, role_id FK |
| `role.schema.json` | Role record — title, company_id FK, start/end dates, employment_type |
| `bullet_variant.schema.json` | Bullet variant — achievement_id FK, text, bold_spans, archetype_tags, ats_keywords, tone |
| `archetype.schema.json` | Archetype — name, priority_tags, tag_weights, skill_categories |
| `narrative.schema.json` | Narrative — name, narrative_text, trigger_conditions, ats_keyword_bank |
| `benchmark.schema.json` | Benchmark run — skill_name, run_id, audit_score, passed, inputs_hash |
| `job_application.schema.json` | Job record — title, company, description, tags, archetype_id, narrative_id, status |
| `resume_version.schema.json` | Generated resume — header, experience (bullets as string or {text, bold_spans}), skills, education, archetype_id, narrative_id |
| `crm_contact.schema.json` | CRM contact — name, company, role, interactions, follow_up_date |
| `portfolio.schema.json` | Portfolio variant — projects, experience highlights, metadata |
| `template.schema.json` | Template metadata — required_data_keys, optional_data_keys, version |

---

## data/ — Config and seed data (committed; source files gitignored)

| Path | What it contains |
|---|---|
| `data/archetypes/backend-systems.json` | Archetype: priority_tags, tag_weights, skill_categories for backend/distributed-systems roles |
| `data/archetypes/ai-engineering.json` | Archetype: ML/model training/MLOps roles |
| `data/archetypes/ai-pipelines.json` | Archetype: GenAI/LLM/RAG/agentic pipeline roles |
| `data/narratives/cross-stack-builder.json` | Narrative: transferable patterns across stacks |
| `data/narratives/ai-engineer-pivot.json` | Narrative: pivoting into AI/ML from backend background |
| `data/narratives/early-employee.json` | Narrative: high-ownership, 0→1 company-building experience |
| `data/narratives/ic-to-lead.json` | Narrative: growing from IC into technical leadership |
| `data/narratives/product-minded-engineer.json` | Narrative: engineering decisions driven by user/business outcomes |
| `data/personas/default.json` | Saahil Basak — header, education, priority_tags, min_impact_score, portfolio_config |
| `data/personas/product_engineer.json` | Alternate persona for product-focused applications |
| `data/style/resume/style.json` | Resume style guide — max_roles, max_bullets_per_role, max_tech_per_role, font prefs |
| `data/brand/brand.json` | Brand colors, logo paths, tagline |
| `data/tag_canon.json` | Alias → canonical tag map (e.g. `"ML" → "machine-learning"`) |
| `data/jobs/` | Cached job JSON blobs (gitignored) |

---

## templates/ — Jinja2 LaTeX templates (versioned; never edit existing versions)

| Path | What it renders |
|---|---|
| `templates/resume/v1/resume.tex.j2` | Resume — handles both plain-string and `{text, bold_spans}` dict bullets via `((* if bullet is string *))` branch; uses `bold_apply()` filter |
| `templates/resume/v1/meta.json` | Required/optional data keys for resume template |
| `templates/portfolio/v1/` | Portfolio LaTeX template |
| `templates/cover_letter/v1/` | Cover letter LaTeX template |

---

## db/

| Path | What it contains |
|---|---|
| `db/schema.sql` | Full DDL for all tables: achievements, roles, companies, bullet_variants, tags, job_tracking, job_tags, resume_versions, archetypes, narratives, benchmarks, crm_contacts, sync_metadata |
| `db/career.db` | SQLite database — gitignored; recreate with `init_sqlite.py` + `migrate_v2.py` + `seed_*.py` |
