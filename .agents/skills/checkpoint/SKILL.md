---
name: checkpoint
description: Plain-text session state dump for context-limit handoffs. No tool calls — fill from conversation context only.
arguments: []
---

# Checkpoint — Session State Dump

Output the following template filled with current session state.
**Do NOT run any tools.** Read all values from conversation context only.

---

## Active Variant
- **Name:** [variant name, e.g. `pwc-associate-aiml`]
- **Path:** `resume_variants/[variant-name]/`
- **Files:** resume.json ✓ / resume.tex ✓ (or note if stale)

## Last 3 Changes
1. [Most recent — what changed and why]
2. [Second most recent]
3. [Third most recent]

## Current Resume State
- **Header title:** [value]
- **Roles:** [count] — [company names]
- **Projects:** [count] — [project names]
- **Skills categories:** [list]
- **Audit warnings:** [list, or "none / not run"]

## Pending Issues
- [Unresolved warnings or known problems]
- [Manual JSON edits not yet re-rendered]
- [Template changes not yet tested in Overleaf]

## Next Action
[Single concrete command or step, e.g.:]
- `python scripts/render_tex.py pwc-associate-aiml` — re-render after JSON edits
- `/create-resume --job-id X` — regenerate from SQLite with new achievements
- Fix raw fallback bullet at [company], then re-render

---
*Hand this to the next agent verbatim as session context.*
