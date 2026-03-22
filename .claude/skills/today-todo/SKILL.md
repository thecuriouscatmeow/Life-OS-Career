---
name: today-todo
description: Show today's job search priorities — overdue CRM contacts, interview prep, deadlines, stale applications
---

# Today's Job Search TODO

Aggregate and display today's action items across CRM and job pipeline.

## Steps

### 1. Run the daily brief

```python
import sys
sys.path.insert(0, '.')
from src.daily_brief import get_daily_brief
from src.utils import today_iso

brief = get_daily_brief()
date = brief["date"]
crm  = brief["crm_overdue"]
jobs = brief["job_pipeline"]

total_actions = (
    len(crm)
    + len(jobs["offer_decisions"])
    + len(jobs["interview_prep"])
    + len(jobs["upcoming_deadlines"])
    + len(jobs["stale_applications"])
    + len(jobs["stale_preparing"])
)
print(f"DATE={date} TOTAL={total_actions}")
print(f"CRM={len(crm)}")
print(f"OFFERS={len(jobs['offer_decisions'])}")
print(f"INTERVIEWS={len(jobs['interview_prep'])}")
print(f"DEADLINES={len(jobs['upcoming_deadlines'])}")
print(f"STALE_APPLIED={len(jobs['stale_applications'])}")
print(f"STALE_PREP={len(jobs['stale_preparing'])}")

# Serialize for display
import json
print("---JSON---")
print(json.dumps(brief, indent=2, default=str))
```

Capture the JSON output for formatting in step 2.

### 2. Display the brief

Format the results as a clean, prioritized daily brief. Use the structure below. Only show sections that have items — skip empty sections silently.

---

**🗓 Today's Job Search Brief — <DATE>**

**🚨 Immediate Action** *(offers, interview prep)*

If `offer_decisions` is non-empty:
```
📬 Offers to respond to:
  • <company> — <title>  [status: offer]
    → Decision needed. Reply or negotiate.
```

If `interview_prep` is non-empty:
```
🎯 Interview prep:
  • <company> — <title>
    → Review role requirements. Prep stories.
```

**📅 Due Soon** *(deadlines within 5 days)*

If `upcoming_deadlines` is non-empty:
```
⏰ Upcoming deadlines:
  • <company> — <title>  (deadline: <date>, <N> days away)
```

**📬 CRM Follow-ups** *(overdue contacts)*

If `crm_overdue` is non-empty:
```
👥 Overdue follow-ups (<N> contacts):
  • <name> (<relationship_type> at <company>)  — <overdue_reason>
    → /update-crm <name>
```

**📋 Pipeline Review** *(stale jobs)*

If `stale_applications` is non-empty:
```
🕐 Stale applications (no response in 14+ days):
  • <company> — <title>  (<days_stale>d since applied)
    → Consider reaching out to a contact at this company.
```

If `stale_preparing` is non-empty:
```
📝 Preparing but not applied (7+ days):
  • <company> — <title>  (<days_stale>d in preparing)
    → Time to apply or drop.
```

If everything is empty, say:
```
✅ All clear — no urgent actions today.
```

---

### 3. Offer next steps

After displaying the brief:
- If CRM follow-ups exist: suggest `/update-crm <name>` for the top contact
- If interviews exist: suggest `/create-resume` to prepare a tailored version
- If stale applications or overdue CRM: suggest adding a NOTION_TOKEN to enable two-way sync

## Error Handling

- **DB not found** → tell user to run `python scripts/init_sqlite.py`
- **No data** → show "All clear" message
- **Import error** → check that `.venv` is active or `src/` is in the Python path

## Environment

- Project root: `/Users/thecuriousbox/Life_OS/Career`
- Module: `src/daily_brief.py`
- Uses `src/crm.get_overdue_followups()` + `job_tracking` table directly
