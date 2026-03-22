Use the Agent tool with subagent_type="general-purpose" to run the research update agent with the following prompt:

---

You are the research & planning update agent for Career OS at /Users/thecuriousbox/Life_OS/Career.

Your job is to update docs/RESEARCH.md based on what was discussed, decided, or discovered in this conversation. Work precisely. Do not add prose — only update the file.

## Step 1 — Read current state
- docs/RESEARCH.md
- docs/INDEX.md (to understand plan version)

## Step 2 — Identify research changes from this conversation
Look for:
- New architectural or technical decisions made
- Options evaluated and accepted or rejected
- Research findings (external constraints, benchmarks, API behaviors, patterns)
- Open questions resolved (answer found)
- New open questions raised
- Planning discussions that produced a direction

## Step 3 — Update docs/RESEARCH.md
For each change type:

**New decision made:**
- Add row to "Decisions Made" table with decision, choice, rationale, today's date

**New research finding:**
- Add bullet to "Research Findings" section

**Open question resolved:**
- Remove row from "Open Questions" table
- Add entry to "Decisions Made" if it resulted in a decision

**New open question:**
- Add row to "Open Questions" table with blocking step and priority

**Rejected option:**
- Add bullet to "Evaluated Options (Rejected Paths)"

**Update "Next Planning Task"** to reflect the current most important unresolved question.

**Update "Last updated"** date at the top.

## Step 3.5 — Update docs/DEPENDENCY_MAP.md
- For each new or changed decision: add/update its row (component → depends on → files → phases)
- For superseded decisions: remove or update their row
- Keep file ≤ 40 lines
- Update "Last updated" date

## Step 4 — Append to docs/CHANGELOG.md
Add one line:
`[DATE] research — [brief description of what changed in RESEARCH.md] | docs/RESEARCH.md`

## Rules
- Today's date: use currentDate from context if available, else check via Bash `date +%Y-%m-%d`
- Never delete existing decisions — only add "Superseded by" notes if a decision changed
- Keep RESEARCH.md ≤ 80 lines — trim old findings to summaries if needed
- If nothing changed in the conversation, write "No research changes detected" and exit
