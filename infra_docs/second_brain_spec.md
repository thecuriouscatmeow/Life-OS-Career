# Second Brain — Notion Workspace Specification
> This document defines what the Notion second brain workspace must contain to accept data from Career OS (and any project using the universal documentation standard).
> Status: DEFERRED — build this workspace before implementing /sync-adrs or any cross-project sync.
> Last updated: 2026-03-10

---

## Purpose

The second brain is a cross-project Notion workspace that aggregates:
- **Architectural decisions (ADRs)** from all projects
- **Achievements** linked to the decisions that produced them
- **Work log entries** referencing the decisions they executed
- **Project registry** for a bird's-eye view across all active projects

It is NOT a replacement for per-project Notion databases. It is a layer above them.

---

## Databases Required

### 1. ADRs Database

The central store. All local ADR files sync here.

| Property | Type | Notes |
|---|---|---|
| Title | title | ADR title (e.g., "Adopt LaTeX for resume output") |
| ID | text | e.g., `ADR-001` |
| Project | text | e.g., `Career OS` |
| Date | date | Date the decision was made |
| Status | select | `PROPOSED` / `ACCEPTED` / `DEPRECATED` |
| Context | text | The problem that forced this decision |
| Decision | text | What was chosen |
| Alternatives | text | Options rejected and why |
| Consequences | text | Benefits and tradeoffs |
| Affects | text | Files, phases, or "all" |
| Tags | multi-select | e.g., `architecture`, `data-layer`, `tooling` |
| Supersedes | relation → ADRs | If this replaces a prior ADR |

### 2. Achievements Database

Career achievements, linked to the decisions that enabled or required them.

| Property | Type | Notes |
|---|---|---|
| Title | title | Short achievement name |
| Project | text | Source project |
| Impact | text | Quantified result (e.g., "reduced load time by 40%") |
| Skills | multi-select | Tags matching tag_canon.json |
| Date | date | When achievement occurred |
| Source ADR | relation → ADRs | Which decision made this achievement possible |
| Situation | text | STAR: Situation |
| Task | text | STAR: Task |
| Action | text | STAR: Action |
| Result | text | STAR: Result |

### 3. Work Log Database

Session-level activity log, linked to ADRs executed in that session.

| Property | Type | Notes |
|---|---|---|
| Summary | title | One-line description of the session's work |
| Project | text | Source project |
| Date | date | Session date |
| ADRs Referenced | relation → ADRs | ADRs consulted or acted on in this session |
| Notes | text | Freeform session notes |

### 4. Project Registry Database

One row per project that uses the documentation standard.

| Property | Type | Notes |
|---|---|---|
| Name | title | Project name |
| Status | select | `Active` / `Paused` / `Archived` |
| Stack | text | Primary technologies |
| Repo Path | text | Absolute local path |
| Last ADR | rollup | Latest ADR date (rollup from ADRs db, filter by Project) |
| ADR Count | rollup | Count of ADRs (rollup from ADRs db) |

---

## Integration Trigger Points

When Career OS calls the second brain and with what data:

| Trigger | Data pushed | Target database |
|---|---|---|
| `/sync-adrs` run | All local `docs/adrs/ADR-NNN-*.md` files | ADRs db |
| Achievement created in Notion (Phase 3+) | Achievement record with Source ADR field | Achievements db |
| `/update-status` (future) | Work log entry for the session | Work Log db |
| First-time project setup | Project row (name, stack, repo path) | Project Registry db |

---

## Environment Variables Required by Career OS

Add these to Career OS `.env` when the second brain is built:

```
SECOND_BRAIN_NOTION_TOKEN=<token for second brain workspace>
SECOND_BRAIN_ADRS_DB_ID=<database ID>
SECOND_BRAIN_ACHIEVEMENTS_DB_ID=<database ID>
SECOND_BRAIN_WORK_LOG_DB_ID=<database ID>
SECOND_BRAIN_PROJECT_REGISTRY_DB_ID=<database ID>
```

Note: `SECOND_BRAIN_NOTION_TOKEN` is a separate token from `NOTION_TOKEN` — the second brain is a different workspace from the Career OS Notion workspace.

---

## Schema Constraints

- All text pushed to Notion must be ≤ 2000 chars (Notion rich text limit).
- Date fields must be ISO 8601 (`YYYY-MM-DD`).
- Relation fields require the related page to exist before linking — create ADR before linking Achievement to it.
- Tags/Skills must match existing multi-select options or be created on first push.
