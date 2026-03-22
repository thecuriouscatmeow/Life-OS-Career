# ADR-001: Adopt Universal Documentation Standard
Date: 2026-03-10 | Status: ACCEPTED | Project: Career OS

## Context
Career OS needed a structured way to track development status, research decisions, activity history, and architectural choices across sessions. Without a standard system, context was lost between sessions and decisions were re-evaluated unnecessarily.

## Decision
Adopt the 3-dimension tracking system: STATUS.md (development snapshot), RESEARCH.md (decisions + findings), CHANGELOG.md (activity log), plus DEPENDENCY_MAP.md, KNOWN_ISSUES.md, and a local ADR system (ADR_TIMELINE.md + individual ADR files).

## Alternatives Rejected
- Single large PLAN.md: rejected because mixing status, decisions, and history creates a file too large to read efficiently each session.
- No tracking system: rejected because sessions lose context and decisions get re-litigated.
- Notion-only tracking: rejected because Notion is the data layer, not the dev workflow layer; local files are faster to read in Claude Code context.

## Consequences
+ Context is preserved across sessions with minimal token overhead (read 3 small files at session start).
+ Decisions are documented and never re-evaluated without cause.
+ ADR files provide a permanent audit trail of architectural choices.
- Requires discipline to run /update-status and /update-research at session end.
- Additional files to maintain (DEPENDENCY_MAP, KNOWN_ISSUES, ADR_TIMELINE).

## Affects
- files: docs/INDEX.md, docs/STATUS.md, docs/RESEARCH.md, docs/CHANGELOG.md, docs/DEPENDENCY_MAP.md, docs/KNOWN_ISSUES.md, docs/adrs/, .claude/commands/
- phases: all
- supersedes: none
