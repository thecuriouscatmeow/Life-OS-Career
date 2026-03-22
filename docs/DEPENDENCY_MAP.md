# Dependency Map
> Auto-maintained by /update-research. Check before touching any component.
> If X changes, rows with X in "Depends On" tell you what breaks.

| Component | Depends On | Files | Phases |
|---|---|---|---|
| Schema validation | `jsonschema` lib, `schemas/*.schema.json` | `src/schema_validator.py`, `schemas/` | 1, all |
| LaTeX rendering | `jinja2`, `templates/`, `data/style/resume/style.json` | `src/resume_builder.py`, `templates/resume/v1/` | 2, 4 |
| Notion sync | `NOTION_TOKEN` env var, `src/schema_validator.py`, SQLite DB | `src/notion_sync.py`, `db/schema.sql` | 1, 3 |
| SQLite seed | `db/schema.sql`, `schemas/achievement.schema.json` | `scripts/seed_achievements.py`, `db/career.db` | 1 |
| Resume generation | `data/personas/default.json`, SQLite DB, `src/resume_builder.py`, `src/schema_validator.py` | `src/resume_builder.py`, `resume_variants/` | 2 |
| Tag canonicalization | `data/tag_canon.json` | `src/utils.py`, `data/tag_canon.json` | 1, all |
| Persona profile | nothing | `data/personas/default.json` | 1, 2, 3, 4 |
| Notion MCP connection | Notion plugin (not NOTION_TOKEN), `.mcp.json` | `.mcp.json` | 1, 3 |

Last updated: 2026-03-10
