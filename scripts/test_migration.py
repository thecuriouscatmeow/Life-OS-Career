import sqlite3
import pytest
from migrate_to_companies_db import migrate

def test_migration_creates_companies_and_updates_refs():
    conn = sqlite3.connect(":memory:")
    conn.execute("PRAGMA foreign_keys=OFF;")
    conn.execute("CREATE TABLE job_tracking (id TEXT PRIMARY KEY, company TEXT, title TEXT)")
    conn.execute("CREATE TABLE crm_contacts (id TEXT PRIMARY KEY, company TEXT, name TEXT)")
    conn.execute("INSERT INTO job_tracking (id, company, title) VALUES ('j1', 'Vercel', 'SWE')")
    conn.execute("INSERT INTO crm_contacts (id, company, name) VALUES ('c1', 'Vercel', 'Alice')")
    conn.commit()

    migrate(conn)

    companies = conn.execute("SELECT id, name FROM companies").fetchall()
    assert len(companies) == 1
    assert companies[0][1] == 'Vercel'
    comp_id = companies[0][0]

    job = conn.execute("SELECT company_id FROM job_tracking WHERE id = 'j1'").fetchone()
    assert job[0] == comp_id
