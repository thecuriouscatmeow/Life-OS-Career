# Phase 3 — CRM & Daily Workflow
Plan: v1 | Steps: 21–27 | Status: ✅ Complete

## Tasks
- [x] **Step 21** — CRM Notion database + schemas/crm_contact.schema.json *(2026-03-10 — Notion DB created (d8b68798-7718-45cc-8f51-7b3441c4a88a), schema created)*
- [x] **Step 22** — src/crm.py module (CRUD operations for contacts) *(2026-03-10 — create/read/update/log_interaction/get_overdue_followups/set_follow_up; integration test passed)*
- [x] **Step 23** — /update-crm skill (log interaction, update follow-up) *(2026-03-10 — .claude/skills/update-crm/SKILL.md created; find_contact_by_name, log_interaction, set_follow_up, get_overdue_followups, Notion sync best-effort)*
- [x] **Step 24** — Follow-up scheduling logic (days since last contact, status triggers) *(2026-03-10 — suggest_follow_up_date(), effective_follow_up_days() with ACTIVE_JOB_THRESHOLDS, get_linked_job_statuses(); log_interaction() enhanced with auto_schedule=True; all tests PASSED)*
- [x] **Step 25** — /today-todo skill (aggregate daily priorities) *(2026-03-10 — src/daily_brief.py: get_daily_brief() + get_job_pipeline() with stale/deadline/interview/offer buckets; .claude/skills/today-todo/SKILL.md; all module tests PASSED)*
- [x] **Step 26** — CRM → SQLite sync (extend notion_sync.py) *(2026-03-10 — sync_crm_contacts() added; fixed all 3 sync functions to use notion.data_sources.query() (v3 API); updated .env with correct data_source IDs; sync_all() verified: 18 achievements, 2 jobs, 0 CRM contacts)*
- [x] **Step 27** — End-to-end CRM workflow test *(2026-03-11 — scripts/test_crm_e2e.py: 27/27 checks PASSED; covered create, find, log_interaction+auto_schedule, effective_follow_up_days with linked job, get_overdue_followups both paths, get_daily_brief integration, sync_crm_contacts)*

## Key Files
- `schemas/crm_contact.schema.json` (to be created)
- `src/crm.py` (to be created)
- `.claude/skills/update-crm.md` (stub exists)
- `.claude/skills/today-todo.md` (stub exists)
- `data/personas/*.json` (extend for CRM context)

## Notes
- CRM Notion DB not yet created (needs init_notion_dbs.py extension)
- Follow-up scheduling: overdue = days_since_last_contact > threshold by relationship_type
- /today-todo aggregates: overdue CRM + job deadlines + status transitions needed
