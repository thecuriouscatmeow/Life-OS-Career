#!/usr/bin/env python3
"""Idempotent v2 migration for Career OS SQLite database.

Steps:
  1. Create new tables (roles, bullet_variants, archetypes, narratives, benchmarks)
  2. Add new columns to achievements and job_tracking
  3. Backfill roles from achievements (company, role) tuples
  4. Backfill bullet_variants table from achievements.bullet_variants JSON blob
  5. Run parity check before any DROP COLUMN (drops are commented out)
"""

import json
import re
import sqlite3
import sys
import uuid
from pathlib import Path

# Ensure project root is on sys.path so `src` is importable
_SCRIPTS_DIR = Path(__file__).resolve().parent
_PROJECT_ROOT_BOOTSTRAP = _SCRIPTS_DIR.parent
if str(_PROJECT_ROOT_BOOTSTRAP) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT_BOOTSTRAP))

from dotenv import load_dotenv

from src.utils import get_project_root

PROJECT_ROOT = get_project_root()
load_dotenv(PROJECT_ROOT / ".env")

DB_PATH = PROJECT_ROOT / "db" / "career.db"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def new_id() -> str:
    return str(uuid.uuid4())


def _column_exists(conn: sqlite3.Connection, table: str, column: str) -> bool:
    """Return True if column already exists in table."""
    cols = conn.execute(f"PRAGMA table_info({table})").fetchall()
    return any(c[1] == column for c in cols)


def _add_column_if_missing(
    conn: sqlite3.Connection, table: str, column: str, definition: str
) -> None:
    """Add column to table only if it doesn't already exist."""
    if not _column_exists(conn, table, column):
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")
        print(f"  + Added column {table}.{column}")
    else:
        print(f"  . Column {table}.{column} already exists — skipped")


# ---------------------------------------------------------------------------
# Step 1: Create new tables
# ---------------------------------------------------------------------------

CREATE_ROLES = """
CREATE TABLE IF NOT EXISTS roles (
    id TEXT PRIMARY KEY,
    company_id TEXT REFERENCES companies(id),
    title TEXT NOT NULL,
    seniority TEXT,
    start_date TEXT,
    end_date TEXT,
    location TEXT,
    employment_type TEXT,
    narrative_context TEXT,
    notion_page_id TEXT,
    created_at TEXT DEFAULT (datetime('now')),
    updated_at TEXT DEFAULT (datetime('now'))
);
"""

CREATE_BULLET_VARIANTS = """
CREATE TABLE IF NOT EXISTS bullet_variants (
    id TEXT PRIMARY KEY,
    achievement_id TEXT NOT NULL REFERENCES achievements(id) ON DELETE CASCADE,
    text TEXT NOT NULL,
    bold_spans TEXT,
    archetype_tags TEXT,
    ats_keywords TEXT,
    tone TEXT CHECK (tone IN ('technical', 'narrative', 'impact')),
    token_length INTEGER,
    notion_page_id TEXT,
    last_used_at TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);
"""

CREATE_ARCHETYPES = """
CREATE TABLE IF NOT EXISTS archetypes (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    description TEXT,
    priority_tags TEXT,
    tag_weights TEXT,
    skill_categories TEXT,
    seed_variant_path TEXT,
    notion_page_id TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);
"""

CREATE_NARRATIVES = """
CREATE TABLE IF NOT EXISTS narratives (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    trigger_conditions TEXT,
    narrative_text TEXT,
    ats_keyword_bank TEXT,
    proof_point_ids TEXT,
    usage_count INTEGER DEFAULT 0,
    last_used TEXT,
    notion_page_id TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);
"""

CREATE_BENCHMARKS = """
CREATE TABLE IF NOT EXISTS benchmarks (
    id TEXT PRIMARY KEY,
    skill_name TEXT NOT NULL,
    run_id TEXT NOT NULL,
    golden_job_id TEXT,
    inputs_hash TEXT,
    outputs_hash TEXT,
    audit_score REAL,
    model_used TEXT,
    token_cost INTEGER,
    passed INTEGER,
    timestamp TEXT DEFAULT (datetime('now'))
);
"""


def create_tables(conn: sqlite3.Connection) -> None:
    print("\n[1] Creating new tables (IF NOT EXISTS)...")
    for name, ddl in [
        ("roles", CREATE_ROLES),
        ("bullet_variants", CREATE_BULLET_VARIANTS),
        ("archetypes", CREATE_ARCHETYPES),
        ("narratives", CREATE_NARRATIVES),
        ("benchmarks", CREATE_BENCHMARKS),
    ]:
        conn.execute(ddl)
        print(f"  . {name} — OK")
    conn.commit()


# ---------------------------------------------------------------------------
# Step 2: Add new columns to existing tables
# ---------------------------------------------------------------------------

def alter_existing_tables(conn: sqlite3.Connection) -> None:
    print("\n[2] Adding new columns to existing tables...")
    _add_column_if_missing(conn, "achievements", "role_id", "TEXT REFERENCES roles(id)")
    _add_column_if_missing(conn, "job_tracking", "archetype_id", "TEXT REFERENCES archetypes(id)")
    _add_column_if_missing(conn, "job_tracking", "narrative_id", "TEXT REFERENCES narratives(id)")
    conn.commit()


# ---------------------------------------------------------------------------
# Step 3: Backfill roles
# ---------------------------------------------------------------------------

def backfill_roles(conn: sqlite3.Connection) -> None:
    """For each distinct (company, role) tuple in achievements where role_id IS NULL,
    create a companies row (if missing), create a roles row, and update achievements."""
    print("\n[3] Backfilling roles table...")

    tuples = conn.execute("""
        SELECT company, role, MIN(date_start), MAX(date_end)
        FROM achievements
        WHERE role_id IS NULL
          AND company IS NOT NULL
          AND role IS NOT NULL
        GROUP BY company, role
    """).fetchall()

    if not tuples:
        print("  . Nothing to backfill — all achievements already have role_id")
        return

    for company_name, role_title, start_date, end_date in tuples:
        # 1. Look up or create company
        row = conn.execute(
            "SELECT id FROM companies WHERE name = ?", (company_name,)
        ).fetchone()

        if row:
            company_id = row[0]
            print(f"  . Company exists: {company_name!r} → {company_id[:8]}")
        else:
            company_id = new_id()
            conn.execute(
                """INSERT INTO companies (id, name, created_at, updated_at)
                   VALUES (?, ?, datetime('now'), datetime('now'))""",
                (company_id, company_name),
            )
            print(f"  + Created company: {company_name!r} → {company_id[:8]}")

        # 2. Create role row (idempotent: skip if already exists for same company+title)
        existing_role = conn.execute(
            "SELECT id FROM roles WHERE company_id = ? AND title = ?",
            (company_id, role_title),
        ).fetchone()

        if existing_role:
            role_id = existing_role[0]
            print(f"    . Role exists: {role_title!r} → {role_id[:8]}")
        else:
            role_id = new_id()
            conn.execute(
                """INSERT INTO roles
                       (id, company_id, title, start_date, end_date, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, datetime('now'), datetime('now'))""",
                (role_id, company_id, role_title, start_date, end_date),
            )
            print(f"    + Created role: {role_title!r} @ {company_name!r} → {role_id[:8]}")

        # 3. Update matching achievements
        result = conn.execute(
            """UPDATE achievements
               SET role_id = ?
               WHERE company = ? AND role = ? AND role_id IS NULL""",
            (role_id, company_name, role_title),
        )
        print(f"      Updated {result.rowcount} achievement(s)")

    conn.commit()


# ---------------------------------------------------------------------------
# Step 4: Backfill bullet_variants table
# ---------------------------------------------------------------------------

TEXTBF_RE = re.compile(r"\\textbf\{([^}]+)\}")
LATEX_CMD_RE = re.compile(r"\\[a-zA-Z]+\{([^}]*)\}|\\[a-zA-Z]+")
HREF_RE = re.compile(r"\\href\{[^}]*\}\{([^}]*)\}")


def _strip_latex(text: str) -> str:
    """Convert a LaTeX-formatted bullet string to plain text.

    Handles:
      \\href{url}{label}  → label
      \\textbf{X}         → X
      other \\cmd{X}      → X
      remaining backslash commands → removed
    """
    # Replace \href{url}{label} with label first
    text = HREF_RE.sub(r"\1", text)
    # Replace \textbf{X} and other \cmd{X} with X
    text = re.sub(r"\\[a-zA-Z]+\{([^}]*)\}", r"\1", text)
    # Remove bare backslash commands with no braces
    text = re.sub(r"\\[a-zA-Z]+\b", "", text)
    # Collapse excess whitespace
    text = re.sub(r"[ \t]+", " ", text).strip()
    return text


def _extract_bold_spans(text: str) -> list[str]:
    """Return list of strings that appear inside \\textbf{...}."""
    return TEXTBF_RE.findall(text)


def backfill_bullet_variants(conn: sqlite3.Connection) -> None:
    """Parse achievements.bullet_variants JSON blobs and insert rows into bullet_variants table."""
    print("\n[4] Backfilling bullet_variants table...")

    achievements = conn.execute(
        "SELECT id, bullet_variants FROM achievements WHERE bullet_variants IS NOT NULL"
    ).fetchall()

    inserted_total = 0
    skipped_total = 0

    for ach_id, bv_json in achievements:
        # Skip if this achievement already has rows in the new table
        existing_count = conn.execute(
            "SELECT COUNT(*) FROM bullet_variants WHERE achievement_id = ?", (ach_id,)
        ).fetchone()[0]

        try:
            variants: list = json.loads(bv_json)
        except (json.JSONDecodeError, TypeError):
            print(f"  ! Could not parse bullet_variants for achievement {ach_id[:8]} — skipped")
            continue

        if not isinstance(variants, list) or not variants:
            continue

        if existing_count >= len(variants):
            skipped_total += len(variants)
            continue

        for variant_text in variants:
            if not isinstance(variant_text, str) or not variant_text.strip():
                continue

            bold_spans = _extract_bold_spans(variant_text)
            plain_text = _strip_latex(variant_text)
            token_length = len(plain_text.split())

            conn.execute(
                """INSERT INTO bullet_variants
                       (id, achievement_id, text, bold_spans, archetype_tags, token_length, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, datetime('now'))""",
                (
                    new_id(),
                    ach_id,
                    plain_text,
                    json.dumps(bold_spans),
                    json.dumps([]),
                    token_length,
                ),
            )
            inserted_total += 1

    conn.commit()
    print(f"  + Inserted {inserted_total} bullet_variant row(s)")
    print(f"  . Skipped {skipped_total} already-migrated variant(s)")


# ---------------------------------------------------------------------------
# Step 5: Parity check
# ---------------------------------------------------------------------------

def parity_check(conn: sqlite3.Connection) -> bool:
    """Verify role_id backfill is complete before any DROP COLUMN is attempted.

    Returns True if parity passes, False otherwise.
    """
    print("\n[5] Running parity check...")

    total = conn.execute("SELECT COUNT(*) FROM achievements").fetchone()[0]
    matched = conn.execute(
        "SELECT COUNT(*) FROM achievements WHERE role_id IS NOT NULL"
    ).fetchone()[0]
    unmatched = total - matched

    print(f"  Achievements total:           {total}")
    print(f"  Achievements with role_id:    {matched}")
    print(f"  Achievements without role_id: {unmatched}")

    if unmatched > 0:
        print(f"  FAIL: {unmatched} achievement(s) still missing role_id — parity NOT met")
        return False

    # Sample 5 random achievements and verify role resolves correctly
    samples = conn.execute("""
        SELECT a.id, a.company, a.role, r.title, c.name
        FROM achievements a
        JOIN roles r ON a.role_id = r.id
        JOIN companies c ON r.company_id = c.id
        ORDER BY RANDOM()
        LIMIT 5
    """).fetchall()

    print(f"\n  Spot-checking {len(samples)} random achievement(s):")
    all_ok = True
    for ach_id, a_company, a_role, r_title, c_name in samples:
        company_ok = (a_company == c_name)
        role_ok = (a_role == r_title)
        status = "OK" if (company_ok and role_ok) else "MISMATCH"
        print(
            f"    [{status}] {ach_id[:8]} "
            f"company={a_company!r}=={c_name!r} "
            f"role={a_role!r}=={r_title!r}"
        )
        if not (company_ok and role_ok):
            all_ok = False

    if all_ok:
        print("\n  PASS: role_id parity check passed")
    else:
        print("\n  FAIL: Spot-check found mismatches — DO NOT drop columns yet")

    # -- bullet_variants parity check ------------------------------------------
    print("\n  Checking bullet_variants parity...")

    # Achievements that had a non-null, non-empty bullet_variants blob
    bv_source_count = conn.execute("""
        SELECT COUNT(*) FROM achievements
        WHERE bullet_variants IS NOT NULL
          AND bullet_variants != ''
          AND bullet_variants != '[]'
    """).fetchone()[0]

    # Achievements that now have at least one row in the new bullet_variants table
    bv_migrated_count = conn.execute("""
        SELECT COUNT(DISTINCT achievement_id) FROM bullet_variants
    """).fetchone()[0]

    # Find any achievement with a source blob but zero rows migrated
    bv_missing_count = conn.execute("""
        SELECT COUNT(*) FROM achievements
        WHERE bullet_variants IS NOT NULL
          AND bullet_variants != ''
          AND bullet_variants != '[]'
          AND id NOT IN (SELECT DISTINCT achievement_id FROM bullet_variants)
    """).fetchone()[0]

    print(f"  Achievements with bullet_variants source blob: {bv_source_count}")
    print(f"  Achievements with migrated bullet_variant rows: {bv_migrated_count}")
    print(f"  Achievements missing migration:                 {bv_missing_count}")

    bv_ok = (bv_missing_count == 0)
    if not bv_ok:
        print(
            f"\n  FAIL: {bv_missing_count} achievement(s) had bullet_variants data "
            "but have no rows in the bullet_variants table — aborting"
        )
        raise RuntimeError(
            f"bullet_variants parity failed: {bv_missing_count} achievement(s) not migrated"
        )
    else:
        print("\n  PASS: bullet_variants parity check passed — safe to DROP bullet_variants column")

    role_parity_ok = all_ok and (unmatched == 0)
    return role_parity_ok and bv_ok


# ---------------------------------------------------------------------------
# TODO: Run parity check, then uncomment DROP statements
# ---------------------------------------------------------------------------
# After running this script and confirming parity_check() returns True,
# manually run the following SQL against db/career.db:
#
#   -- SQLite does not support DROP COLUMN directly in older versions.
#   -- Use the table-rebuild approach for SQLite < 3.35, or:
#
#   -- ALTER TABLE achievements DROP COLUMN company;
#   -- ALTER TABLE achievements DROP COLUMN role;
#   -- ALTER TABLE achievements DROP COLUMN bullet_variants;
#
# SQLite 3.35+ supports DROP COLUMN. Verify with:
#   python3 -c "import sqlite3; print(sqlite3.sqlite_version)"
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    if not DB_PATH.exists():
        print(f"ERROR: Database not found at {DB_PATH}", file=sys.stderr)
        sys.exit(1)

    print(f"Career OS — v2 Migration")
    print(f"Database: {DB_PATH}")

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = OFF")  # allow backfill before all FKs are satisfied

    try:
        create_tables(conn)
        alter_existing_tables(conn)
        backfill_roles(conn)
        backfill_bullet_variants(conn)
        passed = parity_check(conn)
    finally:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.close()

    print("\n--- Migration complete ---")
    if passed:
        print("Parity: PASS — old columns (company, role, bullet_variants) are safe to drop.")
        print("See the TODO block at the bottom of this script for DROP statements.")
        print("bullet_variants column DROP is also safe — parity verified above.")
    else:
        print("Parity: FAIL — review output above before dropping any columns.")
        sys.exit(1)


if __name__ == "__main__":
    main()
