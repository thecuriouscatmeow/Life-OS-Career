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

4. **Run post-build audit before rendering**:
   ```python
   from src.resume_auditor import audit_resume
   warnings = audit_resume(resume)
   ```
   Show all warnings to the user as a numbered list. If empty, confirm "Audit clean ✓".
   
   Show a QA summary table:
   | Company | Bullets | Flags |
   |---|---|---|
   | ... | ... | ... |
   
   Fix any warnings before proceeding to render.

5. **Render the .tex file**:
   ```bash
   python scripts/render_tex.py $variant_name
   ```
   
   > **Render rule:** Use `render_tex.py` for ALL renders — initial render after build,
   > re-renders after manual JSON edits, and format/spacing iterations.  
   > Only use `render_resume.py` (or call `build_resume()` directly) when regenerating
   > content from SQLite — new job target, persona change, or achievement updates.

6. **QA audit the generated resume — ALWAYS do this before reporting to user**:

   **a. Check role distribution** — every company the candidate has worked at should appear.
   If a company is missing entirely, the builder's tag-scoring dropped all its achievements.
   Fix by checking the achievements for that company and their tag overlap with the job.

   **b. Check bullet quality** — if a bullet reads like a raw technical action dump rather than
   a resume-ready sentence, `bullet_variants` is `None` for that achievement and the builder
   fell back to the raw `action` field. Flag and rewrite those bullets before saving.

   **c. Minimum bullets per role** — the current role (most recent job, no `end_date`) should
   have at least 2–3 bullets. If it has fewer, top-scoring achievements from that company were
   blocked by the global `max_achievements` limit being filled by other companies. In this case:
   - Identify the missing high-impact achievements from that company
   - Add their polished bullets manually to the `.tex` and `resume.json`
   - Store `bullet_variants` in SQLite + Notion so future builds catch them automatically

   **d. Check chronological ordering** — roles in Experience must be reverse-chronological
   (current/most recent first). The builder sorts by bullet count (relevance proxy), NOT date.
   Always reorder manually if needed after rendering the `.tex`.

   **e. Show the user a summary table** with:
   - Each company | bullet count | any QA flags (missing, raw fallback, ordering issue)

7. **If the user wants changes**:
   - Adjust persona settings or achievement selection
   - Re-run the build with updated parameters
   - Save the updated variant

8. **Report results**:
   - Path to generated `resume.json` and `resume.tex`
   - Summary of what was included
   - Any manual fixes applied beyond what the builder produced
   - Next step: compile with `pdflatex resume.tex` inside the variant folder
   - Suggest next step: `/create-cover-letter` to upload the resume to Vercel Blob and generate outreach messages with tracking links

## Error Handling
- If no database: tell user to run `python scripts/init_sqlite.py`
- If no achievements: tell user to import data or sync from Notion
- If persona not found: list available personas

## Environment
- Project root: `/Users/thecuriousbox/Life_OS/Career`
- Database: `db/career.db`
- Output: `resume_variants/<variant_name>/resume.json`


### Company-Centric Architecture Updates
- Pre-build step: Query the SQLite `companies` table using `company_id`.
- Inject `positioning_notes` into the prompt context to tailor LaTeX output.
