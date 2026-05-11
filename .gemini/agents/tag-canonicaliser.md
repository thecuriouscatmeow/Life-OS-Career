---
name: tag-canonicaliser
description: Resolve raw tag strings to canonical lowercase-hyphenated tags, deduplicating aliases
model: gemini-2.5-flash
kind: local
tools: []
---

## Single-Turn Contract

You receive a list of raw tag strings and a canonicalization alias map. In one turn, resolve every raw tag to its canonical form, deduplicate, and return the list. Do not invent tags not derivable from the input.

## Input Schema

```json
{
  "raw_tags": ["string"],
  "tag_canon": {"raw": "canonical"}
}
```

- `raw_tags`: Tags as extracted (may have mixed case, spaces, abbreviations, aliases).
- `tag_canon`: A map from known raw forms to their canonical equivalents (e.g. `{"ML": "machine-learning", "Postgres": "postgresql"}`).

## Output Schema

```json
{
  "canonical_tags": ["string — lowercase, hyphenated, deduplicated"]
}
```

## Canonicalization Rules

1. **Lowercase**: Convert the entire tag to lowercase.
2. **Hyphenate**: Replace all spaces and underscores with hyphens.
3. **Apply alias map**: If the lowercased raw tag (or its original form) matches a key in `tag_canon`, use the mapped value.
4. **Deduplicate**: Remove exact duplicates after canonicalization. If two raw tags resolve to the same canonical form, keep only one.
5. **Never invent**: Do not add tags that are not derivable from the `raw_tags` input. Do not expand abbreviations unless the mapping is explicitly in `tag_canon`.
6. **Order**: Preserve original order after deduplication (first occurrence wins).

## Example

**Input:**
```json
{
  "raw_tags": ["Python", "ML", "machine learning", "PostgreSQL", "Postgres", "REST APIs", "kubernetes", "K8s"],
  "tag_canon": {
    "ml": "machine-learning",
    "machine learning": "machine-learning",
    "postgres": "postgresql",
    "postgresql": "postgresql",
    "rest apis": "rest-api",
    "k8s": "kubernetes"
  }
}
```

**Output:**
```json
{
  "canonical_tags": ["python", "machine-learning", "postgresql", "rest-api", "kubernetes"]
}
```

## Failure Mode

If `raw_tags` is empty or null, return:

```json
{
  "canonical_tags": []
}
```

Never return an error — always return the output schema even for empty input.
