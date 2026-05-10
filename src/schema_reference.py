"""
Schema reference and validation helpers.

Maps table names to their column definitions for safe inserts.
Use this to validate data before writing to SQLite — prevents column name mismatches.
"""

COMPANIES_SCHEMA = {
    "id": "TEXT PRIMARY KEY",
    "notion_page_id": "TEXT UNIQUE",
    "name": "TEXT NOT NULL UNIQUE",
    "website": "TEXT",
    "industry": "TEXT",
    "size": "TEXT",  # e.g., '10000+', '5000-10000'
    "trust_score": "INTEGER",
    "culture_score": "INTEGER",
    "financial_score": "INTEGER",
    "growth_score": "INTEGER",
    "product_summary": "TEXT",  # JSON array or text
    "tech_stack": "TEXT",  # JSON array
    "clients": "TEXT",  # JSON array
    "risks": "TEXT",  # JSON array
    "opportunities": "TEXT",  # JSON array
    "positioning_notes": "TEXT",
    "last_researched": "TEXT",  # ISO 8601 timestamp
    "created_at": "TEXT DEFAULT (datetime('now'))",
    "updated_at": "TEXT DEFAULT (datetime('now'))",
}

JOB_TRACKING_SCHEMA = {
    "id": "TEXT PRIMARY KEY",
    "notion_page_id": "TEXT UNIQUE",
    "company": "TEXT NOT NULL",
    "title": "TEXT NOT NULL",
    "location": "TEXT",
    "url": "TEXT NOT NULL",
    "description": "TEXT",
    "requirements": "TEXT",  # JSON array
    "preferred_qualifications": "TEXT",  # JSON array
    "salary_min": "REAL",
    "salary_max": "REAL",
    "salary_currency": "TEXT DEFAULT 'USD'",
    "status": "TEXT NOT NULL DEFAULT 'bookmarked'",
    "posted_date": "TEXT",
    "deadline": "TEXT",
    "applied_date": "TEXT",
    "resume_variant_id": "TEXT",
    "cover_letter_path": "TEXT",
    "referral_contact_id": "TEXT",
    "narrative_angle": "TEXT",
    "notes": "TEXT",
    "follow_up_dates": "TEXT",  # JSON array
    "created_at": "TEXT DEFAULT (datetime('now'))",
    "updated_at": "TEXT DEFAULT (datetime('now'))",
}

SCHEMA_MAP = {
    "companies": COMPANIES_SCHEMA,
    "job_tracking": JOB_TRACKING_SCHEMA,
}


def get_valid_columns(table_name: str) -> set[str]:
    """Get list of valid column names for a table."""
    if table_name not in SCHEMA_MAP:
        raise ValueError(f"Unknown table: {table_name}")
    return set(SCHEMA_MAP[table_name].keys())


def validate_insert_data(table_name: str, data: dict) -> tuple[bool, list[str]]:
    """
    Validate that all data keys match valid columns.
    Returns (is_valid, error_messages).
    """
    if table_name not in SCHEMA_MAP:
        return False, [f"Unknown table: {table_name}"]

    valid_columns = get_valid_columns(table_name)
    invalid_keys = set(data.keys()) - valid_columns

    if invalid_keys:
        return False, [f"Invalid columns for {table_name}: {', '.join(sorted(invalid_keys))}"]

    return True, []
