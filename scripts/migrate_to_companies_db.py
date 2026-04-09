import sqlite3
import uuid
from pathlib import Path

def migrate(conn: sqlite3.Connection):
    conn.execute("PRAGMA foreign_keys=OFF;")
    
    # 1. Create companies table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS companies (
            id TEXT PRIMARY KEY,
            notion_page_id TEXT UNIQUE,
            name TEXT NOT NULL UNIQUE,
            website TEXT,
            industry TEXT,
            size TEXT,
            trust_score INTEGER,
            culture_score INTEGER,
            financial_score INTEGER,
            growth_score INTEGER,
            product_summary TEXT,
            tech_stack TEXT,
            clients TEXT,
            risks TEXT,
            opportunities TEXT,
            positioning_notes TEXT,
            last_researched TEXT,
            created_at TEXT DEFAULT (datetime('now')),
            updated_at TEXT DEFAULT (datetime('now'))
        )
    """)
    
    # 2. Extract unique companies
    companies = set()
    for row in conn.execute("SELECT company FROM job_tracking WHERE company IS NOT NULL"):
        companies.add(row[0])
    try:
        for row in conn.execute("SELECT company FROM crm_contacts WHERE company IS NOT NULL"):
            companies.add(row[0])
    except sqlite3.OperationalError:
        pass # Table might not exist in old schema during partial tests
        
    # 3. Insert companies
    comp_map = {}
    for comp in companies:
        cid = str(uuid.uuid4())
        conn.execute("INSERT OR IGNORE INTO companies (id, name) VALUES (?, ?)", (cid, comp))
        row = conn.execute("SELECT id FROM companies WHERE name = ?", (comp,)).fetchone()
        comp_map[comp] = row[0]
        
    # 4. Migrate job_tracking
    conn.execute("ALTER TABLE job_tracking ADD COLUMN company_id TEXT REFERENCES companies(id)")
    for comp, cid in comp_map.items():
        conn.execute("UPDATE job_tracking SET company_id = ? WHERE company = ?", (cid, comp))
    
    # 5. Migrate crm_contacts
    try:
        conn.execute("ALTER TABLE crm_contacts ADD COLUMN company_id TEXT REFERENCES companies(id)")
        for comp, cid in comp_map.items():
            conn.execute("UPDATE crm_contacts SET company_id = ? WHERE company = ?", (cid, comp))
    except sqlite3.OperationalError:
        pass
        
    conn.commit()
    conn.execute("PRAGMA foreign_keys=ON;")

if __name__ == "__main__":
    db_path = Path(__file__).parent.parent / "db" / "career.db"
    conn = sqlite3.connect(db_path)
    migrate(conn)
    print("Migration complete.")
