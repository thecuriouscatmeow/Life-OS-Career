# Plan v1 — Manifest
Created: 2026-03-09 | Source: infra_docs/SRS.md | Status: Active

## Coverage
- Phase 1: MVP — Skeleton + data foundation + core automation skills (Steps 1–15)
- Phase 2: LaTeX Rendering — Resume polish + PDF output (Steps 16–20)
- Phase 3: CRM & Daily Workflow — Networking + prioritization (Steps 21–27)
- Phase 4: Portfolio Generation — Web portfolio metadata (Steps 28–31)
- Phase 5: Career OS v2 — Data model v2, subagents, archetypes, skill rewrites, bolding model, benchmarks (Steps 32–48)

## Step Index
| Step | Phase | Description | Status |
|---|---|---|---|
| 1 | 1 | Folder structure + git init + .gitignore | ✅ Done |
| 2 | 1 | infra_docs/SRS.md — full specification | ✅ Done |
| 3 | 1 | CLAUDE.md — project conventions | ✅ Done |
| 4 | 1 | .env.example + .mcp.json + infra_docs/notion_setup.md | ✅ Done |
| 5 | 1 | Notion MCP setup — user creates integration token | ✅ Done |
| 6 | 1 | pyproject.toml + requirements.txt | ✅ Done |
| 7 | 1 | JSON Schemas (achievement, job_application, resume_version, template) | ✅ Done |
| 8 | 1 | db/schema.sql — SQLite DDL | ✅ Done |
| 9 | 1 | scripts/init_sqlite.py + scripts/init_notion_dbs.py | ✅ Done |
| 10 | 1 | src/ modules (schema_validator, job_parser, resume_builder, notion_sync, utils) | ✅ Done |
| 11 | 1 | Skills: /create-resume + /import-job | ✅ Done |
| 12 | 1 | Skeleton data files (style, tag_canon, persona) | ✅ Done |
| 13 | 1 | Initialize SQLite database (run scripts/init_sqlite.py) | ✅ Done |
| 14 | 1 | Create Notion databases via script (run scripts/init_notion_dbs.py) | ✅ Done |
| 15 | 1 | End-to-end test: /import-job + /create-resume | ✅ Done |
| 16 | 2 | Jinja2 LaTeX template for resume | ✅ Done |
| 17 | 2 | resume_builder: JSON → .tex rendering | ✅ Done |
| 18 | 2 | Style guide integration in LaTeX output | ✅ Done |
| 19 | 2 | Test render with sample achievement data | ✅ Done |
| 20 | 2 | PDF output verification (via Overleaf or local LaTeX) | ✅ Done |
| 21 | 3 | CRM Notion database + schema | ✅ Done |
| 22 | 3 | src/crm.py module | ✅ Done |
| 23 | 3 | /update-crm skill | ✅ Done |
| 24 | 3 | Follow-up scheduling logic | ✅ Done |
| 25 | 3 | /today-todo skill | ✅ Done |
| 26 | 3 | CRM → SQLite sync | ✅ Done |
| 27 | 3 | End-to-end CRM workflow test | ✅ Done |
| 28 | 4 | Portfolio data model + schema | ✅ Done |
| 29 | 4 | Achievement/project selection for portfolio | ✅ Done |
| 30 | 4 | /create-portfolio skill | ✅ Done |
| 31 | 4 | Next.js-compatible metadata output | ✅ Done |
| 32 | 5a | Data model v2: roles, bullet_variants, archetypes, narratives, benchmarks tables | ✅ Done |
| 33 | 5a | Updated schemas: role, bullet_variant, archetype, narrative, benchmark | ✅ Done |
| 34 | 5a | Updated achievement (role_id FK), job_application, resume_version schemas | ✅ Done |
| 35 | 5b | Subagent library: 10 prompt files in .claude/subagents/ | ✅ Done |
| 36 | 5b | Subagent model assignments (Sonnet/Haiku) | ✅ Done |
| 37 | 5c | Seed 3 archetypes JSON files | ✅ Done |
| 38 | 5c | Seed 5 narratives JSON files | ✅ Done |
| 39 | 5d | Rewrite /import-job skill (subagent-driven) | ✅ Done |
| 40 | 5d | Rewrite /create-resume skill (subagent-driven) | ✅ Done |
| 41 | 5d | Rewrite /create-cover-letter skill (subagent-driven) | ✅ Done |
| 42 | 5e | Add bold_apply() Jinja2 filter to resume_builder.py | ✅ Done |
| 43 | 5e | Update resume.tex.j2 for dict bullet bold_spans branch | ✅ Done |
| 44 | 5f | Benchmark suite: baseline resume quality metrics | ⬜ Not started |
| 45 | 5f | Benchmark CI integration / regression detection | ⬜ Not started |
| 46 | 5g | End-to-end v2 test run | ⬜ Not started |
| 47 | 5g | Documentation updates (RESEARCH.md, DEPENDENCY_MAP) | ⬜ Not started |
| 48 | 5g | Phase 5 sign-off | ⬜ Not started |

## Key Decisions (v1)
- Notion authoritative, SQLite mirror, sync direction Notion → SQLite
- Python 3.11+, jsonschema validation, Claude Code slash commands
- LaTeX → PDF (Overleaf), Portfolio → Next.js/React

## Initial State Notes
Repo initialized 2026-03-09 with full Phase 1 skeleton. Notion MCP token not yet configured by user. SQLite DB not yet initialized. All schemas and src modules written.
