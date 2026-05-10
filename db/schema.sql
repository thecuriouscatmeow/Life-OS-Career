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
    -- role_id added via migrate_v2.py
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
    -- archetype_id added via migrate_v2.py
    -- narrative_id added via migrate_v2.py
);

CREATE INDEX IF NOT EXISTS idx_jobs_status ON job_tracking(status);
CREATE INDEX IF NOT EXISTS idx_jobs_company ON job_tracking(company);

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
    blob_url TEXT,          -- Vercel Blob URL (if uploaded)
    tracking_url TEXT,      -- Personalized portfolio tracking URL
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

-- Personas: role-specific filtering lenses, source of truth is data/personas/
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

-- Roles (work history, linked to companies)
CREATE TABLE IF NOT EXISTS roles (
    id TEXT PRIMARY KEY,  -- UUID
    company_id TEXT REFERENCES companies(id),
    title TEXT NOT NULL,
    seniority TEXT,
    start_date TEXT,      -- ISO 8601 date
    end_date TEXT,        -- ISO 8601 date, NULL if current role
    location TEXT,
    employment_type TEXT CHECK (employment_type IN ('full-time', 'part-time', 'contract', 'internship', 'freelance')),
    narrative_context TEXT,
    notion_page_id TEXT,
    created_at TEXT DEFAULT (datetime('now')),
    updated_at TEXT DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_roles_company ON roles(company_id);

-- Bullet Variants (structured resume bullets per achievement)
CREATE TABLE IF NOT EXISTS bullet_variants (
    id TEXT PRIMARY KEY,
    achievement_id TEXT NOT NULL REFERENCES achievements(id) ON DELETE CASCADE,
    text TEXT NOT NULL,           -- plain text, no LaTeX
    bold_spans TEXT,              -- JSON array of exact substrings to bold
    archetype_tags TEXT,          -- JSON array
    ats_keywords TEXT,            -- JSON array
    tone TEXT CHECK (tone IN ('technical', 'narrative', 'impact')),
    token_length INTEGER,
    notion_page_id TEXT,
    last_used_at TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_bv_achievement ON bullet_variants(achievement_id);

-- Archetypes (resume persona archetypes)
CREATE TABLE IF NOT EXISTS archetypes (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    description TEXT,
    priority_tags TEXT,     -- JSON array
    tag_weights TEXT,       -- JSON object
    skill_categories TEXT,  -- JSON array
    seed_variant_path TEXT,
    notion_page_id TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);

-- Narratives (resume narrative templates)
CREATE TABLE IF NOT EXISTS narratives (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    trigger_conditions TEXT,  -- JSON object
    narrative_text TEXT,
    ats_keyword_bank TEXT,    -- JSON array
    proof_point_ids TEXT,     -- JSON array of achievement_ids
    usage_count INTEGER DEFAULT 0,
    last_used TEXT,
    notion_page_id TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);

-- Benchmarks (pipeline quality tracking)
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
    passed INTEGER,  -- SQLite boolean (0/1)
    timestamp TEXT DEFAULT (datetime('now'))
);

-- Companies (research target companies)
CREATE TABLE IF NOT EXISTS companies (
    id TEXT PRIMARY KEY,  -- UUID
    notion_page_id TEXT UNIQUE,
    name TEXT NOT NULL UNIQUE,
    website TEXT,
    industry TEXT,
    size TEXT,  -- e.g., '10000+', '5000-10000'
    trust_score INTEGER,
    culture_score INTEGER,
    financial_score INTEGER,
    growth_score INTEGER,
    product_summary TEXT,  -- JSON array or text
    tech_stack TEXT,       -- JSON array
    clients TEXT,          -- JSON array
    risks TEXT,            -- JSON array
    opportunities TEXT,    -- JSON array
    positioning_notes TEXT,
    last_researched TEXT,  -- ISO 8601 timestamp
    created_at TEXT DEFAULT (datetime('now')),
    updated_at TEXT DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_companies_name ON companies(name);

-- Sync metadata (track last sync times)
CREATE TABLE IF NOT EXISTS sync_metadata (
    table_name TEXT PRIMARY KEY,
    last_sync_at TEXT,
    record_count INTEGER,
    checksum TEXT
);
