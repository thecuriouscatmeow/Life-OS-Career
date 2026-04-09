-- Career OS SQLite Schema
-- Mirror of Notion databases for portable querying

PRAGMA journal_mode=WAL;
PRAGMA foreign_keys=ON;

-- Tags (normalized lookup table)
CREATE TABLE IF NOT EXISTS tags (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,  -- lowercase, hyphenated (e.g., 'machine-learning')
    canonical_name TEXT,        -- resolved canonical name from tag_canon.json
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_tags_name ON tags(name);

-- Achievements
CREATE TABLE IF NOT EXISTS achievements (
    id TEXT PRIMARY KEY,  -- UUID
    notion_page_id TEXT UNIQUE,
    title TEXT NOT NULL,
    situation TEXT,
    task TEXT,
    action TEXT NOT NULL,
    result TEXT NOT NULL,
    category TEXT NOT NULL CHECK (category IN ('technical', 'leadership', 'communication', 'process', 'research')),
    impact_score INTEGER NOT NULL CHECK (impact_score BETWEEN 1 AND 10),
    date_start TEXT,  -- ISO 8601 date
    date_end TEXT,    -- ISO 8601 date, NULL if ongoing
    company TEXT,
    role TEXT,
    bullet_variants TEXT,     -- JSON array
    evidence_links TEXT,      -- JSON array
    created_at TEXT DEFAULT (datetime('now')),
    updated_at TEXT DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_achievements_company ON achievements(company);
CREATE INDEX IF NOT EXISTS idx_achievements_category ON achievements(category);
CREATE INDEX IF NOT EXISTS idx_achievements_impact ON achievements(impact_score);

-- Achievement-Tag junction table
CREATE TABLE IF NOT EXISTS achievement_tags (
    achievement_id TEXT NOT NULL REFERENCES achievements(id) ON DELETE CASCADE,
    tag_id INTEGER NOT NULL REFERENCES tags(id) ON DELETE CASCADE,
    PRIMARY KEY (achievement_id, tag_id)
);

-- Job Tracking
CREATE TABLE IF NOT EXISTS job_tracking (
    id TEXT PRIMARY KEY,  -- UUID
    notion_page_id TEXT UNIQUE,
    company TEXT NOT NULL,
    title TEXT NOT NULL,
    location TEXT,
    url TEXT NOT NULL,
    description TEXT,
    requirements TEXT,              -- JSON array
    preferred_qualifications TEXT,  -- JSON array
    salary_min REAL,
    salary_max REAL,
    salary_currency TEXT DEFAULT 'USD',
    status TEXT NOT NULL DEFAULT 'bookmarked'
        CHECK (status IN ('bookmarked', 'preparing', 'applied', 'interviewing', 'offer', 'accepted', 'rejected', 'withdrawn')),
    posted_date TEXT,
    deadline TEXT,
    applied_date TEXT,
    resume_variant_id TEXT REFERENCES resume_versions(id),
    cover_letter_path TEXT,
    referral_contact_id TEXT,  -- References CRM contacts (Phase 3)
    narrative_angle TEXT,
    notes TEXT,
    follow_up_dates TEXT,  -- JSON array
    created_at TEXT DEFAULT (datetime('now')),
    updated_at TEXT DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_jobs_status ON job_tracking(status);
CREATE INDEX IF NOT EXISTS idx_jobs_company_id ON job_tracking(company_id);

-- Job-Tag junction table
CREATE TABLE IF NOT EXISTS job_tags (
    job_id TEXT NOT NULL REFERENCES job_tracking(id) ON DELETE CASCADE,
    tag_id INTEGER NOT NULL REFERENCES tags(id) ON DELETE CASCADE,
    PRIMARY KEY (job_id, tag_id)
);

-- Resume Versions
CREATE TABLE IF NOT EXISTS resume_versions (
    id TEXT PRIMARY KEY,  -- UUID
    notion_page_id TEXT UNIQUE,
    name TEXT NOT NULL,
    persona TEXT NOT NULL,
    target_job_id TEXT REFERENCES job_tracking(id),
    header_json TEXT,       -- JSON object
    experience_json TEXT,   -- JSON array
    education_json TEXT,    -- JSON array
    skills_json TEXT,       -- JSON object
    certifications_json TEXT,  -- JSON array
    projects_json TEXT,     -- JSON array
    metadata_json TEXT,     -- JSON object
    output_dir TEXT,        -- Path to resume_variants/<name>/
    created_at TEXT DEFAULT (datetime('now'))
);

-- CRM Contacts (Phase 3 stub)
CREATE TABLE IF NOT EXISTS crm_contacts (
    id TEXT PRIMARY KEY,  -- UUID
    notion_page_id TEXT UNIQUE,
    name TEXT NOT NULL,
    company_id TEXT REFERENCES companies(id),
    role TEXT,
    email TEXT,
    linkedin_url TEXT,
    relationship_type TEXT CHECK (relationship_type IN ('recruiter', 'hiring_manager', 'peer', 'mentor', 'referral')),
    interaction_log TEXT,   -- JSON array
    follow_up_date TEXT,
    notes TEXT,
    created_at TEXT DEFAULT (datetime('now')),
    updated_at TEXT DEFAULT (datetime('now'))
);

-- CRM-Job junction table (Phase 3)
CREATE TABLE IF NOT EXISTS crm_job_links (
    contact_id TEXT NOT NULL REFERENCES crm_contacts(id) ON DELETE CASCADE,
    job_id TEXT NOT NULL REFERENCES job_tracking(id) ON DELETE CASCADE,
    PRIMARY KEY (contact_id, job_id)
);

-- Personas (role-specific filtering lenses; source of truth is data/personas/*.json)
CREATE TABLE IF NOT EXISTS personas (
    name TEXT PRIMARY KEY,  -- e.g. "default", "ml-engineer"
    display_name TEXT NOT NULL,
    description TEXT,
    header_json TEXT,       -- JSON object: name, title, email, phone, location, links, summary
    education_json TEXT,    -- JSON array
    priority_tags TEXT,     -- JSON array
    tag_weights TEXT,       -- JSON object
    min_impact_score INTEGER DEFAULT 5,
    max_achievements INTEGER DEFAULT 15,
    updated_at TEXT
);

-- Sync metadata (track last sync times)
CREATE TABLE IF NOT EXISTS sync_metadata (
    table_name TEXT PRIMARY KEY,
    last_sync_at TEXT,
    record_count INTEGER,
    checksum TEXT
);
ksum TEXT
);
ription TEXT,
    header_json TEXT,       -- JSON object: name, title, email, phone, location, links, summary
    education_json TEXT,    -- JSON array
    priority_tags TEXT,     -- JSON array
    tag_weights TEXT,       -- JSON object
    min_impact_score INTEGER DEFAULT 5,
    max_achievements INTEGER DEFAULT 15,
    updated_at TEXT
);

-- Sync metadata (track last sync times)
CREATE TABLE IF NOT EXISTS sync_metadata (
    table_name TEXT PRIMARY KEY,
    last_sync_at TEXT,
    record_count INTEGER,
    checksum TEXT
);
