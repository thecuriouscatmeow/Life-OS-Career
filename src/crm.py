"""CRM module — CRUD operations for networking contacts in SQLite.

Authoritative store is Notion; SQLite is the mirror.
Writes go to SQLite for local use and are pushed/pulled via notion_sync.py.
"""

import json
import sqlite3
from datetime import date, datetime, timedelta
from pathlib import Path

from src.schema_validator import validate_or_raise
from src.utils import generate_uuid, get_project_root, now_iso, today_iso

DB_PATH = get_project_root() / "db" / "career.db"

# Days since last contact before a follow-up is considered overdue (default)
OVERDUE_THRESHOLDS: dict[str, int] = {
    "recruiter": 7,
    "hiring_manager": 5,
    "peer": 14,
    "mentor": 21,
    "referral": 10,
}

# When a linked job is in an active stage, shorten the follow-up window
ACTIVE_JOB_THRESHOLDS: dict[str, int] = {
    "offer": 1,
    "interviewing": 2,
    "applied": 4,
    "preparing": 5,
}


def get_db_connection() -> sqlite3.Connection:
    """Return a SQLite connection with row factory."""
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found at {DB_PATH}. "
            f"Run 'python scripts/init_sqlite.py' first."
        )
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def _row_to_contact(row: sqlite3.Row) -> dict:
    """Convert a DB row to a contact dict, deserializing JSON fields."""
    contact = dict(row)
    for field in ("interaction_log", "linked_job_ids"):
        raw = contact.get(field)
        if isinstance(raw, str):
            try:
                contact[field] = json.loads(raw)
            except (json.JSONDecodeError, ValueError):
                contact[field] = []
        elif raw is None:
            contact[field] = []
    return contact


# ---------------------------------------------------------------------------
# CREATE
# ---------------------------------------------------------------------------

def create_contact(
    name: str,
    relationship_type: str,
    company: str | None = None,
    role: str | None = None,
    email: str | None = None,
    linkedin_url: str | None = None,
    notes: str | None = None,
    follow_up_date: str | None = None,
) -> dict:
    """Create a new CRM contact in SQLite.

    Args:
        name: Full name of the contact.
        relationship_type: One of recruiter, hiring_manager, peer, mentor, referral.
        company: Current company.
        role: Contact's role or title.
        email: Email address.
        linkedin_url: LinkedIn profile URL.
        notes: Free-form notes.
        follow_up_date: ISO 8601 date string for next follow-up.

    Returns:
        The created contact dict.
    """
    contact_id = generate_uuid()
    ts = now_iso()

    contact = {
        "id": contact_id,
        "name": name,
        "relationship_type": relationship_type,
        "interaction_log": [],
        "linked_job_ids": [],
        "created_at": ts,
        "updated_at": ts,
    }
    if company:
        contact["company"] = company
    if role:
        contact["role"] = role
    if email:
        contact["email"] = email
    if linkedin_url:
        contact["linkedin_url"] = linkedin_url
    if notes:
        contact["notes"] = notes
    if follow_up_date:
        contact["follow_up_date"] = follow_up_date

    validate_or_raise(contact, "crm_contact")

    conn = get_db_connection()
    try:
        conn.execute(
            """
            INSERT INTO crm_contacts
                (id, name, company, role, email, linkedin_url, relationship_type,
                 interaction_log, follow_up_date, notes, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                contact_id, name, company, role, email, linkedin_url,
                relationship_type, json.dumps([]), follow_up_date, notes, ts, ts,
            ),
        )
        conn.commit()
    finally:
        conn.close()

    print(f"Contact created: {name} ({relationship_type}) — {contact_id}")
    return contact


# ---------------------------------------------------------------------------
# READ
# ---------------------------------------------------------------------------

def get_contact(contact_id: str) -> dict | None:
    """Fetch a single contact by ID. Returns None if not found."""
    conn = get_db_connection()
    try:
        row = conn.execute(
            "SELECT * FROM crm_contacts WHERE id = ?", [contact_id]
        ).fetchone()
        return _row_to_contact(row) if row else None
    finally:
        conn.close()


def find_contact_by_name(name: str) -> list[dict]:
    """Find contacts whose name contains the given string (case-insensitive)."""
    conn = get_db_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM crm_contacts WHERE name LIKE ? ORDER BY updated_at DESC",
            [f"%{name}%"],
        ).fetchall()
        return [_row_to_contact(r) for r in rows]
    finally:
        conn.close()


def list_contacts(
    relationship_type: str | None = None,
    status_filter: str | None = None,
    limit: int = 50,
) -> list[dict]:
    """List contacts with optional filters.

    Args:
        relationship_type: Filter by type (recruiter, hiring_manager, etc.).
        status_filter: Reserved for future Notion status sync.
        limit: Max results.

    Returns:
        List of contact dicts ordered by most recently updated.
    """
    query = "SELECT * FROM crm_contacts WHERE 1=1"
    params: list = []

    if relationship_type:
        query += " AND relationship_type = ?"
        params.append(relationship_type)

    query += f" ORDER BY updated_at DESC LIMIT {limit}"

    conn = get_db_connection()
    try:
        rows = conn.execute(query, params).fetchall()
        return [_row_to_contact(r) for r in rows]
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# UPDATE
# ---------------------------------------------------------------------------

def update_contact(contact_id: str, **fields) -> dict:
    """Update fields on an existing contact.

    Pass any subset of: name, company, role, email, linkedin_url,
    relationship_type, notes, follow_up_date.

    Returns:
        Updated contact dict.
    """
    allowed = {
        "name", "company", "role", "email", "linkedin_url",
        "relationship_type", "notes", "follow_up_date",
    }
    updates = {k: v for k, v in fields.items() if k in allowed}
    if not updates:
        raise ValueError(f"No valid fields to update. Allowed: {allowed}")

    ts = now_iso()
    updates["updated_at"] = ts

    set_clause = ", ".join(f"{k} = ?" for k in updates)
    values = list(updates.values()) + [contact_id]

    conn = get_db_connection()
    try:
        conn.execute(
            f"UPDATE crm_contacts SET {set_clause} WHERE id = ?", values
        )
        conn.commit()
        row = conn.execute(
            "SELECT * FROM crm_contacts WHERE id = ?", [contact_id]
        ).fetchone()
        if not row:
            raise ValueError(f"Contact not found: {contact_id}")
        return _row_to_contact(row)
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# INTERACTIONS
# ---------------------------------------------------------------------------

def log_interaction(
    contact_id: str,
    interaction_type: str,
    notes: str = "",
    interaction_date: str | None = None,
    auto_schedule: bool = False,
) -> dict:
    """Append an interaction entry to a contact's log and update last contact date.

    Args:
        contact_id: ID of the contact.
        interaction_type: One of message, email, call, meeting, referral, note.
        notes: Summary of the interaction.
        interaction_date: ISO 8601 date. Defaults to today.
        auto_schedule: If True, auto-set follow_up_date using effective_follow_up_days()
            when no future follow-up is already scheduled.

    Returns:
        Updated contact dict.
    """
    valid_types = {"message", "email", "call", "meeting", "referral", "note"}
    if interaction_type not in valid_types:
        raise ValueError(
            f"Invalid interaction type '{interaction_type}'. "
            f"Must be one of: {sorted(valid_types)}"
        )

    entry_date = interaction_date or today_iso()
    entry = {"date": entry_date, "type": interaction_type}
    if notes:
        entry["notes"] = notes

    conn = get_db_connection()
    try:
        row = conn.execute(
            "SELECT interaction_log FROM crm_contacts WHERE id = ?", [contact_id]
        ).fetchone()
        if not row:
            raise ValueError(f"Contact not found: {contact_id}")

        log: list[dict] = []
        if row["interaction_log"]:
            try:
                log = json.loads(row["interaction_log"])
            except (json.JSONDecodeError, ValueError):
                log = []

        log.append(entry)
        # Sort log by date ascending
        log.sort(key=lambda e: e.get("date", ""))

        ts = now_iso()
        conn.execute(
            "UPDATE crm_contacts SET interaction_log = ?, updated_at = ? WHERE id = ?",
            [json.dumps(log), ts, contact_id],
        )
        conn.commit()

        row = conn.execute(
            "SELECT * FROM crm_contacts WHERE id = ?", [contact_id]
        ).fetchone()
        contact = _row_to_contact(row)
    finally:
        conn.close()

    if auto_schedule:
        today = today_iso()
        existing_fup = contact.get("follow_up_date")
        if not existing_fup or existing_fup <= today:
            days, reason = effective_follow_up_days(
                contact_id, contact.get("relationship_type", "peer")
            )
            new_fup = suggest_follow_up_date(
                contact.get("relationship_type", "peer"),
                from_date=entry_date,
                days_override=days,
            )
            contact = set_follow_up(contact_id, new_fup)
            print(f"Follow-up auto-scheduled: {new_fup} ({reason})")

    print(f"Interaction logged: {contact['name']} — {interaction_type} on {entry_date}")
    return contact


# ---------------------------------------------------------------------------
# FOLLOW-UP SCHEDULING
# ---------------------------------------------------------------------------

def get_overdue_followups(as_of: str | None = None) -> list[dict]:
    """Return contacts with overdue follow-up dates or overdue by last-contact threshold.

    A contact is overdue if:
    1. follow_up_date is set and is <= today, OR
    2. Last interaction date + threshold (by relationship_type) <= today

    Args:
        as_of: ISO 8601 date to evaluate against. Defaults to today.

    Returns:
        List of overdue contact dicts, each with an added 'overdue_reason' field.
    """
    today = as_of or today_iso()
    overdue: list[dict] = []

    conn = get_db_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM crm_contacts ORDER BY follow_up_date ASC"
        ).fetchall()
        contacts = [_row_to_contact(r) for r in rows]
    finally:
        conn.close()

    for contact in contacts:
        reasons = []

        # Reason 1: explicit follow_up_date passed
        fup = contact.get("follow_up_date")
        if fup and fup <= today:
            reasons.append(f"follow-up due {fup}")

        # Reason 2: last interaction older than threshold
        log = contact.get("interaction_log", [])
        if log:
            last_date_str = max((e.get("date", "") for e in log), default="")
            if last_date_str:
                try:
                    last_date = date.fromisoformat(last_date_str)
                    threshold = OVERDUE_THRESHOLDS.get(
                        contact.get("relationship_type", ""), 14
                    )
                    overdue_date = last_date + timedelta(days=threshold)
                    if overdue_date.isoformat() <= today:
                        days_ago = (date.fromisoformat(today) - last_date).days
                        reasons.append(
                            f"last contact {days_ago}d ago "
                            f"(threshold: {threshold}d for {contact.get('relationship_type', '?')})"
                        )
                except ValueError:
                    pass

        if reasons:
            contact["overdue_reason"] = "; ".join(reasons)
            overdue.append(contact)

    return overdue


def suggest_follow_up_date(
    relationship_type: str,
    from_date: str | None = None,
    days_override: int | None = None,
) -> str:
    """Return a recommended follow-up date as an ISO 8601 string.

    Args:
        relationship_type: One of recruiter, hiring_manager, peer, mentor, referral.
        from_date: ISO 8601 date to count forward from. Defaults to today.
        days_override: Use this many days instead of the relationship threshold.

    Returns:
        ISO 8601 date string (YYYY-MM-DD).
    """
    base = date.fromisoformat(from_date) if from_date else date.fromisoformat(today_iso())
    days = days_override if days_override is not None else OVERDUE_THRESHOLDS.get(relationship_type, 14)
    return (base + timedelta(days=days)).isoformat()


def get_linked_job_statuses(contact_id: str) -> list[str]:
    """Return the job statuses for all jobs linked to this contact.

    Queries crm_job_links → job_tracking.

    Returns:
        List of status strings (may be empty if no linked jobs or table absent).
    """
    conn = get_db_connection()
    try:
        rows = conn.execute(
            """
            SELECT jt.status
            FROM crm_job_links cjl
            JOIN job_tracking jt ON cjl.job_id = jt.id
            WHERE cjl.contact_id = ?
            """,
            [contact_id],
        ).fetchall()
        return [r["status"] for r in rows]
    except Exception:
        return []
    finally:
        conn.close()


def effective_follow_up_days(contact_id: str, relationship_type: str) -> tuple[int, str]:
    """Return the effective follow-up interval in days and the reason.

    If any linked job is in an active stage (offer, interviewing, applied,
    preparing), the shorter ACTIVE_JOB_THRESHOLDS value is used when it
    would produce a sooner follow-up than the default relationship threshold.

    Returns:
        Tuple of (days: int, reason: str).
    """
    default_days = OVERDUE_THRESHOLDS.get(relationship_type, 14)
    reason = f"{relationship_type} default ({default_days}d)"

    statuses = get_linked_job_statuses(contact_id)
    for status in statuses:
        active_days = ACTIVE_JOB_THRESHOLDS.get(status)
        if active_days is not None and active_days < default_days:
            default_days = active_days
            reason = f"active job in '{status}' stage ({active_days}d)"

    return default_days, reason


def set_follow_up(contact_id: str, follow_up_date: str) -> dict:
    """Set or update the next follow-up date for a contact.

    Args:
        contact_id: ID of the contact.
        follow_up_date: ISO 8601 date string (YYYY-MM-DD).

    Returns:
        Updated contact dict.
    """
    return update_contact(contact_id, follow_up_date=follow_up_date)
