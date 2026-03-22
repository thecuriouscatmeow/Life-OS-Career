---
name: create-resume
description: Generate a tailored resume variant from achievements
arguments:
  - name: persona
    description: "Persona to use (default: 'default')"
    required: false
  - name: job_id
    description: "Target job ID to tailor resume to (optional)"
    required: false
  - name: name
    description: "Variant name for the output folder (auto-generated if omitted)"
    required: false
---

# Create Resume Variant

Generate a tailored resume by selecting relevant achievements and assembling a structured resume JSON.

## Steps

1. **Determine parameters**:
   - Persona: use `$persona` if provided, otherwise "default"
   - Target job: use `$job_id` if provided (look up in SQLite for tag matching)
   - Variant name: use `$name` if provided, otherwise auto-generate

2. **Check prerequisites**:
   - Verify SQLite database exists at `db/career.db`
   - Verify achievements exist in the database
   - If no achievements, inform user they need to import data first (Phase 2)

3. **Build the resume** using `src/resume_builder.py`:
   ```python
   from src.resume_builder import build_resume
   resume = build_resume(
       persona_name="$persona" or "default",
       target_job_id="$job_id" or None,
       variant_name="$name" or None,
   )
   ```

4. **Review the generated resume** with the user:
   - Show number of achievements selected
   - Show experience section (roles and bullet counts)
   - Show skills derived from tags
   - Show tag coverage (if targeting a specific job)

5. **If the user wants changes**:
   - Adjust persona settings or achievement selection
   - Re-run the build with updated parameters
   - Save the updated variant

6. **Report results**:
   - Path to generated `resume.json`
   - Summary of what was included
   - Next steps: In Phase 2, this will also generate `.tex` for Overleaf

## Error Handling
- If no database: tell user to run `python scripts/init_sqlite.py`
- If no achievements: tell user to import data or sync from Notion
- If persona not found: list available personas

## Environment
- Project root: `/Users/thecuriousbox/Life_OS/Career`
- Database: `db/career.db`
- Output: `resume_variants/<variant_name>/resume.json`
