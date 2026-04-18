---
name: new-adr
description: Create a new Architecture Decision Record (ADR)
---

# Create New ADR

Read docs/adrs/ADR_TIMELINE.md to find the highest existing ADR number. New ID = that number + 1.

Ask the user: "What decision are you recording? (one sentence)"
Ask the user: "What does this affect? (files, phases, or 'all')"

Create docs/adrs/ADR-{NNN}-{slug}.md with this template:

---
# ADR-{NNN}: {Title}
Date: {TODAY} | Status: ACCEPTED | Project: Career OS

## Context
{user describes the problem that forced this decision}

## Decision
{what was chosen}

## Alternatives Rejected
- {option}: rejected because {reason}

## Consequences
+ {benefit}
- {tradeoff}

## Affects
- files: {list}
- phases: {list}
- supersedes: {ADR-NNN if applicable, else none}
---

After creating the file, append a row to docs/adrs/ADR_TIMELINE.md:
| ADR-{NNN} | {TODAY} | {Title} | {Affects summary} | pending sync |

Confirm the file was created and tell the user: "ADR-{NNN} created. Run /update-status at end of session to sync to Notion."
