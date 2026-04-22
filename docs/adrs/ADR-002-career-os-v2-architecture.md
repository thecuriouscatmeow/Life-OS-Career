# ADR-002: Career OS v2 Architecture
Date: 2026-04-22 | Status: ACCEPTED | Project: Career OS

## Context

The v1 skill pipeline had two core problems. First, all LLM judgment happened inline in the main Claude Code context — bullet selection, job parsing, and audit logic were free-form reasoning inside skill steps, with no stable I/O contracts. This made skills unreliable: the same input could produce structurally different outputs on different runs, and there was no way to test or benchmark behavior. Second, the SQLite data model embedded company, role, and bullet text directly on the `achievements` table, making it impossible to reuse bullet variants across resumes, apply per-job bolding, or score achievements against a job's archetype without re-running the full generation pipeline.

## Decision

Rebuild Career OS around three architectural changes:

1. **Subagent pipeline** — all LLM work is delegated to named cold subagents with strict JSON I/O schemas (job-parse-extract, tag-canonicaliser, archetype-selector, narrative-selector, bullet-variant-picker, bullet-variant-generator, resume-auditor-v2, ats-bolding-check, outreach-message-gen). Main context is orchestration only. Subagents are model-assigned (Haiku for lookup/scoring, Sonnet for synthesis/drafting) and have max-2-retry contracts.

2. **Normalized data model** — `achievements` loses inline company/role/bullets; gains `role_id` FK into a new `roles` table. Bullet text lives in `bullet_variants` (one row per achievement × variant), with `bold_spans` stored separately. New `archetypes` and `narratives` tables drive resume focus and cover letter angle selection. Migration: `scripts/migrate_v2.py` (idempotent, parity-checked).

3. **bold_apply rendering model** — bolding is a rendering concern, not a generation concern. `bullet_variants` stores `bold_spans` as a list of exact substrings. At render time, `bold_apply()` (Jinja2 filter in `src/resume_builder.py`) wraps each span in `\textbf{}`, longest-first to prevent nesting. Template handles both plain-string bullets (legacy) and `{text, bold_spans}` dict bullets via an `((* if bullet is string *))` branch.

## Alternatives Rejected

- **Inline LLM judgment with better prompting**: rejected because reliability is a structural problem — no prompt improvement can enforce a JSON schema or prevent hallucinated bullet counts. Subagents with schemas are the only durable fix.
- **Store bolded LaTeX directly in bullet_variants**: rejected because it couples storage format to a specific template. Storing `bold_spans` as substrings keeps the data portable and template-agnostic.
- **Single monolithic achievements table**: rejected because it forces re-derivation of role grouping and bullet selection on every resume build. Normalized FK model enables incremental updates and bullet reuse.

## Consequences

+ Skills are now testable: each subagent has a defined I/O contract that can be exercised in isolation (Phase 5f benchmark suite)
+ Bullet variants accumulate over time — the picker subagent gets better inputs as the library grows
+ Bold spans survive template redesigns — new template versions get bolding for free
+ Archetypes and narratives are first-class data, editable in Notion and synced to SQLite
- `migrate_v2.py` must be run before v2 skills work on an existing database
- Subagent round-trips add latency — a full resume build now involves ~15–20 subagent calls
- Legacy `achievement.company` / `achievement.role` references in non-skill code (portfolio_builder, resume_auditor) need migration annotations until FK joins are adopted everywhere

## Affects

- files: scripts/migrate_v2.py, schemas/ (5 new + 3 modified), src/notion_sync.py, src/resume_builder.py, templates/resume/v1/resume.tex.j2, .claude/subagents/ (10 files), .claude/skills/ (3 rewrites), data/archetypes/ (3 files), data/narratives/ (5 files), db/schema.sql
- phases: Phase 5a (data model), 5b (subagents), 5c (seed data), 5d (skills), 5e (bolding), 5f (benchmarks, pending)
- supersedes: none
