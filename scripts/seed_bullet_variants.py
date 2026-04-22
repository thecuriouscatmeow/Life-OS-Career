#!/usr/bin/env python3
"""Seed bullet variants for all achievements × 3 archetypes.

Two-phase workflow:
  Phase 1: Coverage analysis via Sonnet (single call, cached in data/jobs/variant_plan.json)
  Phase 2: Variant generation via Haiku (per-achievement calls with prompt caching)

Usage:
  python scripts/seed_bullet_variants.py                           # all 3 archetypes
  python scripts/seed_bullet_variants.py --archetype backend-systems
  python scripts/seed_bullet_variants.py --min-variants 3
  python scripts/seed_bullet_variants.py --dry-run
  python scripts/seed_bullet_variants.py --force --skip-analysis
"""

import argparse
import json
import sqlite3
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

import anthropic

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from src.resume_builder import fetch_achievements, get_db_connection
from src.schema_validator import validate
from src.utils import get_project_root

DB_PATH = ROOT / "db" / "career.db"
DATA_DIR = ROOT / "data"
JOBS_DIR = DATA_DIR / "jobs"
ARCHETYPES_DIR = DATA_DIR / "archetypes"
VARIANT_PLAN_PATH = JOBS_DIR / "variant_plan.json"


# --- Phase 1: Coverage Analysis ---


def load_job_data(data_dir: Path, db_path: Path) -> list[dict]:
    """Load jobs from data/jobs/*.json + job_tracking table (deduped)."""
    jobs = {}

    # Load from JSON files
    for json_file in sorted((data_dir / "jobs").glob("*.json")):
        content = json.loads(json_file.read_text())
        # Skip company profiles (no title or is_company_only flag)
        if "is_company_only" in content and content["is_company_only"]:
            continue
        if "title" not in content:
            continue
        job_id = content.get("id", json_file.stem)
        jobs[job_id] = {
            "id": job_id,
            "company": content.get("company", "Unknown"),
            "title": content.get("title", ""),
            "tags": list(set(content.get("tags", []))),  # dedupe
        }

    # Merge/override with DB entries
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    db_jobs = conn.execute(
        "SELECT jt.id, jt.company, jt.title FROM job_tracking jt"
    ).fetchall()

    for job in db_jobs:
        job_id = job["id"]
        if job_id not in jobs:
            # Fetch tags for this job from DB
            tags = conn.execute(
                "SELECT t.name FROM tags t "
                "JOIN job_tags jt ON t.id = jt.tag_id "
                "WHERE jt.job_id = ?",
                [job_id],
            ).fetchall()
            jobs[job_id] = {
                "id": job_id,
                "company": job["company"],
                "title": job["title"],
                "tags": [t["name"] for t in tags],
            }

    conn.close()
    return list(jobs.values())


def load_archetypes() -> list[dict]:
    """Load archetype definitions from data/archetypes/*.json."""
    archetypes = []
    for arch_file in sorted(ARCHETYPES_DIR.glob("*.json")):
        arch = json.loads(arch_file.read_text())
        archetypes.append(arch)
    return archetypes


def run_coverage_analysis(
    jobs: list[dict], archetypes: list[dict], client: anthropic.Anthropic
) -> dict:
    """Single Sonnet 4.6 call to recommend variant counts + ATS keywords per archetype."""
    # Build system prompt with archetype definitions (stable, cacheable)
    archetype_defs = "\n\n".join(
        f"**{arch['name']}** (priority_tags: {', '.join(arch['priority_tags'])})\n"
        f"Description: {arch.get('description', '')}"
        for arch in archetypes
    )

    system_prompt = f"""You are a resume strategy analyst. You will analyze job postings and recommend how many bullet variant phrasings are needed per achievement, tailored to different career archetypes.

## Archetypes

{archetype_defs}

## Task

Given a list of job postings and their tags, analyze tag overlap with each archetype's priority_tags. Recommend:
1. How many variants per achievement for each archetype (2–3 recommended; 2 for niche archetypes, 3 for broad)
2. Top ATS keywords to emphasize per archetype (the most common keywords across relevant jobs)

Return JSON with schema:
{{
  "backend-systems": {{"recommended_min_variants": <int>, "ats_keywords": [<strings>], "rationale": "<string>"}},
  "ai-engineering": {{"recommended_min_variants": <int>, "ats_keywords": [<strings>], "rationale": "<string>"}},
  "ai-pipelines": {{"recommended_min_variants": <int>, "ats_keywords": [<strings>], "rationale": "<string>"}}
}}
"""

    # Build user message (volatile part — no cache marker)
    jobs_text = "\n".join(
        f"- {job['company']}: {job['title']} — tags: {', '.join(job['tags'][:10])}"
        for job in jobs
    )

    user_message = f"""## Job Postings to Analyze

{jobs_text}

Analyze these jobs and recommend variant counts + ATS keywords for each archetype. Return only valid JSON, no markdown wrapper."""

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=2048,
        system=[
            {
                "type": "text",
                "text": system_prompt,
                "cache_control": {"type": "ephemeral"},
            }
        ],
        messages=[{"role": "user", "content": user_message}],
    )

    text = next(b.text for b in response.content if b.type == "text")
    try:
        result = json.loads(text)
    except json.JSONDecodeError:
        print(f"Warning: Could not parse Sonnet response as JSON:\n{text}")
        # Return safe defaults
        result = {
            arch["name"]: {
                "recommended_min_variants": 2,
                "ats_keywords": arch["priority_tags"][:5],
                "rationale": "Default from archetype priority_tags",
            }
            for arch in archetypes
        }

    return result


def load_or_run_analysis(
    skip: bool, client: anthropic.Anthropic | None = None
) -> dict:
    """Load cached variant plan or run analysis."""
    if skip and VARIANT_PLAN_PATH.exists():
        print(f"✓ Loading cached variant plan from {VARIANT_PLAN_PATH}")
        return json.loads(VARIANT_PLAN_PATH.read_text())

    print("Phase 1: Running coverage analysis...")
    jobs = load_job_data(DATA_DIR, DB_PATH)
    archetypes = load_archetypes()

    if client is None:
        client = anthropic.Anthropic()

    plan = run_coverage_analysis(jobs, archetypes, client)

    # Save for future runs
    VARIANT_PLAN_PATH.parent.mkdir(parents=True, exist_ok=True)
    VARIANT_PLAN_PATH.write_text(json.dumps(plan, indent=2))
    print(f"✓ Variant plan saved to {VARIANT_PLAN_PATH}")

    return plan


# --- Phase 2: Variant Generation ---


def load_subagent_instructions() -> str:
    """Load bullet-variant-generator subagent instructions."""
    subagent_path = ROOT / ".claude" / "subagents" / "bullet-variant-generator.md"
    content = subagent_path.read_text()
    # Extract the content after the frontmatter
    parts = content.split("---")
    if len(parts) >= 3:
        return parts[2].strip()
    return content


# Module-level system prompt (cached on first Haiku call)
_GENERATION_SYSTEM_PROMPT = None


def get_generation_system_prompt() -> list[dict]:
    """Get the Haiku system prompt with caching marker (loaded once)."""
    global _GENERATION_SYSTEM_PROMPT
    if _GENERATION_SYSTEM_PROMPT is None:
        subagent_instructions = load_subagent_instructions()
        _GENERATION_SYSTEM_PROMPT = [
            {
                "type": "text",
                "text": subagent_instructions,
                "cache_control": {"type": "ephemeral"},
            }
        ]
    return _GENERATION_SYSTEM_PROMPT


def generate_variant(
    client: anthropic.Anthropic,
    achievement: dict,
    archetype_name: str,
    ats_keywords: list[str],
    tone: str,
) -> dict:
    """Generate a single bullet variant using Haiku 4.5 with prompt caching."""
    user_payload = json.dumps(
        {
            "achievement": achievement,
            "archetype_name": archetype_name,
            "ats_keyword_bank": ats_keywords,
            "tone": tone,
        },
        ensure_ascii=False,
    )

    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=512,
        system=get_generation_system_prompt(),
        messages=[{"role": "user", "content": user_payload}],
    )

    text = next(b.text for b in response.content if b.type == "text")
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        print(f"Warning: Could not parse Haiku response as JSON:\n{text}")
        return {"error": f"JSON parse failed", "text": None, "bold_spans": []}


def insert_variant(
    conn: sqlite3.Connection,
    achievement_id: str,
    archetype_name: str,
    text: str,
    bold_spans: list[str],
    ats_keywords: list[str],
    tone: str,
) -> str:
    """Insert a validated variant into the DB. Returns variant ID."""
    variant_id = str(uuid.uuid4())
    row = {
        "id": variant_id,
        "achievement_id": achievement_id,
        "text": text,
        "bold_spans": bold_spans,
        "archetype_tags": [archetype_name],
        "ats_keywords": ats_keywords,
        "tone": tone,
        "token_length": len(text.split()) if text else 0,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    # Validate before insert
    errors = validate(row, "bullet_variant")
    if errors:
        raise ValueError(f"Validation failed:\n" + "\n".join(f"  - {e}" for e in errors))

    conn.execute(
        """
        INSERT INTO bullet_variants
        (id, achievement_id, text, bold_spans, archetype_tags, ats_keywords, tone, token_length, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """,
        [
            row["id"],
            row["achievement_id"],
            row["text"],
            json.dumps(row["bold_spans"]),
            json.dumps(row["archetype_tags"]),
            json.dumps(row["ats_keywords"]),
            row["tone"],
            row["token_length"],
            row["created_at"],
        ],
    )
    conn.commit()
    return variant_id


def seed_for_archetype(
    conn: sqlite3.Connection,
    client: anthropic.Anthropic,
    archetype: dict,
    plan_entry: dict,
    min_variants: int | None,
    dry_run: bool,
    force: bool,
) -> int:
    """Seed variants for one archetype. Returns count of variants generated."""
    archetype_name = archetype["name"]
    recommended_min = min_variants or plan_entry.get("recommended_min_variants", 2)
    ats_keywords = plan_entry.get("ats_keywords", archetype["priority_tags"][:5])

    print(f"\n  Archetype: {archetype_name}")
    print(f"    Recommended variants per achievement: {recommended_min}")
    print(f"    ATS keywords: {', '.join(ats_keywords[:5])}")

    # Fetch top 15 achievements for this archetype
    achievements = fetch_achievements(
        conn,
        tags_filter=archetype.get("priority_tags", []),
        archetype=archetype,
        min_impact=5,
        limit=15,
    )

    total_generated = 0
    for ach in achievements:
        # Count existing variants for this achievement + archetype
        existing = conn.execute(
            "SELECT COUNT(*) FROM bullet_variants "
            "WHERE achievement_id = ? AND archetype_tags LIKE ?",
            [ach["id"], f"%{archetype_name}%"],
        ).fetchone()[0]

        if not force and existing >= recommended_min:
            continue

        variants_needed = recommended_min - existing
        tone_cycle = ["technical", "impact", "narrative"]

        for i in range(variants_needed):
            tone = tone_cycle[i % 3]

            if dry_run:
                print(
                    f"    DRY-RUN: {ach['title'][:50]:50s} | {tone:10s} | "
                    f"generated 1 variant"
                )
                total_generated += 1
                continue

            # Generate variant
            variant = generate_variant(
                client, ach, archetype_name, ats_keywords, tone
            )

            if variant.get("error") or variant.get("text") is None:
                print(
                    f"    ERROR: {ach['title'][:50]:50s} | {tone:10s} | "
                    f"{variant.get('error', 'unknown error')}"
                )
                continue

            # Insert variant
            try:
                insert_variant(
                    conn,
                    ach["id"],
                    archetype_name,
                    variant["text"],
                    variant.get("bold_spans", []),
                    variant.get("ats_keywords", []),
                    tone,
                )
                print(
                    f"    ✓ {ach['title'][:50]:50s} | {tone:10s} | "
                    f"{len(variant['text'].split())} words"
                )
                total_generated += 1
            except Exception as e:
                print(
                    f"    ERROR: {ach['title'][:50]:50s} | {tone:10s} | "
                    f"{str(e)[:60]}"
                )

    return total_generated


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Seed bullet variants for all achievements × archetypes"
    )
    parser.add_argument(
        "--archetype",
        choices=["backend-systems", "ai-engineering", "ai-pipelines"],
        help="Seed only one archetype (default: all)",
    )
    parser.add_argument(
        "--min-variants",
        type=int,
        default=None,
        help="Override recommended minimum variants per achievement (default: from analysis)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be generated without API calls or DB writes",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Regenerate even if count >= min_variants",
    )
    parser.add_argument(
        "--skip-analysis",
        action="store_true",
        help="Use cached variant_plan.json if it exists",
    )

    args = parser.parse_args()

    # Phase 1: Load or run coverage analysis
    client = anthropic.Anthropic() if not args.dry_run else None

    if args.dry_run:
        # For dry-run, always use cached plan or generate defaults
        if VARIANT_PLAN_PATH.exists():
            plan = json.loads(VARIANT_PLAN_PATH.read_text())
            print(f"✓ Using cached variant plan from {VARIANT_PLAN_PATH}")
        else:
            # Generate safe defaults without API call
            archetypes = load_archetypes()
            plan = {
                arch["name"]: {
                    "recommended_min_variants": 2,
                    "ats_keywords": arch["priority_tags"][:5],
                    "rationale": "Dry-run default",
                }
                for arch in archetypes
            }
            print("Using dry-run defaults (no cached plan found)")
    else:
        plan = load_or_run_analysis(args.skip_analysis, client)

    # Phase 2: Generate variants
    print("\nPhase 2: Generating bullet variants...")

    conn = get_db_connection()

    # Determine which archetypes to seed
    archetypes = load_archetypes()
    if args.archetype:
        archetypes = [a for a in archetypes if a["name"] == args.archetype]

    total_all = 0
    for archetype in archetypes:
        arch_name = archetype["name"]
        if arch_name not in plan:
            print(f"Warning: {arch_name} not in variant plan, skipping")
            continue

        generated = seed_for_archetype(
            conn,
            client,
            archetype,
            plan[arch_name],
            args.min_variants,
            args.dry_run,
            args.force,
        )
        total_all += generated

    conn.close()

    # Print summary
    print(f"\n{'=' * 60}")
    print(f"Summary: {total_all} variants generated")
    if args.dry_run:
        print("(Dry-run: no API calls or DB writes)")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()
