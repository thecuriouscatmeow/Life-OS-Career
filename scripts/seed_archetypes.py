"""Seed archetypes and narratives from JSON data files into SQLite.

Reads all data/archetypes/*.json and data/narratives/*.json and upserts
them into the archetypes and narratives tables. Safe to re-run (idempotent).

Usage:
    python scripts/seed_archetypes.py              # seed both
    python scripts/seed_archetypes.py --archetypes # archetypes only
    python scripts/seed_archetypes.py --narratives  # narratives only
    python scripts/seed_archetypes.py --dry-run     # preview without writing
"""

from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent


def get_conn() -> sqlite3.Connection:
    db_path = ROOT / "db" / "career.db"
    if not db_path.exists():
        sys.exit(f"ERROR: career.db not found at {db_path}. Run scripts/init_sqlite.py first.")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def seed_archetypes(conn: sqlite3.Connection, dry_run: bool) -> int:
    archetype_dir = ROOT / "data" / "archetypes"
    files = sorted(archetype_dir.glob("*.json"))
    if not files:
        print("WARN: no archetype JSON files found in data/archetypes/")
        return 0

    count = 0
    for path in files:
        a = json.loads(path.read_text())
        required = {"id", "name"}
        missing = required - a.keys()
        if missing:
            print(f"SKIP {path.name}: missing fields {missing}")
            continue

        row = (
            a["id"],
            a["name"],
            a.get("description"),
            json.dumps(a.get("priority_tags", [])),
            json.dumps(a.get("tag_weights", {})),
            json.dumps(a.get("skill_categories", [])),
            a.get("seed_variant_path"),
        )
        if dry_run:
            print(f"  [DRY-RUN] archetype: {a['name']} ({a['id'][:8]}...)")
        else:
            conn.execute(
                """INSERT INTO archetypes (id, name, description, priority_tags, tag_weights, skill_categories, seed_variant_path)
                   VALUES (?, ?, ?, ?, ?, ?, ?)
                   ON CONFLICT(id) DO UPDATE SET
                     name=excluded.name, description=excluded.description,
                     priority_tags=excluded.priority_tags, tag_weights=excluded.tag_weights,
                     skill_categories=excluded.skill_categories, seed_variant_path=excluded.seed_variant_path""",
                row,
            )
            print(f"  ✓ archetype: {a['name']}")
        count += 1

    if not dry_run:
        conn.commit()
    return count


def seed_narratives(conn: sqlite3.Connection, dry_run: bool) -> int:
    narrative_dir = ROOT / "data" / "narratives"
    files = sorted(narrative_dir.glob("*.json"))
    if not files:
        print("WARN: no narrative JSON files found in data/narratives/")
        return 0

    count = 0
    for path in files:
        n = json.loads(path.read_text())
        required = {"id", "name", "narrative_text"}
        missing = required - n.keys()
        if missing:
            print(f"SKIP {path.name}: missing fields {missing}")
            continue

        row = (
            n["id"],
            n["name"],
            json.dumps(n.get("trigger_conditions", {})),
            n["narrative_text"],
            json.dumps(n.get("ats_keyword_bank", [])),
            json.dumps(n.get("proof_point_ids", [])),
        )
        if dry_run:
            print(f"  [DRY-RUN] narrative: {n['name']} ({n['id'][:8]}...)")
        else:
            conn.execute(
                """INSERT INTO narratives (id, name, trigger_conditions, narrative_text, ats_keyword_bank, proof_point_ids)
                   VALUES (?, ?, ?, ?, ?, ?)
                   ON CONFLICT(id) DO UPDATE SET
                     name=excluded.name, trigger_conditions=excluded.trigger_conditions,
                     narrative_text=excluded.narrative_text, ats_keyword_bank=excluded.ats_keyword_bank,
                     proof_point_ids=excluded.proof_point_ids""",
                row,
            )
            print(f"  ✓ narrative: {n['name']}")
        count += 1

    if not dry_run:
        conn.commit()
    return count


def main() -> int:
    parser = argparse.ArgumentParser(description="Seed archetypes and narratives into SQLite")
    parser.add_argument("--archetypes", action="store_true", help="Seed archetypes only")
    parser.add_argument("--narratives", action="store_true", help="Seed narratives only")
    parser.add_argument("--dry-run", action="store_true", help="Preview without writing")
    args = parser.parse_args()

    do_archetypes = args.archetypes or (not args.archetypes and not args.narratives)
    do_narratives = args.narratives or (not args.archetypes and not args.narratives)

    conn = get_conn()
    total = 0

    if do_archetypes:
        print("Seeding archetypes...")
        total += seed_archetypes(conn, args.dry_run)

    if do_narratives:
        print("Seeding narratives...")
        total += seed_narratives(conn, args.dry_run)

    suffix = " (dry-run)" if args.dry_run else ""
    print(f"\nDone: {total} record(s) upserted{suffix}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
