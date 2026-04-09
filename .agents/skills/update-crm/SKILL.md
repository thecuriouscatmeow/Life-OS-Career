---
name: update-crm
description: Log an interaction and/or update the follow-up date for a named CRM contact
arguments:
  - name: contact
    description: Name (or partial name) of the contact to update
    required: false
---

# Update CRM Contact

Log an interaction with a networking contact and/or set their next follow-up date.

## Steps

### 1. Identify the contact

If the user supplied a name argument, search for it. Otherwise ask:
> "Who do you want to update? Give me a name or partial name."

Run Python to find matching contacts:

```python
import sys
sys.path.insert(0, '.')
from src.crm import find_contact_by_name

matches = find_contact_by_name("<name>")
for c in matches:
    print(f"{c['id'][:8]}  {c['name']}  [{c['relationship_type']}]  {c.get('company', '')}")
```

If **0 matches**: ask the user if they want to create a new contact (offer to call `create_contact`).

If **1 match**: confirm with user before proceeding:
> "Found: **<name>** (<relationship_type> at <company>). Updating this contact?"

If **2+ matches**: show the list and ask which one.

Capture the full `id` of the chosen contact.

### 2. Collect update details

Ask (or parse from the user's message if already provided):

1. **Interaction to log?** — If yes, collect:
   - `interaction_type`: one of `message`, `email`, `call`, `meeting`, `referral`, `note`
   - `notes`: brief summary of what happened (e.g. "Replied to cold outreach, interested in chatting")
   - `interaction_date`: date of interaction — default today (`2026-03-10`); ask only if different date

2. **Set a follow-up date?** — Ask: "When should you follow up? (e.g. 'in 5 days', 'next Monday', or a date like 2026-03-17)"
   - Convert natural language to `YYYY-MM-DD`
   - If user says "no follow-up" or skips, leave unchanged

### 3. Apply the updates

Run Python to log the interaction (if provided):

```python
import sys
sys.path.insert(0, '.')
from src.crm import log_interaction, set_follow_up, get_contact

contact_id = "<full_id>"

# Log interaction (if user provided one)
updated = log_interaction(
    contact_id=contact_id,
    interaction_type="<type>",
    notes="<notes>",
    interaction_date="<YYYY-MM-DD>",  # omit param to default to today
)
print(f"Logged: {updated['name']}")
```

Run Python to set follow-up (if user provided one):

```python
import sys
sys.path.insert(0, '.')
from src.crm import set_follow_up

updated = set_follow_up("<full_id>", "<YYYY-MM-DD>")
print(f"Follow-up set: {updated['follow_up_date']}")
```

### 4. Update Notion (best-effort)

Use `mcp__plugin_Notion_notion__notion-search` to find the contact's page in the CRM Contacts database.
- Database ID: read `NOTION_CRM_DB_ID` from `.env` (value: `d8b68798-7718-45cc-8f51-7b3441c4a88a`)
- Search by contact name

If found, update the page with `mcp__plugin_Notion_notion__notion-update-page`:
- Update `Follow Up Date` property with the new date (if set)
- Append an interaction note to the page body (if logged)

If Notion update fails or page not found, skip silently — SQLite is the local source of truth.

### 5. Check for overdue contacts (optional)

After the update, optionally show the user if they have other overdue contacts:

```python
import sys
sys.path.insert(0, '.')
from src.crm import get_overdue_followups

overdue = get_overdue_followups()
# Exclude the contact we just updated
overdue = [c for c in overdue if c['id'] != "<full_id>"]
if overdue:
    print(f"{len(overdue)} other overdue contacts:")
    for c in overdue[:5]:
        print(f"  - {c['name']} ({c['relationship_type']}): {c['overdue_reason']}")
```

Only show this if there are overdue contacts — don't mention it otherwise.

### 6. Report results

Tell the user:
- ✅ Interaction logged: **<type>** with **<name>** on <date>
- 📅 Follow-up set for: <date> (or "no follow-up set" if skipped)
- 🔔 If there are overdue contacts: show the count and names

Suggest next steps:
- `/update-crm <another name>` to log more interactions
- `/today-todo` to see your full daily priority list (once that skill is built)

## Error Handling

- **Contact not found** → offer to create a new contact via `create_contact`
- **Invalid interaction type** → remind user of valid types: `message`, `email`, `call`, `meeting`, `referral`, `note`
- **Invalid date format** → ask for a `YYYY-MM-DD` date
- **SQLite DB missing** → tell user to run `python scripts/init_sqlite.py`
- **Notion update fails** → skip and note it; SQLite is still updated

## Environment

- Project root: `/Users/thecuriousbox/Life_OS/Career`
- Python: use `python3` or activate `.venv` first
- CRM module: `src/crm.py`
- Notion CRM DB ID: `d8b68798-7718-45cc-8f51-7b3441c4a88a`
- Notion auth handled by plugin — no `NOTION_TOKEN` needed for MCP calls


### Company-Centric Architecture Updates
- CRM contact retrieval will now be enriched by `company_id`.
- Group outreach tracking by company.
