"""Database utilities for safe inserts and queries."""

import sqlite3
from pathlib import Path
from typing import Any

from src.schema_reference import validate_insert_data


def insert_row(
    table: str,
    data: dict[str, Any],
    db_path: Path = Path("db/career.db"),
) -> str:
    """
    Insert a row into a table with schema validation.
    Raises ValueError if data contains invalid columns.
    Returns the ID of the inserted row.
    """
    is_valid, errors = validate_insert_data(table, data)
    if not is_valid:
        raise ValueError(f"Insert validation failed: {'; '.join(errors)}")

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    columns = ", ".join(data.keys())
    placeholders = ", ".join(["?" for _ in data])
    values = tuple(data.values())

    cursor.execute(
        f"INSERT INTO {table} ({columns}) VALUES ({placeholders})",
        values,
    )
    conn.commit()
    conn.close()

    return data.get("id", None)


def get_company_by_name(name: str, db_path: Path = Path("db/career.db")) -> dict | None:
    """Query a company by name (case-insensitive). Returns dict or None."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    result = cursor.execute(
        "SELECT * FROM companies WHERE lower(name) = lower(?)",
        [name],
    ).fetchone()

    conn.close()

    return dict(result) if result else None
