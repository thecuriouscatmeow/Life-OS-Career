"""Initialize SQLite database from schema.sql."""

import sqlite3
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = PROJECT_ROOT / "db" / "schema.sql"
DB_PATH = PROJECT_ROOT / "db" / "career.db"


def init_database(db_path: Path = DB_PATH) -> None:
    """Create SQLite database and apply schema."""
    schema_sql = SCHEMA_PATH.read_text()

    db_path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(str(db_path))
    try:
        conn.executescript(schema_sql)
        conn.commit()

        # Verify tables were created
        cursor = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
        )
        tables = [row[0] for row in cursor.fetchall()]
        print(f"Database created at: {db_path}")
        print(f"Tables: {', '.join(tables)}")
    finally:
        conn.close()


if __name__ == "__main__":
    if DB_PATH.exists():
        response = input(f"{DB_PATH} already exists. Overwrite? [y/N] ")
        if response.lower() != "y":
            print("Aborted.")
            raise SystemExit(0)
        DB_PATH.unlink()

    init_database()
