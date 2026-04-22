# Documentation Index
> Entry point for all project docs. Read this first. Always.
> Last updated: 2026-03-11 | Plan: v1

---

## Quick Status → `STATUS.md`
For "where are we / what's next" — read STATUS.md only.

## Quick Research → `RESEARCH.md`
For "what was decided / what do we know" — read RESEARCH.md only.

## File Map

| File | Purpose | Size limit | Read when |
|---|---|---|---|
| `INDEX.md` | This file. Navigation map. | 70 lines | Always first |
| `CODEBASE.md` | Flat file-by-file map: every module, script, skill, subagent, schema, data file | — | "Where does X live?" |
| `STATUS.md` | Development snapshot: phase, task, blockers | 50 lines | Dev status queries |
| `RESEARCH.md` | Research & planning: decisions, findings, open questions | 90 lines | Planning queries |
| `CHANGELOG.md` | One-line-per-change activity log, newest first | 200 lines then rotate | Audit / history |
| `KNOWN_ISSUES.md` | Ongoing bugs, workarounds, caveats | 60 lines | Debugging / blockers |
| `DEPENDENCY_MAP.md` | Component → files → phases dependency map | 40 lines | Before touching any component |
| `adrs/ADR_TIMELINE.md` | Permanent log of all architectural decisions | 50 lines | Session start (step 3) |
| `adrs/ADR-NNN-*.md` | Individual ADR detail files | — | When decision detail needed |
| `plans/plan_v1.md` | Manifest for plan v1: step index + decisions | ref only | Plan diffs |
| `phases/phase1_mvp.md` | Task checklist for Phase 1 (MVP) | 80 lines | Phase 1 work |
| `phases/phase2_latex-rendering.md` | Task checklist for Phase 2 | 80 lines | Phase 2 work |
| `phases/phase3_crm.md` | Task checklist for Phase 3 | 80 lines | Phase 3 work |
| `phases/phase4_portfolio.md` | Task checklist for Phase 4 | 80 lines | Phase 4 work |
| `phases/phase5_analytics.md` | Task checklist for Phase 5 | 80 lines | Phase 5 work |

## Plan Versions

| Version | File | Covers | Date |
|---|---|---|---|
| v1 | `plans/plan_v1.md` | Phases 1–5 (MVP → Analytics) | 2026-03-09 |

## Resume Point (mirror of STATUS.md)
**All 5 phases complete (48/48 steps). No active dev task.**
Details → `STATUS.md`

## Slash Commands
| Command | Trigger | Purpose |
|---|---|---|
| `/update-status` | End of work session / context limit | Syncs STATUS, CHANGELOG, phase files, KNOWN_ISSUES, memory |
| `/update-research` | After research, decisions, or planning discussions | Syncs RESEARCH.md, DEPENDENCY_MAP |
| `/revise-plan` | After PLAN.md is updated with new phases | Archives old plan, creates new phase files, updates INDEX |
| `/new-adr` | After any significant architectural decision | Creates local ADR file with auto-incremented ID |

## Conventions
- Task status: `✅` done · `🔄` in progress · `⬜` not started · `⏳` waiting on user/external
- Changelog format: `[DATE] Ph{N} St{N} — description | files`
- Phase files are the source of truth for task status
- Run `/update-status` at end of every session to sync docs
