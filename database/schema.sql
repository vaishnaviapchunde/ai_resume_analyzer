-- ============================================================
-- AI Resume Analyzer — Database Schema (SQLite / PostgreSQL)
-- ============================================================

-- Users table (optional auth)
CREATE TABLE IF NOT EXISTS users (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    username     VARCHAR(80)  UNIQUE NOT NULL,
    email        VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(256) NOT NULL,
    created_at   DATETIME DEFAULT CURRENT_TIMESTAMP,
    is_active    BOOLEAN  DEFAULT 1
);

-- Analysis history — core table
CREATE TABLE IF NOT EXISTS analysis_history (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id          INTEGER REFERENCES users(id) ON DELETE CASCADE,
    resume_filename  VARCHAR(255) NOT NULL,
    job_title        VARCHAR(200),
    job_description  TEXT NOT NULL,
    resume_text      TEXT NOT NULL,
    ats_score        REAL NOT NULL,
    matched_skills   TEXT,          -- JSON array
    missing_skills   TEXT,          -- JSON array
    all_resume_skills TEXT,         -- JSON array
    suggestions      TEXT,          -- JSON array
    courses          TEXT,          -- JSON array
    created_at       DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Skill master database
CREATE TABLE IF NOT EXISTS skill_database (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    skill_name  VARCHAR(100) UNIQUE NOT NULL,
    category    VARCHAR(50),
    aliases     TEXT                -- comma-separated
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_history_user   ON analysis_history(user_id);
CREATE INDEX IF NOT EXISTS idx_history_date   ON analysis_history(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_skill_category ON skill_database(category);
