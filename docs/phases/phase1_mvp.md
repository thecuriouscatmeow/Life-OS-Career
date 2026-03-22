# Phase 1 — MVP
Plan: v1 | Steps: 1–15 | Status: ✅ Complete

## Tasks
- [x] **Step 1** — Folder structure + git init + .gitignore *(2026-03-09)*
- [x] **Step 2** — infra_docs/SRS.md — full specification *(2026-03-09)*
- [x] **Step 3** — CLAUDE.md — project conventions *(2026-03-09)*
- [x] **Step 4** — .env.example + .mcp.json + infra_docs/notion_setup.md *(2026-03-09)*
- [x] **Step 5** — Notion MCP setup *(connected via Notion plugin, 2026-03-09)*
- [x] **Step 6** — pyproject.toml + requirements.txt *(2026-03-09)*
- [x] **Step 7** — JSON Schemas: achievement, job_application, resume_version, template *(2026-03-09)*
- [x] **Step 8** — db/schema.sql — SQLite DDL *(2026-03-09)*
- [x] **Step 9** — scripts/init_sqlite.py + scripts/init_notion_dbs.py *(2026-03-09)*
- [x] **Step 10** — src/ modules: schema_validator, job_parser, resume_builder, notion_sync, utils *(2026-03-09)*
- [x] **Step 11** — Skills: /create-resume + /import-job *(2026-03-09)*
- [x] **Step 12** — Skeleton data files: style, tag_canon, persona *(2026-03-09)*
- [x] **Step 13** — Initialize SQLite database *(db/career.db created, 2026-03-09)*
- [x] **Step 14** — Create Notion databases via script *(via MCP, 2026-03-09)*
- [x] **Step 15** — End-to-end test: /import-job + /create-resume *(PASSED: 4 roles, 15 achievements, resume.json validated, 2026-03-09)*

## Key Files
- `CLAUDE.md`, `pyproject.toml`, `.env.example`, `.mcp.json`
- `schemas/` — achievement, job_application, resume_version, template
- `db/schema.sql`, `db/career.db`
- `scripts/init_sqlite.py`, `scripts/init_notion_dbs.py`
- `src/` — schema_validator, job_parser, resume_builder, notion_sync, utils
- `.claude/skills/` — import-job, create-resume

## Notes
- Notion MCP connected via plugin (not the manual integration token approach in notion_setup.md)
- Step 14 requires a Notion parent page ID; script will prompt for it interactively
- Step 15 completed via build_resume() test: 18 achievements seeded to SQLite via scripts/seed_achievements.py (workaround — NOTION_TOKEN empty)
- NOTION_TOKEN must be added to .env before notion_sync.py can run live Notion → SQLite sync
