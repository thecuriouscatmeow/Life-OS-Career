---
name: add-achievement
description: Guidelines and strict rules for adding new achievements to tracking systems (Notion/SQLite)
arguments:
  - name: none
    description: "No arguments required, just guidelines to read"
    required: false
---

# Add Achievement Guidelines

When adding a new achievement to the Notion or SQLite database, adhere to the following strict guidelines to prevent systemic rendering issues within the resume generation pipelines.

## Critical Instructions

When creating or importing a new achievement, you MUST ensure absolute consistency with existing entries to prevent the resume or portfolio pipelines from creating duplicate or orphaned company blocks.

1. **Verify Existing Roles/Titles**:
   Before adding a new achievement, check the existing database (e.g., via `sqlite3 db/career.db "SELECT DISTINCT role, company FROM achievements"`) to see the exact spelling and casing of the historical role for that company.
   - *Example issue*: If you add an achievement with the role "Software Developer" but all previous entries for that company use "Software Engineer", the resume renderer will split this company into two separate job sections.
   - **Rule**: Always map your new achievement to the existing overarching Title for that company.

2. **Match Company Names Exactly**:
   Ensure the `company` field exactly matches existing records (e.g., "ECOWELL Health & Beauty Pvt Ltd" vs "Ecowell"). The grouping logic relies on exact string matches `Company + Role`.

3. **Date Consistency**:
   - For an ongoing role, ensure `date_end` is either null or explicitly omitted so the renderer tags the group header with "Present".
   - If you provide a strict `date_end` for an individual achievement (e.g. `2026-03-20`), the overall company header will absorb that end date instead of showing "Present". Usually, you want to leave `date_end` blank for current jobs.

4. **Formatting metrics**:
   - Use `\textbf{metric}` for bolding critical keywords or statistics if the renderer uses a LaTeX template. The engine is configured to securely pass raw formatting through without double-escaping.

## Verification

After adding the achievement to Notion and sinking to SQLite, always run a render check (e.g., `python scripts/test_render.py` or re-render your specific variant) and inspect the console logs to ensure the achievement properly merged into the existing target company block, rather than creating a new 1-bullet orphan chunk under a slightly misnamed title.
