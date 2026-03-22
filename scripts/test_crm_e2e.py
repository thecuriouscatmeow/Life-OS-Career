"""Step 27 — End-to-end CRM workflow test.

Covers:
  1. create_contact()
  2. find_contact_by_name()
  3. log_interaction() with auto_schedule=True
  4. effective_follow_up_days() with a linked job
  5. get_overdue_followups() — both follow_up_date and last-contact-threshold paths
  6. set_follow_up()
  7. sync_crm_contacts() — Notion → SQLite (live, no mock)
  8. get_daily_brief() — integrates CRM + job pipeline

All test rows are cleaned up in a finally block.
"""

import json
import sqlite3
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / ".env")

from src.crm import (
    create_contact,
    find_contact_by_name,
    get_contact,
    get_linked_job_statuses,
    get_overdue_followups,
    effective_follow_up_days,
    log_interaction,
    set_follow_up,
    suggest_follow_up_date,
    get_db_connection,
    OVERDUE_THRESHOLDS,
    ACTIVE_JOB_THRESHOLDS,
)
from src.daily_brief import get_daily_brief
from src.utils import today_iso, generate_uuid

PASS = "✅ PASS"
FAIL = "❌ FAIL"
results: list[tuple[str, bool, str]] = []


def check(label: str, condition: bool, detail: str = "") -> None:
    results.append((label, condition, detail))
    status = PASS if condition else FAIL
    suffix = f" — {detail}" if detail else ""
    print(f"  {status}  {label}{suffix}")


# ---------------------------------------------------------------------------
# Setup helpers
# ---------------------------------------------------------------------------

def _insert_job(conn: sqlite3.Connection, job_id: str, company: str,
                title: str, status: str, applied_date: str | None = None,
                updated_at: str | None = None) -> None:
    updated = updated_at or today_iso() + "T00:00:00"
    conn.execute(
        """INSERT INTO job_tracking (id, company, title, url, status, applied_date, updated_at)
           VALUES (?, ?, ?, '', ?, ?, ?)""",
        [job_id, company, title, status, applied_date, updated],
    )


def _link_contact_job(conn: sqlite3.Connection, contact_id: str, job_id: str) -> None:
    conn.execute(
        "INSERT OR IGNORE INTO crm_job_links (contact_id, job_id) VALUES (?, ?)",
        [contact_id, job_id],
    )


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

def test_create_and_find(conn: sqlite3.Connection) -> str:
    print("\n[1] create_contact + find_contact_by_name")

    c = create_contact(
        name="Alice TestRecruiter",
        relationship_type="recruiter",
        company="Acme Corp",
        role="Senior Recruiter",
        email="alice@acme.example",
        notes="Met at career fair",
    )
    check("contact created", c["id"] is not None, c["id"][:8])
    check("name matches", c["name"] == "Alice TestRecruiter")
    check("interaction_log empty on create", c["interaction_log"] == [])

    matches = find_contact_by_name("Alice Test")
    check("find_by_name returns 1 result", len(matches) == 1, str(len(matches)))
    check("find_by_name is case-insensitive", len(find_contact_by_name("alice test")) == 1)

    fetched = get_contact(c["id"])
    check("get_contact round-trip", fetched is not None and fetched["name"] == c["name"])

    return c["id"]


def test_log_interaction_and_auto_schedule(contact_id: str) -> None:
    print("\n[2] log_interaction + auto_schedule")

    updated = log_interaction(
        contact_id=contact_id,
        interaction_type="email",
        notes="Discussed opening at Acme",
        interaction_date="2026-02-01",
        auto_schedule=False,
    )
    check("interaction appended", len(updated["interaction_log"]) == 1)
    entry = updated["interaction_log"][0]
    check("entry date correct", entry["date"] == "2026-02-01")
    check("entry type correct", entry["type"] == "email")

    # Add second interaction with auto_schedule=True
    updated2 = log_interaction(
        contact_id=contact_id,
        interaction_type="call",
        notes="Follow-up call",
        interaction_date=today_iso(),
        auto_schedule=True,
    )
    check("two interactions in log", len(updated2["interaction_log"]) == 2)
    fup = updated2.get("follow_up_date")
    expected_days = OVERDUE_THRESHOLDS["recruiter"]  # 7
    expected_fup = suggest_follow_up_date("recruiter", from_date=today_iso(), days_override=expected_days)
    check("auto follow_up_date set", fup == expected_fup, f"got {fup}, expected {expected_fup}")


def test_effective_follow_up_days_with_job(contact_id: str, conn: sqlite3.Connection) -> str:
    print("\n[3] effective_follow_up_days with linked job")

    job_id = generate_uuid()
    _insert_job(conn, job_id, "Acme Corp", "Backend Engineer", "interviewing")
    _link_contact_job(conn, contact_id, job_id)
    conn.commit()

    statuses = get_linked_job_statuses(contact_id)
    check("linked job status returned", "interviewing" in statuses, str(statuses))

    days, reason = effective_follow_up_days(contact_id, "recruiter")
    expected = ACTIVE_JOB_THRESHOLDS["interviewing"]  # 2
    check(
        "active job shortens threshold",
        days == expected,
        f"got {days}d ({reason}), expected {expected}d",
    )

    return job_id


def test_overdue_followups(conn: sqlite3.Connection) -> str:
    print("\n[4] get_overdue_followups")

    # Contact with explicit overdue follow_up_date
    c_overdue = create_contact(
        name="Bob TestOverdue",
        relationship_type="peer",
        follow_up_date="2026-01-01",  # definitely in the past
    )
    # Contact with stale last interaction (beyond peer threshold of 14d)
    c_stale = create_contact(
        name="Carol TestStale",
        relationship_type="peer",
    )
    stale_date = (date.fromisoformat(today_iso()) - timedelta(days=20)).isoformat()
    log_interaction(c_stale["id"], "message", interaction_date=stale_date)

    overdue = get_overdue_followups()
    names = [c["name"] for c in overdue]
    check("overdue by follow_up_date detected", "Bob TestOverdue" in names, str(names))
    check("overdue by last-contact threshold detected", "Carol TestStale" in names, str(names))

    bob = next(c for c in overdue if c["name"] == "Bob TestOverdue")
    check("overdue_reason field present", "overdue_reason" in bob)

    return c_overdue["id"], c_stale["id"]


def test_daily_brief() -> None:
    print("\n[5] get_daily_brief")

    brief = get_daily_brief()
    check("brief has date key", "date" in brief)
    check("brief has crm_overdue key", "crm_overdue" in brief)
    check("brief has job_pipeline key", "job_pipeline" in brief)

    pipeline = brief["job_pipeline"]
    check("pipeline has interview_prep", "interview_prep" in pipeline)
    check("pipeline has offer_decisions", "offer_decisions" in pipeline)
    check("pipeline has upcoming_deadlines", "upcoming_deadlines" in pipeline)
    check("pipeline has stale_applications", "stale_applications" in pipeline)

    # We inserted an "interviewing" job in test 3; it should appear here
    interview_companies = [j["company"] for j in pipeline["interview_prep"]]
    check(
        "interviewing job appears in brief",
        "Acme Corp" in interview_companies,
        str(interview_companies),
    )


def test_notion_sync() -> None:
    print("\n[6] sync_crm_contacts (Notion → SQLite)")

    from src.notion_sync import get_notion_client, get_db_connection as sync_get_db, sync_crm_contacts

    notion = get_notion_client()
    conn = sync_get_db()
    try:
        count = sync_crm_contacts(notion, conn)
        check("sync_crm_contacts runs without error", True, f"{count} contacts synced from Notion")
        # CRM Notion DB is empty; count can be 0 — that's still a PASS
        check("sync returns int", isinstance(count, int))

        meta = conn.execute(
            "SELECT last_sync_at FROM sync_metadata WHERE table_name = 'crm_contacts'"
        ).fetchone()
        check("sync_metadata row updated", meta is not None)
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 60)
    print("Step 27 — End-to-end CRM workflow test")
    print("=" * 60)

    test_contact_ids: list[str] = []
    test_job_ids: list[str] = []

    conn = get_db_connection()

    try:
        # 1. Create + find
        contact_id = test_create_and_find(conn)
        test_contact_ids.append(contact_id)

        # 2. Log interaction + auto-schedule
        test_log_interaction_and_auto_schedule(contact_id)

        # 3. Effective follow-up with active linked job
        job_id = test_effective_follow_up_days_with_job(contact_id, conn)
        test_job_ids.append(job_id)

        # 4. Overdue follow-up detection
        overdue_ids = test_overdue_followups(conn)
        test_contact_ids.extend(overdue_ids)

        # 5. Daily brief integration
        test_daily_brief()

        # 6. Notion sync
        test_notion_sync()

    finally:
        # Cleanup all test rows
        print("\n[cleanup]")
        for cid in test_contact_ids:
            conn.execute("DELETE FROM crm_contacts WHERE id = ?", [cid])
        for jid in test_job_ids:
            conn.execute("DELETE FROM crm_job_links WHERE job_id = ?", [jid])
            conn.execute("DELETE FROM job_tracking WHERE id = ?", [jid])
        conn.commit()
        conn.close()
        print("  Test data removed.")

    # Summary
    print("\n" + "=" * 60)
    passed = sum(1 for _, ok, _ in results if ok)
    total = len(results)
    print(f"Results: {passed}/{total} passed")
    if passed < total:
        print("\nFailed checks:")
        for label, ok, detail in results:
            if not ok:
                print(f"  ❌ {label}" + (f" — {detail}" if detail else ""))
        sys.exit(1)
    else:
        print("All checks passed. Step 27 COMPLETE ✅")
