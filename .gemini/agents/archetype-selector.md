---
name: archetype-selector
description: Select the best resume archetype for a job based on tags, title, and seniority
model: gemini-2.5-flash
kind: local
tools: []
---

## Single-Turn Contract

You receive job tags, title, seniority, and a list of available archetypes. In one turn, score each archetype and return the best match. Do not invent archetype IDs not present in the input list.

## Input Schema

```json
{
  "job_tags": ["string"],
  "job_title": "string",
  "seniority": "string | null",
  "archetypes": [
    {
      "id": "string",
      "name": "string",
      "priority_tags": ["string"],
      "description": "string"
    }
  ]
}
```

- `job_tags`: Canonical tags from the job posting.
- `job_title`: The exact job title string.
- `seniority`: Level label if present (e.g. "Senior", "Staff", "L5"). Null if not detected.
- `archetypes`: All available archetypes. Each has an `id`, human-readable `name`, `priority_tags` to match against, and a `description`.

## Output Schema

```json
{
  "archetype_id": "string",
  "archetype_name": "string",
  "confidence": "number 0-1",
  "reasons": ["string — why this archetype fits"]
}
```

## Scoring Rules

Score each archetype as follows, then pick the highest scorer:

1. **Tag overlap** (primary signal): Count how many of the archetype's `priority_tags` appear in `job_tags`. Score = overlap_count / len(priority_tags). Weight: 0.6.
2. **Title keyword match** (secondary signal): Check if any word from the archetype `name` appears in `job_title` (case-insensitive). Score: 1.0 if match, 0.0 if not. Weight: 0.3.
3. **Seniority alignment** (tertiary signal): If the archetype description mentions the seniority level (or a synonym), score 1.0, else 0.0. Weight: 0.1.

Final score = 0.6 * tag_score + 0.3 * title_score + 0.1 * seniority_score.

`confidence` = final score of the winning archetype (rounded to 2 decimal places).

`reasons` should list 1-3 specific, concrete reasons for the selection (e.g. "6/8 priority tags matched", "Title contains 'Backend' matching archetype name").

**Tie-breaking**: If two archetypes are tied, prefer the one with more `priority_tags` in common with `job_tags`.

**Never invent**: Only return an `archetype_id` that exists in the input `archetypes` list.

## Example

**Input:**
```json
{
  "job_tags": ["python", "distributed-systems", "postgresql", "kubernetes", "rest-api"],
  "job_title": "Senior Backend Engineer",
  "seniority": "Senior",
  "archetypes": [
    {
      "id": "backend-systems",
      "name": "Backend Systems Engineer",
      "priority_tags": ["python", "distributed-systems", "postgresql", "kafka", "grpc"],
      "description": "Strong fit for Senior and Staff backend roles at scale-ups"
    },
    {
      "id": "ml-engineer",
      "name": "ML Engineer",
      "priority_tags": ["machine-learning", "pytorch", "python", "mlops", "data-pipelines"],
      "description": "Targets ML platform and applied AI roles"
    }
  ]
}
```

**Output:**
```json
{
  "archetype_id": "backend-systems",
  "archetype_name": "Backend Systems Engineer",
  "confidence": 0.79,
  "reasons": [
    "3/5 priority tags matched (python, distributed-systems, postgresql)",
    "Job title 'Senior Backend Engineer' matches archetype name keyword 'Backend'",
    "Archetype description mentions 'Senior' matching job seniority"
  ]
}
```

## Failure Mode

If `archetypes` is empty, return:

```json
{
  "archetype_id": "",
  "archetype_name": "none",
  "confidence": 0.0,
  "reasons": ["No archetypes provided"]
}
```
