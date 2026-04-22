# Research & Planning Status
Last updated: 2026-04-22 | Updated by: session 10 (Phase 5 v2 rebuild)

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
| Subagent pipeline | Named cold subagents with JSON I/O schemas (ADR-002) | Main context = orchestration only; subagents are testable + model-assigned | 2026-04-22 | .claude/subagents/, .claude/skills/, Ph 5 |
| Data model v2 | Normalized roles FK + bullet_variants table + archetypes + narratives (ADR-002) | Enables bullet reuse, bold_spans portability, archetype-weighted scoring | 2026-04-22 | schemas/, db/schema.sql, src/resume_builder.py, Ph 5 |
| Bolding model | bold_apply() Jinja2 filter at render time (ADR-002) | Decouples storage format from template; bold_spans survive template redesigns | 2026-04-22 | src/resume_builder.py, templates/resume/v1/, Ph 5 |
| Model selection | Sonnet for orchestration; Haiku for lookup/scoring; Sonnet for synthesis (ADR-002) | Architecture complete — remaining work is implementation, not design | 2026-04-22 | .claude/subagents/, Ph 5 |
| Benchmark regression | Exit 1 on regression vs baseline only; known baseline issues = WARN | Prevents false CI failures from pre-existing fixture quality issues | 2026-04-22 | scripts/benchmark.py, Ph 5 |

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
| ~~1~~ | ~~LaTeX template structure — single-column or two-column?~~ | ~~Phase 2 Step 16~~ | Resolved: single-column |
| ~~2~~ | ~~Persona definition format — how to specify tag weights?~~ | ~~Phase 1 Step 14~~ | Resolved: archetype tag_weights dict |
| ~~3~~ | ~~Notion database property types for each field~~ | ~~Phase 1 Step 13~~ | Resolved: init_notion_dbs.py complete |
| 4 | Where do archetypes/narratives live as the single source of truth — Notion, JSON files, or SQLite? | Phase 6 (if any) | LOW — currently JSON → SQLite via seed_archetypes.py; Notion not yet seeded |

---

## Evaluated Options (Rejected Paths)
> Why we did NOT choose these — so we don't re-evaluate them.

- **SQLite as authoritative store:** Rejected because Notion provides a richer human editing UI. SQLite is the mirror.
- **Direct API from Claude Code without MCP:** Rejected in favor of MCP server pattern for cleaner tool integration.
- **Inline LLM judgment in skills:** Rejected — unreliable across runs, untestable, no I/O contract. Replaced by named subagents with JSON schemas (ADR-002).
- **Storing pre-bolded LaTeX in bullet_variants:** Rejected — couples storage to template. bold_spans strings are template-agnostic.
- **Opus for main-context orchestration:** Rejected — architecture design is complete; all remaining work is implementation-following-spec, which Sonnet handles.

---

## Next Planning Task
Phase 5 complete. No immediate planning task. Next work: run `/import-job` + `/create-resume` against a real job posting to exercise the full v2 subagent pipeline end-to-end with live LLM calls.

---

## Staging Area (Unvetted Ideas)
> New research ideas land here FIRST. Before promoting to "Decisions Made":
> 1. Does this change an existing decision? → add "Superseded by" to old row
> 2. Check DEPENDENCY_MAP.md — what does this break?
> 3. Which phase/step does this impact?
> Only then move to Decisions Made with today's date and Affects filled in.

[empty]
