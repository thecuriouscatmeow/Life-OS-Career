# Subagents — Reference for Skills Authors

Each subagent is a cold, single-turn unit: one JSON in, one JSON out. Skills dispatch them, validate the output, and handle retries. Never keep a subagent alive across turns.

---

## Contracts

| Subagent | Model | Input | Output | Used by |
|---|---|---|---|---|
| `job-parse-extract` | Sonnet | `scraped_markdown` | `job_data` (company, title, tags, etc.) | `import-job` |
| `tag-canonicaliser` | Haiku | `raw_tags` + `tag_canon` | `canonical_tags[]` | `import-job`, `create-resume` |
| `company-research-synth` | Sonnet | `company_name` + `scraped_pages[]` | `company_insights` (product_summary, etc.) | `import-job` (via `/research-company`) |
| `archetype-selector` | Haiku | `job_tags` + `archetypes[]` | `{archetype_id, confidence, reasons}` | `import-job`, `create-resume` |
| `narrative-selector` | Sonnet | `job` + `narratives[]` + `achievements` | `{narrative_id\|draft_new, ats_bank}` | `create-resume` |
| `bullet-variant-picker` | Haiku | `achievement` + `variants[]` + `job_tags` | `{mode: picked\|none_suitable, variant_id}` | `create-resume` |
| `bullet-variant-generator` | Sonnet | `achievement` + `archetype` + `ats_bank` | new `bullet_variant {text, bold_spans, ...}` | `create-resume` (on picker miss) |
| `resume-auditor-v2` | Haiku | `resume.json` + `job_tags` | `{score, warnings[], pass}` | `create-resume` |
| `ats-bolding-check` | Haiku | `text` + `bold_spans[]` | `{coherence_score, passes, suggested_spans}` | `create-resume` audit |
| `outreach-message-gen` | Sonnet | `job` + `narrative` + `contacts` + `portfolio_url` | `{portal_cover_letter, linkedin_messages[], emails[]}` | `create-cover-letter` |

---

## Lifecycle Rule

```
1. Main dispatches with narrow JSON input
2. Subagent runs one turn → returns one JSON output
3. Main validates output against schema; on failure: re-dispatch with diff hint (max 2 retries)
4. Main presents result → Accept / Revise / Reject
5. Revise → re-dispatch same subagent with user's diff instruction
6. Reject or max retries → halt, ask user for direction
7. Subagent is never kept alive across turns — each invocation is cold
```

---

## Dispatch Snippet

```python
# Skills dispatch subagents via the Agent tool in Claude Code:
Agent(
    description="Extract job data from scraped markdown",
    subagent_type=None,  # general-purpose
    model="sonnet",      # or "haiku"
    prompt=f"""You are the job-parse-extract subagent...

Input: {json.dumps(input_data)}

Return ONLY a JSON object matching the output schema. No prose."""
)
```

---

## Model Selection

Use **Sonnet** for synthesis tasks: free-form generation, multi-source reasoning, and drafting (job parsing, narrative selection, bullet generation, outreach). Use **Haiku** for lookup and scoring: tag matching, variant selection, and rule-based checking (tag canonicalisation, archetype selection, audit passes). Escalate to **Opus** only if a Sonnet subagent fails schema validation twice in succession.
