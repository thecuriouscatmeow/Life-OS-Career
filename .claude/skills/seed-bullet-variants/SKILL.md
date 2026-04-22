---
name: seed-bullet-variants
description: Pre-seed bullet variants for all achievements × 3 archetypes. Phase 1 = coverage analysis via Sonnet subagent. Phase 2 = Haiku variant generation per achievement gap.
arguments:
  - name: archetype
    description: "Limit to one archetype: backend-systems | ai-engineering | ai-pipelines"
    required: false
  - name: min_variants
    description: "Override recommended minimum variants per achievement (default: from coverage analysis)"
    required: false
  - name: force
    description: "Regenerate even if count >= min"
    required: false
---

# Seed Bullet Variants

Pre-seed `bullet_variants` table so `/create-resume` can pick archetype-tuned bullets without live generation.

**No inline LLM synthesis in main context.** Coverage analysis routes through `coverage-analyzer` subagent. Bullet generation routes through `bullet-variant-generator` subagent. Main context = orchestration only.

## Step 1 — Migrate DB and run state check

```bash
source .venv/bin/activate
PYTHONPATH=. python scripts/seed_bullet_variants.py migrate
```

Then check current seed state:

```bash
PYTHONPATH=. python scripts/seed_bullet_variants.py state \
  {{#if archetype}}--archetype {{archetype}}{{/if}} \
  {{#if min_variants}}--min-variants {{min_variants}}{{/if}}
```

If `needs_seeding` is empty for all archetypes: report "Already seeded — nothing to do" and halt.

## Step 2 — Load coverage analysis input

Load jobs:
```bash
PYTHONPATH=. python scripts/seed_bullet_variants.py jobs
```

Load archetypes by reading all `data/archetypes/*.json` files.

Check if `data/jobs/variant_plan.json` already exists. If yes: use it directly (skip Step 3) and report "Using cached coverage analysis."

## Step 3 — Dispatch `coverage-analyzer` subagent (Sonnet)

Dispatch the `coverage-analyzer` subagent with:
- `jobs`: the jobs JSON from Step 2
- `archetypes`: array of `{name, priority_tags, tag_weights, description}` from `data/archetypes/*.json`

Expected output schema:
```json
{
  "archetype-name": {
    "recommended_min_variants": 2,
    "ats_keywords": ["string"],
    "market_pressure": "HIGH | MEDIUM | LOW",
    "rationale": "string"
  }
}
```

Save the result to `data/jobs/variant_plan.json`.

Report the market pressure summary:
```
Coverage analysis complete:
  backend-systems:  {market_pressure} — {recommended_min_variants} variants/achievement
  ai-engineering:   {market_pressure} — {recommended_min_variants} variants/achievement
  ai-pipelines:     {market_pressure} — {recommended_min_variants} variants/achievement
```

## Step 4 — Generate variants per archetype

For each archetype in the variant plan (filter by `--archetype` arg if provided):

Get the `needs_seeding` list from Step 1 seed state (or re-run state command with the recommended_min_variants from the plan if it differs from default).

For each achievement in `needs_seeding`:
- `variants_needed` = entry.variants_needed (or `recommended_min_variants - existing_variant_count` if force)
- Tone cycle: `["technical", "impact", "narrative"]` — pick `tone_cycle[i % 3]` for variant i

For each variant slot (i in range(variants_needed)):

**4a. Dispatch `bullet-variant-generator` subagent (Haiku)**

Dispatch with:
```json
{
  "achievement": {
    "id": "{achievement.id}",
    "title": "{achievement.title}",
    "situation": "{achievement.situation}",
    "task": "{achievement.task}",
    "action": "{achievement.action}",
    "result": "{achievement.result}",
    "impact_score": {achievement.impact_score}
  },
  "archetype_name": "{archetype_name}",
  "ats_keyword_bank": [{plan.ats_keywords}],
  "tone": "{tone}"
}
```

If the subagent returns `{"error": ..., "text": null}`: skip this slot, log as `SKIP — missing action field`.

**4b. Validate and insert via Python**

Write the subagent output + metadata to a temp file `/tmp/variant_insert.json`:
```json
{
  "achievement_id": "{achievement.id}",
  "archetype_name": "{archetype_name}",
  "text": "{variant.text}",
  "bold_spans": [{variant.bold_spans}],
  "ats_keywords": [{variant.ats_keywords}],
  "tone": "{tone}",
  "generated_by_model": "claude-haiku-4-5-20251001",
  "prompt_version": "v1"
}
```

Then run:
```bash
PYTHONPATH=. python scripts/seed_bullet_variants.py insert /tmp/variant_insert.json
```

Exit codes:
- `0` (ok): log `✓ {achievement.title[:50]} | {archetype_name} | {tone}`
- `1` (invalid schema): log `✗ INVALID — {errors}`, skip
- `2` (duplicate): log `≈ DUPLICATE — retrying with next tone`; try the next tone in cycle once. If still duplicate, skip with log.

**4c. Force mode:** If `--force` was passed, skip the duplicate check exit (exit 2) — insert anyway. Pass `--generated-by` flag with current model to the insert command.

## Step 5 — Summary

After all archetypes:

```
Seeding complete:
  {total_inserted} variants inserted
  {total_skipped_invalid} skipped (invalid)
  {total_skipped_duplicate} skipped (duplicate)

Verify with:
  sqlite3 db/career.db "SELECT archetype_tags, COUNT(*) FROM bullet_variants GROUP BY archetype_tags"
```

If any archetype still has `needs_seeding` entries: warn "⚠ Not fully seeded — re-run /seed-bullet-variants to fill gaps."

## Error Handling

| Error | Action |
|---|---|
| DB migration fails | Show error, halt |
| No archetypes found in `data/archetypes/` | Halt — run `/seed-archetypes` first |
| coverage-analyzer subagent returns invalid JSON | Use archetype priority_tags as ATS keyword fallback (min=2), log warning |
| bullet-variant-generator subagent fails twice | Skip achievement for this archetype, log |
| Python insert returns exit 1 (schema invalid) | Log full error, skip slot |
