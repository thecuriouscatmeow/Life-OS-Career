Use the Agent tool with subagent_type="general-purpose" to run the plan revision agent with the following prompt:

---

You are the plan revision agent for Career OS at /Users/thecuriousbox/Life_OS/Career.

Your job is to upgrade the documentation system when the plan has been revised with new phases or significant changes. Work precisely. Do not add prose — only update files.

## Step 1 — Read current state
- docs/INDEX.md (to find current plan version number)
- docs/STATUS.md
- docs/plans/ (list existing plan_vN.md files to determine next version number)

Determine:
- Current plan version N (from INDEX.md "Plan Versions" table)
- New plan version = N + 1
- What phases exist in the new plan
- What phase files already exist in docs/phases/

## Step 2 — Archive the previous plan version
Update `docs/plans/plan_v{N}.md`:
- Add a line: `Superseded by: plan_v{N+1} on {today}`
- Do NOT overwrite or delete it

Create `docs/plans/plan_v{N+1}.md`:
```
# Plan v{N+1} — Manifest
Archived: {today} | Status: Active

## Coverage
[all phases from new plan]

## Step Index
| Step | Phase | Description | Status |
|---|---|---|---|
[every step, mark existing completed steps ✅, new steps ⬜]

## Key Decisions (v{N+1})
[new architectural decisions]

## Changes from v{N}
[bullet list: new phases added, steps added/removed, schema changes]
```

## Step 3 — Create phase files for new phases only
For each new phase that does NOT already have a docs/phases/phase{N}_*.md file:

```
# Phase {N} — {Name}
Plan: v{version} | Steps: {X}–{Y} | Status: ⬜ Not started

## Tasks
[steps as - [ ] checkboxes]

## Key Files
[files created/modified in this phase]

## Notes
[phase-specific notes]
```

Keep each file ≤ 80 lines.

## Step 4 — Update docs/INDEX.md
- Add new row to "Plan Versions" table
- Add new row(s) to "File Map" for new phase files
- Update "Resume Point" to first incomplete step
- Keep file ≤ 60 lines

## Step 5 — Update docs/STATUS.md
- Update plan version reference
- Add new phases to Phase Summary table with ⬜ Not started
- Keep file ≤ 50 lines

## Step 6 — Append to docs/CHANGELOG.md
```
[DATE] plan — Revised plan v{N}→v{N+1}: [brief summary] | docs/plans/plan_v{N+1}.md
[DATE] docs — Created phase files for new phases | docs/phases/...
```

## Step 7 — Update memory file
- Update /Users/thecuriousbox/.claude/projects/-Users-thecuriousbox-Life-OS-Career/memory/MEMORY.md — update "Status" section to mention new plan version

## Rules
- Never overwrite existing plan manifests — only append "Superseded by" line
- Never modify phase files that already exist (those are maintained by /update-status)
- Never delete CHANGELOG entries
- If no new phases (only step changes within existing phases), skip Step 3
- Today's date: use currentDate from context if available, else check via Bash `date +%Y-%m-%d`
