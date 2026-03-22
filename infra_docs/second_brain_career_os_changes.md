# Second Brain Integration — Career OS Changes Required
> Deferred implementation spec. What Career OS must implement to connect to the Notion second brain.
> Reference: `infra_docs/second_brain_spec.md` for the second brain schema.
> Status: DEFERRED — do not implement until second brain workspace is built.
> Last updated: 2026-03-10

---

## New Environment Variables

Add to `.env` (values provided after second brain workspace is created):

```
SECOND_BRAIN_NOTION_TOKEN=
SECOND_BRAIN_ADRS_DB_ID=
SECOND_BRAIN_ACHIEVEMENTS_DB_ID=
SECOND_BRAIN_WORK_LOG_DB_ID=
SECOND_BRAIN_PROJECT_REGISTRY_DB_ID=
```

---

## New Skill: `/sync-adrs`

**File:** `.claude/skills/sync-adrs/SKILL.md`

**Behavior:**
1. Read `docs/adrs/ADR_TIMELINE.md` to get list of all local ADRs.
2. List files matching `docs/adrs/ADR-NNN-*.md`.
3. For each local ADR file:
   a. Parse fields: Title, Date, Status, Context, Decision, Alternatives, Consequences, Affects, Supersedes.
   b. Check if ADR already exists in second brain (query by Project + ID).
   c. If new: POST to `SECOND_BRAIN_ADRS_DB_ID` via Notion API.
   d. If exists: skip (ADRs are immutable once accepted; only Status can change to DEPRECATED).
4. Update `docs/adrs/ADR_TIMELINE.md` — change "pending sync" → Notion page URL for each synced ADR.
5. Update `docs/DEPENDENCY_MAP.md` if any ADR affects components listed there.
6. Append to `docs/CHANGELOG.md`:
   `[DATE] sync — Synced N ADR(s) to second brain | docs/adrs/ADR_TIMELINE.md`

**Preconditions:**
- `SECOND_BRAIN_NOTION_TOKEN` must be set in `.env`.
- `SECOND_BRAIN_ADRS_DB_ID` must be set in `.env`.
- Career OS project row must exist in second brain Project Registry.

**Error handling:**
- If token missing: print actionable message and exit — do not attempt API calls.
- If ADR parse fails: skip that file, log error, continue with remaining files.

---

## Local ADR File Format

Local ADR files at `docs/adrs/ADR-NNN-{slug}.md` must contain these fields for sync to work:

```markdown
# ADR-{NNN}: {Title}
Date: {YYYY-MM-DD} | Status: ACCEPTED | Project: Career OS

## Context
{text}

## Decision
{text}

## Alternatives Rejected
{text}

## Consequences
{text}

## Affects
- files: {comma-separated list}
- phases: {comma-separated list}
- supersedes: {ADR-NNN or none}
```

Field-to-Notion property mapping:
| Local field | Notion property |
|---|---|
| `# ADR-{NNN}: {Title}` | Title + ID |
| `Date:` | Date |
| `Status:` | Status (select) |
| `Project:` | Project (text) |
| `## Context` | Context (text) |
| `## Decision` | Decision (text) |
| `## Alternatives Rejected` | Alternatives (text) |
| `## Consequences` | Consequences (text) |
| `Affects - files:` | Affects (text, files portion) |
| `Affects - phases:` | Affects (text, phases portion) |
| `supersedes:` | Supersedes (relation — look up by ID) |

---

## Changes to `/update-status`

When second brain is configured, Step 7.6 upgrades from a warning to an action:

**Current behavior (pre-second-brain):**
```
If ADR files found → print warning: "Run /sync-adrs to push to Notion second brain.
(Second brain not yet configured — add SECOND_BRAIN_NOTION_TOKEN to .env first)"
```

**Future behavior (post-second-brain):**
```
If ADR files found AND SECOND_BRAIN_NOTION_TOKEN is set:
  → Automatically run /sync-adrs as part of status update
  → Report: "Synced N ADR(s) to second brain."
If ADR files found AND token missing:
  → Print existing warning (unchanged)
```

Also add **Work Log step** (Step 7.7) once second brain is live:
- Post a work log entry for this session to `SECOND_BRAIN_WORK_LOG_DB_ID`.
- Include: Project, Date, Summary (one-line from CHANGELOG entry), ADRs Referenced (any ADRs discussed or created this session).

---

## Achievement Sync Hook

When to push Career OS achievements to second brain Achievements database:

**Trigger:** When a new achievement is created in the Career OS Notion Achievements database (either via `/import-job`, manual entry, or future skill).

**Data to push:**
- All standard achievement fields (Title, Impact, Skills, Date)
- Source ADR: the ADR that enabled the achievement (if identifiable — optional field)
- STAR fields: Situation, Task, Action, Result

**Implementation options (decide at build time):**
1. As part of `src/notion_sync.py` — add a second brain sync pass after Career OS sync.
2. As a separate skill `/sync-achievements` — manually triggered.
3. As a Notion automation — trigger on new row in Career OS Achievements db.

Option 2 (manual skill) is preferred for Phase 1 of second brain integration — simpler, more predictable.

---

## Implementation Order (when ready)

1. Build second brain Notion workspace (4 databases per spec).
2. Add env vars to `.env`.
3. Create `.claude/skills/sync-adrs/SKILL.md`.
4. Run `/sync-adrs` to push ADR-001 as smoke test.
5. Update `/update-status` Step 7.6 to auto-sync.
6. Create `/sync-achievements` skill.
7. Add Step 7.7 (work log) to `/update-status`.
