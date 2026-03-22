"""Daily brief — aggregate daily job search priorities from SQLite.

Pulls from:
- crm_contacts (overdue follow-ups via crm.get_overdue_followups)
- job_tracking (deadlines, stale statuses, interview prep, offers)
"""

import sqlite3
from datetime import date, timedelta
from pathlib import Path

from src.crm import get_overdue_followups
from src.utils import get_project_root, today_iso

DB_PATH = get_project_root() / "db" / "career.db"

# Days in a status before a job is considered stale
STALE_THRESHOLDS: dict[str, int] = {
    "preparing": 7,   # Should have applied by now
    "applied": 14,    # No response — worth a follow-up nudge
    "bookmarked": 30, # Sitting idle too long
}

# How many days ahead to surface upcoming deadlines
DEADLINE_LOOKAHEAD_DAYS = 5


def _get_db() -> sqlite3.Connection:
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found at {DB_PATH}. "
            "Run 'python scripts/init_sqlite.py' first."
        )
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def _row_to_job(row: sqlite3.Row) -> dict:
    return {k: row[k] for k in row.keys()}


def get_job_pipeline(as_of: str | None = None) -> dict[str, list[dict]]:
    """Return job tracking items grouped by action type.

    Args:
        as_of: ISO 8601 date to evaluate against. Defaults to today.

    Returns:
        Dict with keys: interview_prep, offer_decisions, upcoming_deadlines,
        stale_applications, stale_preparing, stale_bookmarked.
    """
    today = as_of or today_iso()
    deadline_cutoff = (date.fromisoformat(today) + timedelta(days=DEADLINE_LOOKAHEAD_DAYS)).isoformat()
    active_statuses = ("bookmarked", "preparing", "applied", "interviewing", "offer")

    conn = _get_db()
    try:
        rows = conn.execute(
            "SELECT * FROM job_tracking WHERE status IN ({}) ORDER BY updated_at DESC".format(
                ",".join("?" * len(active_statuses))
            ),
            list(active_statuses),
        ).fetchall()
    finally:
        conn.close()

    jobs = [_row_to_job(r) for r in rows]

    interview_prep: list[dict] = []
    offer_decisions: list[dict] = []
    upcoming_deadlines: list[dict] = []
    stale_applications: list[dict] = []
    stale_preparing: list[dict] = []
    stale_bookmarked: list[dict] = []

    for job in jobs:
        status = job["status"]

        # Always-show categories
        if status == "interviewing":
            interview_prep.append(job)
        elif status == "offer":
            offer_decisions.append(job)

        # Upcoming deadlines (any active status)
        deadline = job.get("deadline")
        if deadline and today <= deadline <= deadline_cutoff:
            upcoming_deadlines.append(job)

        # Stale checks
        ref_date_str = None
        stale_days = None

        if status == "applied":
            ref_date_str = job.get("applied_date") or job.get("updated_at", "")[:10]
            stale_days = STALE_THRESHOLDS["applied"]
        elif status == "preparing":
            ref_date_str = job.get("updated_at", "")[:10]
            stale_days = STALE_THRESHOLDS["preparing"]
        elif status == "bookmarked":
            ref_date_str = job.get("updated_at", "")[:10]
            stale_days = STALE_THRESHOLDS["bookmarked"]

        if ref_date_str and stale_days:
            try:
                ref_date = date.fromisoformat(ref_date_str)
                stale_from = (ref_date + timedelta(days=stale_days)).isoformat()
                if stale_from <= today:
                    days_stale = (date.fromisoformat(today) - ref_date).days
                    job["days_stale"] = days_stale
                    if status == "applied":
                        stale_applications.append(job)
                    elif status == "preparing":
                        stale_preparing.append(job)
                    elif status == "bookmarked":
                        stale_bookmarked.append(job)
            except ValueError:
                pass

    return {
        "interview_prep": interview_prep,
        "offer_decisions": offer_decisions,
        "upcoming_deadlines": upcoming_deadlines,
        "stale_applications": stale_applications,
        "stale_preparing": stale_preparing,
        "stale_bookmarked": stale_bookmarked,
    }


def get_daily_brief(as_of: str | None = None) -> dict:
    """Aggregate all daily priorities into a single structured dict.

    Args:
        as_of: ISO 8601 date to evaluate against. Defaults to today.

    Returns:
        Dict with keys: date, crm_overdue, job_pipeline (sub-dict).
    """
    today = as_of or today_iso()
    return {
        "date": today,
        "crm_overdue": get_overdue_followups(today),
        "job_pipeline": get_job_pipeline(today),
    }
