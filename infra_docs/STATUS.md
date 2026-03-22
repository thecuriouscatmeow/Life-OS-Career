# Career OS — Project Status

**Current Phase:** 1 (MVP)
**Last Updated:** 2026-03-09

## Phase 1 Progress

- [x] Folder structure + git init + .gitignore
- [x] `infra_docs/SRS.md` — full specification
- [x] `CLAUDE.md` — project conventions
- [x] `.env.example` + `.mcp.json` + `infra_docs/notion_setup.md`
- [ ] **Notion MCP setup** — awaiting user configuration
- [x] `pyproject.toml` + `requirements.txt`
- [x] JSON Schemas (achievement, job_application, resume_version, template)
- [x] `db/schema.sql` — SQLite DDL
- [x] `scripts/init_sqlite.py` + `scripts/init_notion_dbs.py`
- [x] `src/` modules (schema_validator, job_parser, resume_builder, notion_sync, utils)
- [x] Skills: `/create-resume` + `/import-job`
- [x] Skeleton data files (style, tag_canon, persona)
- [ ] Initialize SQLite database
- [ ] Create Notion databases via script
- [ ] End-to-end test: `/import-job` + `/create-resume`

## Blockers
- Notion MCP requires user to create integration and provide token
