# Phase 5 — Analytics
Plan: v1 | Steps: 32–35 | Status: ⬜ Not started

## Tasks
- [ ] **Step 32** — Analytics data model (per-variant application tracking)
- [ ] **Step 33** — Resume effectiveness metrics (applications sent / responses / interviews)
- [ ] **Step 34** — High-performing achievement combination detection
- [ ] **Step 35** — Analytics dashboard or report output (CLI or Notion view)

## Key Files
- `src/analytics.py` (to be created)
- SQLite analytics tables (extend db/schema.sql)
- `resume_variants/` — source of variant metadata

## Notes
- Depends on Phase 1 (job tracking) and Phase 2 (resume variants) being in active use
- Achievement combination detection: tag overlap analysis across high-response variants
