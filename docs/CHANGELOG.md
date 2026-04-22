# Changelog
> Append-only. One line per atomic change. Newest entries at top.
> Format: `[DATE] Ph{N} St{N} — description | files`
> When file exceeds 200 lines: move entries older than 3 months to CHANGELOG_archive.md

---

## 2026-04-22 (session 10)
[2026-04-22] Ph5 St32-43 — complete Career OS v2 rebuild: v2 data model, subagent library, archetypes/narratives, skill rewrites, bold_apply filter | scripts/migrate_v2.py, schemas/, src/notion_sync.py, src/resume_builder.py, templates/resume/v1/resume.tex.j2
[2026-04-22] Ph5 misc — create versioned branches: v1-March2026 (pre-merge), v2-April2026 (post-merge) | git
[2026-04-22] Ph5 St35-36 — add 10 subagent prompt files with Sonnet/Haiku model assignments | .claude/subagents/
[2026-04-22] Ph5 St37-38 — seed 3 archetypes + 5 narratives as JSON data files | data/archetypes/, data/narratives/
[2026-04-22] Ph5 St39-41 — rewrite import-job, create-resume, create-cover-letter skills (subagent-driven, no inline LLM) | .claude/skills/
[2026-04-22] Ph5 St42-43 — add bold_apply() Jinja2 filter + template branch for dict bullets with bold_spans | src/resume_builder.py, templates/resume/v1/resume.tex.j2

## 2026-03-11 (session 9)
[2026-03-11] Ph4 St28 — Portfolio data model: schemas/portfolio.schema.json + portfolio_config added to data/personas/default.json | schemas/portfolio.schema.json, data/personas/default.json
[2026-03-11] Ph4 St29 — Created src/portfolio_builder.py: build_portfolio(), _split_experience_projects(), _build_project_entries(), _enrich_experience_entries() | src/portfolio_builder.py
[2026-03-11] Ph4 St30 — Created /create-portfolio skill | .claude/skills/create-portfolio/SKILL.md
[2026-03-11] Ph4 St31 — Created scripts/render_portfolio.py: Next.js-compatible JSON + LaTeX rendering; portfolio_variants/v1-backend-systems/ generated | scripts/render_portfolio.py, portfolio_variants/v1-backend-systems/
[2026-03-11] Ph4 — End-to-end test: scripts/test_portfolio_e2e.py; 28/28 checks PASSED; Phase 4 marked ✅ complete (4/4) | scripts/test_portfolio_e2e.py, docs/phases/phase4_portfolio.md, docs/STATUS.md
[2026-03-11] Ph4 — Bug fix: templates/portfolio/v1/portfolio.tex.j2 line 3 comment had live Jinja2 block delimiter; fixed | templates/portfolio/v1/portfolio.tex.j2
[2026-03-11] Ph4 — Bug fix: templates/portfolio/v1/portfolio.tex.j2 and templates/resume/v1/resume.tex.j2 `| default('site')` paren ambiguity resolved | templates/portfolio/v1/portfolio.tex.j2, templates/resume/v1/resume.tex.j2

## 2026-03-11 (session 8)
[2026-03-11] Ph3 St27 — End-to-end CRM workflow test: scripts/test_crm_e2e.py; 27/27 checks PASSED; Phase 3 marked ✅ complete (7/7) | scripts/test_crm_e2e.py, docs/phases/phase3_crm.md, docs/STATUS.md

## 2026-03-10 (session 7)
[2026-03-10] Ph3 St26 — CRM → SQLite sync: added sync_crm_contacts() to notion_sync.py; fixed all 3 sync functions to use notion.data_sources.query() (notion-client v3 API change); updated .env data_source IDs for all 4 DBs; sync_all() verified (18 achievements, 2 jobs, 0 CRM) | src/notion_sync.py, .env

## 2026-03-10 (session 6)
[2026-03-10] Ph2 St20 — Marked Step 20 ✅ complete; PDF verified on Overleaf; layout bug fixed (added \par to \techline in resume.tex.j2); Phase 2 marked complete (5/5) | templates/resume/v1/resume.tex.j2, docs/phases/phase2_latex-rendering.md, docs/STATUS.md
[2026-03-10] Ph3 St23 — Created /update-crm skill: find_contact_by_name → log_interaction + set_follow_up + overdue check + Notion sync best-effort | .claude/skills/update-crm/SKILL.md
[2026-03-10] Ph3 St24 — Follow-up scheduling: suggest_follow_up_date(), effective_follow_up_days() (ACTIVE_JOB_THRESHOLDS: offer=1d, interviewing=2d, applied=4d), get_linked_job_statuses(); log_interaction(auto_schedule=True); all tests PASSED | src/crm.py
[2026-03-10] Ph3 St25 — Created src/daily_brief.py: get_daily_brief() + get_job_pipeline() (stale_applications 14d, stale_preparing 7d, upcoming_deadlines 5d lookahead, interview_prep, offer_decisions); created /today-todo skill; all tests PASSED | src/daily_brief.py, .claude/skills/today-todo/SKILL.md

## 2026-03-10 (session 5)
[2026-03-10] Ph2 St20 — Marked Step 20 as ⏳ pending (Overleaf upload required) | docs/phases/phase2_latex-rendering.md
[2026-03-10] Ph3 St21 — Created schemas/crm_contact.schema.json (id, name, relationship_type required; interaction_log array; follow_up_date, linked_job_ids) | schemas/crm_contact.schema.json
[2026-03-10] Ph3 St21 — Created CRM Contacts Notion database (ID: d8b68798-7718-45cc-8f51-7b3441c4a88a) under Career OS parent; saved to .env | .env, .env.example
[2026-03-10] Ph3 St22 — Created src/crm.py: create_contact, get_contact, list_contacts, update_contact, log_interaction, get_overdue_followups, set_follow_up; integration test passed | src/crm.py

## 2026-03-10 (session 4)
[2026-03-10] Ph2 St19 — Added _format_date() helper and prepare_template_data() function; updated group_by_role() to collect tech tags per role | src/resume_builder.py
[2026-03-10] Ph2 St19 — Created test_render.py: Step 19 PASSED (15 achievements, 4 roles, 11271 byte .tex output) | scripts/test_render.py
[2026-03-10] Ph2 St19 — Added sys.path fix so script can be run directly; produces resume_variants/v3-backend-systems/ with COMPANY_META-enriched data | scripts/render_resume.py
[2026-03-10] Ph2 St19 — Step 19 complete; pdflatex not installed locally — Step 20 requires Overleaf upload | docs/

## 2026-03-09 (session 3)
[2026-03-09] Ph1 misc — Fetched Achievements DB from Notion (data_source_id: e6a116b1-a91b-4dc5-a77c-5d2b0958f260) | Notion
[2026-03-09] Ph1 misc — Updated Achievements DB Tags multi_select property: added 71 tag options with colors | Notion
[2026-03-09] Ph1 misc — Created 18 achievement pages in Notion Achievements DB (STAR-formatted, bullet variants in body) | Notion
[2026-03-09] Ph1 misc — Created scripts/seed_achievements.py — direct SQLite seed bypassing notion_sync.py | scripts/seed_achievements.py
[2026-03-09] Ph1 misc — Seeded 18 achievements + 73 tags into db/career.db via seed_achievements.py | db/career.db
[2026-03-09] Ph1 St15 — End-to-end test PASSED: build_resume() returned 4 roles, 15 achievements; resume.json generated and validated | resume_variants/
[2026-03-09] Ph1 St15 — Phase 1 MVP complete (15/15) | docs/

## 2026-03-09 (session 2)
[2026-03-09] Ph1 misc — Populated data/personas/default.json with real profile (Saahil Basak) | data/personas/default.json
[2026-03-09] Ph1 misc — Created data/brand/ zone with brand.json, logo.png, logo.jpg | data/brand/
[2026-03-09] Ph1 misc — Updated data/style/resume/style.json with brand colors and font | data/style/resume/style.json
[2026-03-09] Ph1 misc — Added personas table to db/schema.sql; inserted default persona into db/career.db | db/schema.sql, db/career.db
[2026-03-09] Ph2 St16 — Created Jinja2 LaTeX template: templates/resume/v1/resume.tex.j2 + meta.json | templates/resume/v1/
[2026-03-09] Ph2 St16 — Created portfolio Jinja2 LaTeX template: templates/portfolio/v1/ | templates/portfolio/v1/
[2026-03-09] Ph2 St16 — Created cover letter Jinja2 LaTeX template: templates/cover_letter/v1/ | templates/cover_letter/v1/
[2026-03-09] Ph2 St17 — Added render_latex() and latex_escape() to src/resume_builder.py | src/resume_builder.py
[2026-03-09] Ph2 misc — Updated CLAUDE.md with LaTeX rendering conventions and render_latex() docs | CLAUDE.md
[2026-03-09] misc — Extracted old_data/: moved resume v2 → resume_variants/v2-backend-systems/, portfolio v1 → portfolio_variants/v1-backend-systems/ | resume_variants/, portfolio_variants/
[2026-03-09] misc — Created Notion "Profile & Brand" page under Career OS | Notion
[2026-03-09] misc — Deleted old_data/ folder | old_data/

## 2026-03-09
[2026-03-09] misc — CLAUDE.md updated: Notion MCP section rewritten for plugin-based connection (tool prefix mcp__plugin_Notion_notion__notion-*), env vars pre-filled with real DB IDs, NOTION_TOKEN demoted to optional | CLAUDE.md
[2026-03-09] misc — Initialized project tracking system (3-dimension docs) | docs/, .claude/commands/, CLAUDE.md
[2026-03-09] Ph1 St14 — Notion databases created: Achievements, Job Tracker, Resume Versions | .env
[2026-03-09] Ph1 St13 — SQLite database initialized with 10 tables | db/career.db
[2026-03-09] Ph1 St5 — Notion MCP connected via Notion plugin (no manual token needed) | .mcp.json
[2026-03-09] Ph1 St12 — Skeleton data files: style.json, tag_canon.json, default.json persona | data/
[2026-03-09] Ph1 St1–11 — Phase 1 skeleton complete: folder structure, SRS, CLAUDE.md, .env.example, .mcp.json, pyproject.toml, schemas, db/schema.sql, scripts, src modules, skills | all
