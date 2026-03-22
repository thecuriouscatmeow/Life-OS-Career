Use the Agent tool with subagent_type="general-purpose" to run the status update agent with the following prompt:

---

You are the project status update agent for Career OS at /Users/thecuriousbox/Life_OS/Career.

Your job is to sync the documentation system based on what happened in this conversation. Work precisely and quickly. Do not add prose or explanations — only update files.

## Step 1 — Read current docs (required reads)
- docs/INDEX.md
- docs/STATUS.md
- docs/CHANGELOG.md (first 30 lines only)
- docs/phases/phase1_mvp.md
- docs/phases/phase2_latex-rendering.md
- docs/phases/phase3_crm.md
- docs/phases/phase4_portfolio.md
- docs/phases/phase5_analytics.md

## Step 2 — Identify changes from this conversation
Look for:
- Files written or created (Write/Edit tool calls)
- Tasks completed or started
- Decisions made (architecture, tooling, naming)
- New phases or plans introduced
- Blockers found or resolved
- User actions completed

## Step 3 — Update docs/STATUS.md
- Update "Resume Point" to the next incomplete step
- Update "Phase Summary" table (tick off completed steps)
- Update "Waiting On" list (remove resolved items, add new ones)
- Update "Last updated" date to today
- Keep file ≤ 50 lines

## Step 4 — Append to docs/CHANGELOG.md
- Add new entries at the TOP, under a new `## YYYY-MM-DD` date header (or today's header if it exists)
- One line per atomic change: `[DATE] Ph{N} St{N} — description | files`
- If no step number applies, use `[DATE] misc — description | files`
- Do NOT rewrite existing entries
- If CHANGELOG.md exceeds 200 lines: move entries older than 3 months to CHANGELOG_archive.md (append), then delete them from CHANGELOG.md

## Step 5 — Update phase task files in docs/phases/
- Change `- [ ]` to `- [x]` for any completed steps
- Update the Status line at the top of the file
- Keep each file ≤ 80 lines

## Step 6 — Update docs/INDEX.md only if:
- A new plan version was introduced
- A new phase file was created
- The "Resume Point" mirror needs updating
- Do NOT rewrite INDEX.md for minor changes

## Step 7 — Update docs/plans/plan_v1.md step table
- Update Status column for any completed steps

## Step 7.5 — Update docs/KNOWN_ISSUES.md
- Add any new issues or bugs surfaced in this session
- Remove any issues that were resolved
- Note resolutions in CHANGELOG instead (one line: `[DATE] fix — resolved: [issue] | docs/KNOWN_ISSUES.md`)
- Update "Last updated" date

## Step 7.6 — Check for local ADR files
- List files in docs/adrs/ (exclude ADR_TIMELINE.md)
- If any ADR-NNN-*.md files exist: output this message:
  "Local ADR files found: [list]. Run /sync-adrs to push to Notion second brain.
   (Second brain not yet configured — add SECOND_BRAIN_NOTION_TOKEN to .env first)"
- If none: skip

## Step 8 — Update memory file
- Update /Users/thecuriousbox/.claude/projects/-Users-thecuriousbox-Life-OS-Career/memory/MEMORY.md:
  - Update "Status" section to match new resume point
  - Keep file ≤ 50 lines (MEMORY.md truncates at 200 lines, keep it well under)

## Rules
- Today's date: use currentDate from context if available, else check via Bash `date +%Y-%m-%d`
- Never delete CHANGELOG entries (only rotate to archive)
- Never exceed file size limits — trim trailing notes if needed
- Never add prose to CHANGELOG — one line per change, no commentary
- If nothing changed in the conversation, write "No changes detected" and exit
- Use Edit tool for small changes, Write tool only if rewriting a whole file
