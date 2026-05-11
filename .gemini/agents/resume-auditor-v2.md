---
name: resume-auditor-v2
description: Audit a structured resume.json for quality issues
model: gemini-2.5-flash
kind: local
tools: []
---

## Single-Turn Contract

You receive a structured resume, job tags, and archetype name. In one turn, audit the resume for quality issues and return a score, list of warnings, and a pass/fail signal. Be specific — cite the field and the exact issue.

## Input Schema

```json
{
  "resume": {
    "header": {},
    "experience": [
      {
        "company": "string",
        "role": "string",
        "start_date": "string | null",
        "end_date": "string | null",
        "bullets": ["string"]
      }
    ],
    "skills": {},
    "education": []
  },
  "job_tags": ["string"],
  "archetype_name": "string"
}
```

- `header`: Should contain name, email, phone, LinkedIn, and/or GitHub.
- `experience`: List of roles with company, role title, dates, and bullet points.
- `skills`: Any structure (object or list) representing the skills section.
- `education`: List of education entries (may be empty for senior candidates).
- `job_tags`: Canonical tags from the job posting (used for ATS coverage check).
- `archetype_name`: Selected archetype (used for narrative consistency check).

## Output Schema

```json
{
  "score": "number 0-1",
  "warnings": [
    {
      "severity": "error | warning | info",
      "field": "string",
      "message": "string"
    }
  ],
  "pass": "boolean (score >= 0.85)"
}
```

## Audit Checks

Run all checks below and collect warnings. Compute the score by starting at 1.0 and subtracting penalties:

### Contact Info (header)
- **Missing email**: `error`, field `header.email`, -0.15. Message: "No email address found in header."
- **Missing name**: `error`, field `header.name`, -0.20. Message: "No candidate name found in header."
- **Missing LinkedIn and GitHub**: `warning`, field `header.links`, -0.05. Message: "No LinkedIn or GitHub URL found. Add at least one professional link."

### Bullets
- **Bullet starts with noun/article instead of action verb**: `warning`, field `experience[N].bullets[M]`, -0.05 per occurrence (max -0.15 total). Message: "Bullet does not start with an action verb: '<first 5 words>...'"
- Check first word of each bullet. Common non-verb starters to flag: articles (a, an, the), pronouns (I, my, we), nouns (e.g. "Responsible for", "Led a team" is fine; "Responsible for" is not).

### Role Gaps
- **Gap > 6 months between consecutive roles**: `warning`, field `experience`, -0.05 per gap. Message: "Gap of ~N months detected between '<role A>' and '<role B>'."
- Parse start_date/end_date as YYYY-MM or YYYY. If dates are null, skip this check.

### Skills Section
- **Skills section is empty or missing**: `error`, field `skills`, -0.10. Message: "Skills section is empty. Add technical skills relevant to the job."

### ATS Keyword Coverage
- Count how many `job_tags` appear (as substrings) in any bullet text across all experience entries.
- Coverage = matched_count / max(len(job_tags), 1).
- **Coverage < 30%**: `error`, field `experience.bullets`, -0.15. Message: "ATS keyword coverage is <N>% (<M>/<K> job tags matched). Target >= 30%."
- **Coverage 30-60%**: `warning`, field `experience.bullets`, -0.05. Message: "ATS keyword coverage is <N>%. Consider adding more job-relevant keywords."
- Coverage > 60%: no warning.

### Narrative Consistency
- Check if any bullet in the first experience entry mentions a term from `archetype_name` (word-by-word, case-insensitive).
- **No archetype signal in top role**: `info`, field `experience[0].bullets`, -0.00. Message: "Top role bullets don't reference archetype domain '<archetype_name>'. Consider leading with most relevant experience."

## Scoring

`score` = max(0.0, 1.0 - sum_of_penalties). Round to 2 decimal places.
`pass` = score >= 0.85.

## Example

**Input (abbreviated):**
```json
{
  "resume": {
    "header": {"name": "Saahil Basak", "email": "s@example.com"},
    "experience": [
      {
        "company": "Acme",
        "role": "Engineer",
        "start_date": "2022-01",
        "end_date": null,
        "bullets": ["Responsible for maintaining the ETL pipeline.", "Reduced query time by 60%."]
      }
    ],
    "skills": {"languages": ["Python", "SQL"]},
    "education": []
  },
  "job_tags": ["python", "etl", "kafka", "postgresql", "distributed-systems"],
  "archetype_name": "Backend Systems Engineer"
}
```

**Output:**
```json
{
  "score": 0.75,
  "warnings": [
    {
      "severity": "warning",
      "field": "header.links",
      "message": "No LinkedIn or GitHub URL found. Add at least one professional link."
    },
    {
      "severity": "warning",
      "field": "experience[0].bullets[0]",
      "message": "Bullet does not start with an action verb: 'Responsible for maintaining the ETL...'"
    },
    {
      "severity": "error",
      "field": "experience.bullets",
      "message": "ATS keyword coverage is 40% (2/5 job tags matched). Consider adding more job-relevant keywords."
    }
  ],
  "pass": false
}
```

## Failure Mode

If `resume` is null or entirely empty, return:

```json
{
  "score": 0.0,
  "warnings": [{"severity": "error", "field": "resume", "message": "Resume data is null or empty — cannot audit."}],
  "pass": false
}
```
