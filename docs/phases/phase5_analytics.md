# Phase 5 — Career OS v2
Plan: v1 | Steps: 32–48 | Status: ✅ COMPLETE — all 17 steps done (2026-04-22)

## Sub-phase 5a — Data Model v2 (Steps 32–34)
- [x] **Step 32** — Analytics data model: roles, bullet_variants, archetypes, narratives, benchmarks tables (scripts/migrate_v2.py)
- [x] **Step 33** — Updated schemas: role.schema.json, bullet_variant.schema.json, archetype.schema.json, narrative.schema.json, benchmark.schema.json
- [x] **Step 34** — Updated achievement schema (role_id FK), job_application schema (archetype_id, narrative_id), resume_version schema (bolded_bullets, dict bullets)

## Sub-phase 5b — Subagent Library (Steps 35–36)
- [x] **Step 35** — Created .claude/subagents/ with 10 subagent prompt files + README.md
- [x] **Step 36** — Subagent model assignments: Sonnet (job-parse-extract, company-research-synth, narrative-selector, bullet-variant-generator, outreach-message-gen), Haiku (tag-canonicaliser, archetype-selector, bullet-variant-picker, resume-auditor-v2, ats-bolding-check)

## Sub-phase 5c — Archetypes & Narratives Seed (Steps 37–38)
- [x] **Step 37** — Seeded 3 archetypes: backend-systems.json, ai-engineering.json, ai-pipelines.json
- [x] **Step 38** — Seeded 5 narratives: cross-stack-builder.json, ai-engineer-pivot.json, early-employee.json, ic-to-lead.json, product-minded-engineer.json

## Sub-phase 5d — Skill Rewrites TDD (Steps 39–41)
- [x] **Step 39** — Rewrote /import-job skill (9 steps, 4 subagents, no inline LLM judgment)
- [x] **Step 40** — Rewrote /create-resume skill (11 steps, 6 subagents, archetype tag_weights, ATS coverage)
- [x] **Step 41** — Rewrote /create-cover-letter skill (7 steps, 1 subagent, per-message Accept/Revise)

## Sub-phase 5e — Bolding Model (Steps 42–43)
- [x] **Step 42** — Added bold_apply() Jinja2 filter to src/resume_builder.py
- [x] **Step 43** — Updated templates/resume/v1/resume.tex.j2: string vs dict bullet branch for bold_spans

## Sub-phase 5f — Benchmark Suite (Steps 44–45)
- [x] **Step 44** — Benchmark suite: `scripts/benchmark.py` — generic, any variant, tag-error-safe
- [x] **Step 45** — Pre-commit hook: auto-runs benchmark when pipeline files change

## Sub-phase 5g — Polish (Steps 46–48)
- [x] **Step 46** — End-to-end v2 test: migrate_v2 idempotent ✓, render ✓, schema validate ✓, dict bullets ✓
- [x] **Step 47** — RESEARCH.md + DEPENDENCY_MAP updated with v2 decisions
- [x] **Step 48** — Phase 5 sign-off ✅

## Key Files
- `scripts/migrate_v2.py` — 485-line idempotent SQLite migration
- `schemas/` — role, bullet_variant, archetype, narrative, benchmark schemas
- `data/archetypes/`, `data/narratives/` — seeded JSON data files
- `.claude/subagents/` — 10 subagent prompt files
- `src/resume_builder.py` — bold_apply() filter, updated fetch_achievements(), group_by_role()
- `templates/resume/v1/resume.tex.j2` — dict bullet branch

## Notes
- Phase originally scoped as "Analytics" (Steps 32–35); expanded to full v2 rebuild (Steps 32–48)
- Versioned branches: v1-March2026 (pre-merge), v2-April2026 (post-merge SHA bbfde0f)
