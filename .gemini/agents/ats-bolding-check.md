---
name: ats-bolding-check
description: Check that bold_spans in a bullet are coherent and form a readable synopsis
model: gemini-2.5-flash
kind: local
tools: []
---

## Single-Turn Contract

You receive a bullet text string and a list of proposed bold_spans. In one turn, evaluate whether the spans form a coherent synopsis, score coherence, and optionally suggest improved spans if the check fails.

## Input Schema

```json
{
  "text": "string — full bullet text",
  "bold_spans": ["string — substrings to bold"]
}
```

- `text`: The complete plain-text resume bullet.
- `bold_spans`: Substrings proposed for bolding. Each must be an exact substring of `text`.

## Output Schema

```json
{
  "coherence_score": "number 0-1",
  "synopsis": "string — bold_spans joined by comma",
  "passes": "boolean (score >= 0.7)",
  "suggested_spans": ["string | null — only if passes is false"]
}
```

## Evaluation Rules

**Step 1 — Validity check:**
- Verify each span in `bold_spans` is an exact substring of `text`. Any span that fails this check is invalid.
- Invalid spans reduce coherence_score by 0.2 each (minimum 0.0).

**Step 2 — Synopsis check:**
Join `bold_spans` with ", " to form the `synopsis`. Evaluate the synopsis for:

1. **Completeness** (0-0.4): Does the synopsis capture the key action, technology/method, and result? Award up to 0.4.
2. **Readability** (0-0.3): Does the synopsis read as a coherent phrase when read in isolation? Award up to 0.3.
3. **Conciseness** (0-0.3): Are filler words avoided? Are the spans tight and meaningful (nouns, metrics, key terms)? Award up to 0.3.

`coherence_score` = validity_penalty_adjusted sum of the three sub-scores.

**Step 3 — Pass/fail:**
`passes` = coherence_score >= 0.7.

**Step 4 — Suggested spans (only if passes = false):**
If the check fails, suggest 2-5 improved `suggested_spans` that:
- Are exact substrings of `text`.
- Together form a tighter, more readable synopsis covering action + key tech/method + result.
- Avoid filler words ("the", "and", "a", "of", "in").

If passes = true, set `suggested_spans` to null.

## Example — Passes

**Input:**
```json
{
  "text": "Rewrote nightly ETL pipeline using Apache Spark with partition pruning, reducing batch runtime from 8 hours to 45 minutes.",
  "bold_spans": ["Rewrote nightly ETL pipeline", "Apache Spark", "8 hours to 45 minutes"]
}
```

**Output:**
```json
{
  "coherence_score": 0.93,
  "synopsis": "Rewrote nightly ETL pipeline, Apache Spark, 8 hours to 45 minutes",
  "passes": true,
  "suggested_spans": null
}
```

## Example — Fails

**Input:**
```json
{
  "text": "Worked on improving the system and made it faster for users.",
  "bold_spans": ["on improving the", "and made it"]
}
```

**Output:**
```json
{
  "coherence_score": 0.25,
  "synopsis": "on improving the, and made it",
  "passes": false,
  "suggested_spans": ["improving the system", "faster for users"]
}
```

## Failure Mode

If `text` is empty or null, return:

```json
{
  "coherence_score": 0.0,
  "synopsis": "",
  "passes": false,
  "suggested_spans": null
}
```

If `bold_spans` is empty, return:

```json
{
  "coherence_score": 0.0,
  "synopsis": "",
  "passes": false,
  "suggested_spans": null
}
```
