"""
DB helpers for the seed-bullet-variants skill. No LLM calls here.
All AI generation routes through the skill's subagent dispatches.

Commands:
  state [--archetype NAME] [--min-variants N]
    → JSON: achievements needing variants per archetype

  insert JSON_FILE [--tone TEXT] [--generated-by MODEL] [--prompt-version VER]
    → Validates, deduplicates, inserts; exits 0=ok, 1=invalid, 2=duplicate

  migrate
    → Add generated_by_model, prompt_version columns if missing (idempotent)

  jobs
    → JSON: all jobs from data/jobs/*.json + job_tracking table (for coverage analysis)
"""

import argparse
import json
import sqlite3
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

DB_PATH = ROOT / "db" / "career.db"
ARCHETYPES_DIR = ROOT / "data" / "archetypes"
JOBS_DIR = ROOT / "data" / "jobs"

from src.resume_builder import fetch_achievements, get_db_connection
from src.schema_validator import validate


def migrate(conn: sqlite3.Connection) -> None:
    cols = {row[1] for row in conn.execute("PRAGMA table_info(bullet_variants)")}
    if "generated_by_model" not in cols:
        conn.execute("ALTER TABLE bullet_variants ADD COLUMN generated_by_model TEXT")
    if "prompt_version" not in cols:
        conn.execute("ALTER TABLE bullet_variants ADD COLUMN prompt_version TEXT")
    conn.commit()


def count_variants(conn: sqlite3.Connection, achievement_id: str, archetype_name: str) -> int:
    return conn.execute(
        """
        SELECT COUNT(*) FROM bullet_variants
        WHERE achievement_id = ?
          AND EXISTS (
              SELECT 1 FROM json_each(archetype_tags) WHERE value = ?
          )
        """,
        [achievement_id, archetype_name],
    ).fetchone()[0]


def get_existing_texts(conn: sqlite3.Connection, achievement_id: str, archetype_name: str) -> list[str]:
    rows = conn.execute(
        """
        SELECT text FROM bullet_variants
        WHERE achievement_id = ?
          AND EXISTS (
              SELECT 1 FROM json_each(archetype_tags) WHERE value = ?
          )
        """,
        [achievement_id, archetype_name],
    ).fetchall()
    return [r[0] for r in rows]


def hybrid_fetch(conn: sqlite3.Connection, archetype: dict, min_impact: int = 5) -> list[dict]:
    """Top 15 by archetype score + any with tag overlap > 0, deduped, max 20."""
    top15 = fetch_achievements(
        conn,
        tags_filter=archetype.get("priority_tags", []),
        archetype=archetype,
        min_impact=min_impact,
        limit=15,
    )
    top15_ids = {a["id"] for a in top15}

    priority_set = set(archetype.get("priority_tags", []))
    all_achievements = fetch_achievements(conn, min_impact=min_impact, limit=100)
    extras = [
        a for a in all_achievements
        if a["id"] not in top15_ids and len(set(a.get("tags", [])) & priority_set) > 0
    ]
    return top15 + extras[:5]


def is_duplicate(new_text: str, existing_texts: list[str], threshold: float = 0.75) -> bool:
    """Word overlap duplicate check. True if ≥ threshold overlap with any existing variant."""
    new_words = set(new_text.lower().split())
    if not new_words:
        return False
    for existing in existing_texts:
        existing_words = set(existing.lower().split())
        if not existing_words:
            continue
        overlap = len(new_words & existing_words) / len(new_words)
        if overlap >= threshold:
            return True
    return False


def cmd_state(args: argparse.Namespace) -> None:
    conn = get_db_connection()
    migrate(conn)

    archetypes: list[dict] = []
    if args.archetype:
        arch_file = ARCHETYPES_DIR / f"{args.archetype}.json"
        if not arch_file.exists():
            print(f"Archetype not found: {args.archetype}", file=sys.stderr)
            sys.exit(1)
        archetypes.append(json.loads(arch_file.read_text()))
    else:
        for f in sorted(ARCHETYPES_DIR.glob("*.json")):
            archetypes.append(json.loads(f.read_text()))

    min_variants: int = args.min_variants or 2
    result: dict = {}

    for arch in archetypes:
        arch_name = arch["name"]
        achievements = hybrid_fetch(conn, arch, min_impact=5)
        needs_seeding = []
        for ach in achievements:
            existing_count = count_variants(conn, ach["id"], arch_name)
            if existing_count < min_variants:
                needs_seeding.append({
                    "id": ach["id"],
                    "title": ach.get("title", ""),
                    "situation": ach.get("situation"),
                    "task": ach.get("task"),
                    "action": ach.get("action", ""),
                    "result": ach.get("result", ""),
                    "impact_score": ach.get("impact_score", 0),
                    "tags": ach.get("tags", []),
                    "existing_variant_count": existing_count,
                    "variants_needed": min_variants - existing_count,
                })
        result[arch_name] = {
            "total_achievements": len(achievements),
            "needs_seeding": needs_seeding,
        }

    conn.close()
    print(json.dumps(result, indent=2))


def cmd_insert(args: argparse.Namespace) -> None:
    variant_data = json.loads(Path(args.json_file).read_text())

    achievement_id: str = variant_data["achievement_id"]
    archetype_name: str = variant_data["archetype_name"]
    text: str = variant_data["text"]
    bold_spans: list = variant_data.get("bold_spans", [])
    ats_keywords: list = variant_data.get("ats_keywords", [])
    tone: str = variant_data.get("tone", args.tone)
    generated_by: str = variant_data.get("generated_by_model", args.generated_by)
    prompt_version: str = variant_data.get("prompt_version", args.prompt_version)

    conn = get_db_connection()
    migrate(conn)

    existing_texts = get_existing_texts(conn, achievement_id, archetype_name)
    if is_duplicate(text, existing_texts):
        print(json.dumps({"status": "duplicate", "message": "Too similar to existing variant"}))
        conn.close()
        sys.exit(2)

    row = {
        "id": str(uuid.uuid4()),
        "achievement_id": achievement_id,
        "text": text,
        "bold_spans": bold_spans,
        "archetype_tags": [archetype_name],
        "ats_keywords": ats_keywords,
        "tone": tone,
        "token_length": len(text.split()),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    errors = validate(row, "bullet_variant")
    if errors:
        print(json.dumps({"status": "invalid", "errors": errors}))
        conn.close()
        sys.exit(1)

    conn.execute(
        """
        INSERT INTO bullet_variants
            (id, achievement_id, text, bold_spans, archetype_tags, ats_keywords,
             tone, token_length, created_at, generated_by_model, prompt_version)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        [
            row["id"], row["achievement_id"], row["text"],
            json.dumps(row["bold_spans"]), json.dumps(row["archetype_tags"]),
            json.dumps(row["ats_keywords"]), row["tone"], row["token_length"],
            row["created_at"], generated_by, prompt_version,
        ],
    )
    conn.commit()
    conn.close()
    print(json.dumps({"status": "ok", "id": row["id"]}))


def cmd_migrate(args: argparse.Namespace) -> None:
    conn = get_db_connection()
    migrate(conn)
    conn.close()
    print("Migration complete")


def cmd_jobs(args: argparse.Namespace) -> None:
    """Emit all jobs as JSON for the coverage-analyzer subagent."""
    jobs: dict = {}

    for json_file in sorted(JOBS_DIR.glob("*.json")):
        content = json.loads(json_file.read_text())
        if "title" not in content:
            continue
        job_id = content.get("id", json_file.stem)
        jobs[job_id] = {
            "id": job_id,
            "company": content.get("company", ""),
            "title": content.get("title", ""),
            "tags": content.get("tags", []),
        }

    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    for job in conn.execute("SELECT id, company, title FROM job_tracking").fetchall():
        job_id = job["id"]
        if job_id not in jobs:
            tags = [r[0] for r in conn.execute(
                "SELECT t.name FROM tags t JOIN job_tags jt ON t.id=jt.tag_id WHERE jt.job_id=?",
                [job_id],
            )]
            jobs[job_id] = {"id": job_id, "company": job["company"], "title": job["title"], "tags": tags}
    conn.close()

    print(json.dumps(list(jobs.values()), indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description="Bullet variant seeding DB helpers")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("state", help="Show seed state — achievements needing variants per archetype")
    p.add_argument("--archetype", help="Limit to one archetype")
    p.add_argument("--min-variants", type=int, default=2)
    p.set_defaults(func=cmd_state)

    p = sub.add_parser("insert", help="Insert a validated variant from a JSON file")
    p.add_argument("json_file", help="Path to JSON file with variant + metadata")
    p.add_argument("--tone", default="technical")
    p.add_argument("--generated-by", default="claude-haiku-4-5-20251001")
    p.add_argument("--prompt-version", default="v1")
    p.set_defaults(func=cmd_insert)

    p = sub.add_parser("migrate", help="Add provenance columns if missing (idempotent)")
    p.set_defaults(func=cmd_migrate)

    p = sub.add_parser("jobs", help="Output all jobs as JSON for coverage analysis")
    p.set_defaults(func=cmd_jobs)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
