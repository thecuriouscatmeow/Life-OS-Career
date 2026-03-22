# Research & Planning Status
Last updated: 2026-03-10 | Updated by: session

---

## Decisions Made
> These are settled. Do not reopen without a documented reason.

| Decision | Choice | Rationale | Date | Affects |
|---|---|---|---|---|
| Data authority | Notion (authoritative) + SQLite (mirror) | Human editing stays in Notion; SQLite enables scripting without API rate limits | 2026-03-09 | All phases, src/notion_sync.py, db/ |
| Sync direction | Notion → SQLite only | One-directional until reliability proven | 2026-03-09 | src/notion_sync.py, Ph 1, 3 |
| Python version | 3.11+ | Type hints, pathlib, modern stdlib features | 2026-03-09 | All src modules |
| Schema validation | jsonschema library | Validate before every data write; fail with all errors listed | 2026-03-09 | All data writes, all phases |
| Automation interface | Claude Code slash commands | Primary UX for job seeker; reduces context switching | 2026-03-09 | .claude/commands/, all phases |
| Resume output | LaTeX → PDF via Overleaf | Professional quality; user is LaTeX-comfortable | 2026-03-09 | templates/, src/resume_builder.py, Ph 2 |
| Portfolio output | Next.js/React (Phase 4) | Matches target role (engineering) expectations | 2026-03-09 | templates/portfolio/, Ph 4 |
| Tag format | lowercase hyphenated (e.g., `machine-learning`) | Consistency for filtering and matching | 2026-03-09 | data/tag_canon.json, all phases |
| Notion MCP | Notion plugin (not manual token) | Plugin handles auth; no NOTION_TOKEN needed for MCP | 2026-03-09 | .mcp.json, src/notion_sync.py, Ph 1, 3 |
| Doc standard | Universal 3-dimension tracking system (ADR-001) | Preserve context across sessions; prevent decision re-evaluation | 2026-03-10 | All docs, all phases |

---

## Research Findings
> Things learned that inform future decisions.

- **Notion API rate limits:** Notion has ~3 req/s rate limits — SQLite mirror reduces need for live Notion queries during resume generation. Source: SRS.md.
- **Achievement structure:** STAR format (Situation/Task/Action/Result) chosen for achievement records, enabling narrative angle generation. Source: SRS.md FR-ACH-01.
- **Resume selection algorithm:** Tag overlap + persona filter + impact score weighting + category distribution. Source: SRS.md FR-RES-01.

---

## Open Questions
> Things not yet decided. Each must be answered before the step that depends on it.

| # | Question | Blocking | Priority |
|---|---|---|---|
| 1 | LaTeX template structure — single-column or two-column? | Phase 2 Step 16 | MED |
| 2 | Persona definition format — how to specify tag weights? (e.g., `{"python": 1.5, "ml": 2.0}`) | Phase 1 Step 14 (end-to-end test) | LOW |
| 3 | Notion database property types for each field — confirm before running init_notion_dbs.py | Phase 1 Step 13 | HIGH |

---

## Evaluated Options (Rejected Paths)
> Why we did NOT choose these — so we don't re-evaluate them.

- **SQLite as authoritative store:** Rejected because Notion provides a richer human editing UI. SQLite is the mirror.
- **Direct API from Claude Code without MCP:** Rejected in favor of MCP server pattern for cleaner tool integration.

---

## Next Planning Task
Confirm Notion database property types before running `scripts/init_notion_dbs.py`. Review `src/notion_sync.py` to validate field mappings match the schemas.

---

## Staging Area (Unvetted Ideas)
> New research ideas land here FIRST. Before promoting to "Decisions Made":
> 1. Does this change an existing decision? → add "Superseded by" to old row
> 2. Check DEPENDENCY_MAP.md — what does this break?
> 3. Which phase/step does this impact?
> Only then move to Decisions Made with today's date and Affects filled in.

[empty]
