---
name: create-resume
description: Generate a tailored resume via subagent-driven bullet selection, audit, and rendering
arguments:
  - name: job_id
    description: "Target job ID (from SQLite job_tracking table)"
    required: true
  - name: name
    description: "Variant name for output folder (auto-generated if omitted)"
    required: false
---

# Create Resume — v2

Generate a tailored resume via deterministic assembly + subagent-driven bullet selection and audit.

**No free-form synthesis in main context.** Role ordering, bullet scoring, and audit all route through named subagents or deterministic code. Main context = orchestration only.

## Steps

### Step 1 — Load context from SQLite

```python
import sqlite3, json
conn = sqlite3.connect('db/career.db')

# Load job
job = conn.execute("SELECT * FROM job_tracking WHERE id LIKE ? OR id = ?", [f"{job_id}%", job_id]).fetchone()
# → get job title, description, tags (via job_tags JOIN tags), company

# Load company
company = conn.execute("SELECT * FROM companies WHERE name = ?", [job["company"]]).fetchone()

# Load job tags
job_tags = [r[0] for r in conn.execute(
    "SELECT t.name FROM tags t JOIN job_tags jt ON t.id=jt.tag_id WHERE jt.job_id=?", [job["id"]]
).fetchall()]
```

If job not found: "Job {job_id} not found in SQLite. Run /import-job first." and halt.

### Step 2 — Confirm archetype (Haiku if not set)

Check `job_tracking.archetype_id`:
- **Set:** Load archetype from `data/archetypes/<name>.json` or `archetypes` table. Confirm to user: "Using archetype: {name}".
- **Not set:** Dispatch `archetype-selector` subagent (Haiku) with job_tags, job_title, seniority. Present result to user: "Suggested archetype: {name} ({confidence:.0%}). Confirm? [yes/change]". Update job_tracking.archetype_id on confirm.

### Step 3 — Load achievements filtered by archetype

```python
# Load archetype
archetype = json.loads(Path(f"data/archetypes/{archetype_name}.json").read_text())
priority_tags = archetype["priority_tags"]
tag_weights = archetype["tag_weights"]

# Fetch achievements that have ANY overlap with priority_tags
placeholders = ",".join("?" * len(priority_tags))
achievements = conn.execute(f"""
    SELECT a.*, r.title as role_title, r.start_date, r.end_date, c.name as company_name
    FROM achievements a
    JOIN roles r ON a.role_id = r.id
    JOIN companies c ON r.company_id = c.id
    JOIN achievement_tags at ON a.id = at.achievement_id
    JOIN tags t ON at.tag_id = t.id
    WHERE t.name IN ({placeholders})
    GROUP BY a.id
    HAVING a.impact_score >= ?
""", [*priority_tags, archetype.get("min_impact_score", 5)]).fetchall()
```

Score each achievement: `score = sum(tag_weights.get(tag, 1.0) for tag in achievement_tags if tag in priority_tags)`. Sort descending. Take top 15.

### Step 4 — Bullet variant selection per achievement (Haiku picker → Sonnet generator on miss)

For each selected achievement:

1. Query bullet_variants table: `SELECT * FROM bullet_variants WHERE achievement_id = ?`
2. If variants exist: dispatch `bullet-variant-picker` subagent (Haiku) with achievement, variants, job_tags, archetype_name
   - mode=`picked`: use that variant_id
   - mode=`none_suitable`: dispatch `bullet-variant-generator` subagent (Sonnet) → insert new row into bullet_variants table + Notion
3. If no variants: dispatch `bullet-variant-generator` (Sonnet) directly → insert new row

Collect: list of `{achievement_id, variant: {id, text, bold_spans, ats_keywords}}`

### Step 5 — Assemble resume.json + Generate categorized skills (deterministic, no LLM)

Group selected achievements by role. Sort roles reverse-chronologically by `role.end_date` (NULL = current role = sort first).

**CRITICAL: Skills generation is now fully algorithmic** via `src/skill_generator.py`:

```python
from src.skill_generator import generate_skills

# Inside resume assembly:
skills = generate_skills(
    achievements=selected_achievements,
    job_tags=job_tags,
    archetype_name=archetype_name,  # e.g., "backend-systems"
    max_per_category=15
)
# Returns: {
#   "languages": ["Go", "TypeScript", "Python"],
#   "databases": ["PostgreSQL", "MongoDB"],
#   "infrastructure": ["AWS", "Docker", "Kubernetes"],
#   ...
# }
# Guarantees: max 4 categories, each ≤15 items, no empty categories
```

Full resume structure:

```python
resume = {
    "header": persona_header,  # from data/personas/default.json
    "experience": [
        {
            "company": company_name,
            "role": role_title,
            "start_date": role.start_date,
            "end_date": role.end_date,
            "location": role.location,
            "bullets": [
                {"text": v["text"], "bold_spans": v["bold_spans"]}
                for v in role_variants sorted by achievement.impact_score desc
            ]
        }
        for role in sorted_roles
    ],
    "skills": skills,  # From generate_skills() above
    # Skills is a dict with semantic categories (not a flat list)
    # Schema requires: dict type, each category ≤15 items, minProperties=1
    # LaTeX template (resume.tex.j2:174) loops over skills.items()
    "education": persona_education,
    "archetype_id": archetype["id"],
    "narrative_id": job.get("narrative_id") or None
}
```

Write to `resume_variants/{variant_name}/resume.json`.

**Skill Generation Algorithm:**
1. Extract tags from achievements with impact_score ≥ 7.0, count frequency
2. Categorize all extracted tags by semantic type (language, framework, database, etc.)
3. Merge job_tags strategically (fill weak categories first)
4. Curate by frequency × archetype_boost × job_match_bonus
5. Format tags for display (go → Go, postgresql → PostgreSQL)
6. Enforce max 15/category, drop empty categories, keep top 4 only
7. Return categorized dict

This replaces the previous flat "Technologies" category that produced 71-item dumps and violated schema.

### Step 6 — Dispatch `resume-auditor-v2` subagent (Haiku)

Dispatch with: `{resume: resume_dict, job_tags: job_tags, archetype_name: archetype_name}`

Expected output: `{score: 0-1, warnings: [{severity, field, message}], pass: bool}`

### Step 7 — Dispatch `ats-bolding-check` subagent (Haiku) for each bullet

For each bullet: dispatch `ats-bolding-check` with `{text, bold_spans}`.
Collect all bullets where `passes=false` — include in review table as "bolding needs fix".

After all bullets checked, compute ATS coverage:
```python
all_ats_keywords = set(kw for v in selected_variants for kw in v["variant"]["ats_keywords"])
ats_coverage = len(all_ats_keywords & set(job_tags)) / max(len(job_tags), 1)
```

### Step 8 — User review gate

Present audit results:

```
Audit score: {score:.0%} — {'✅ PASS' if pass else '❌ FAIL'}

Warnings:
{each warning as: [severity] field: message}

Bolding issues:
{each failing bullet — show text + current bold_spans + suggested_spans}

QA table:
| Role | Company | Bullets | Flags |
|---|---|---|---|
```

Ask: **"Accept this resume, revise specific bullets, or regenerate? [accept/revise/regenerate]"**

- `accept`: proceed to Step 9
- `revise`: ask which bullets to fix → re-dispatch picker or generator for those achievements only → re-run audit → loop back to this step
- `regenerate`: restart from Step 3 with different parameters (e.g. lower min_impact_score)

### Step 9 — Render .tex

**CRITICAL REQUIREMENT:** Before rendering, set `data['header']['title']` to the target job's title:

```python
# Fetch job title from database
job_record = conn.execute("SELECT title FROM job_applications WHERE id = ?", [job_id]).fetchone()
data['header']['title'] = job_record['title']  # e.g., "Frontend Developer", "Backend Engineer"
# DO NOT use hardcoded titles — always pull from job_applications.title
```

Then render:
```bash
python scripts/render_tex.py {variant_name}
```

**Why:** The resume header should always match the position being applied for. This ensures relevance and shows the hiring manager the resume is tailored to their specific role.

If render fails: show full error, ask user to fix template/data.

### Step 10 — Persist resume_versions

```python
from src.schema_validator import validate
import uuid, json
from datetime import datetime

record = {
    "id": str(uuid.uuid4()),
    "name": variant_name,
    "persona": "default",
    "target_job_id": job_id,
    "archetype_id": archetype["id"],
    "narrative_id": job.get("narrative_id"),
    "output_dir": f"resume_variants/{variant_name}",
    "created_at": datetime.utcnow().isoformat()
}
validate(record, "resume_version")  # from src/schema_validator.py
# Insert into resume_versions table
# Create Notion page in Resume Versions DB
```

### Step 11 — Report

```
✅ Resume generated: {variant_name}

Files:
  resume_variants/{variant_name}/resume.json
  resume_variants/{variant_name}/resume.tex

Audit: {score:.0%} {'✅' if pass else '⚠️'}
Roles: {len(roles)} | Bullets: {total_bullets} | ATS coverage: {ats_coverage:.0%}

Next step: /create-cover-letter --job_id={job_id} to generate outreach messages
```

## Error Handling

| Error | Action |
|---|---|
| Job not found | Halt, suggest /import-job |
| No achievements after filtering | Lower min_impact_score or check tag coverage |
| Subagent failure (schema invalid, timeout, empty response) after 2 retries | Halt, show full error output, ask user for direction |
| Render .tex fails | Show pdflatex error, ask user to fix template |
| Audit score < 0.85 | Surface warnings, require user accept or revise before proceeding |
