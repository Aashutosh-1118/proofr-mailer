import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "mailer.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS startups (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    domain TEXT,
    description TEXT,
    sector TEXT,
    stage TEXT,
    city TEXT,
    why_interesting TEXT,
    source_url TEXT
);

CREATE TABLE IF NOT EXISTS founders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    startup_id INTEGER NOT NULL REFERENCES startups(id),
    name TEXT NOT NULL,
    role TEXT,
    college TEXT,
    past_companies TEXT,
    interests TEXT,
    public_profile_url TEXT,
    email TEXT,
    email_status TEXT DEFAULT 'unverified'
);

CREATE TABLE IF NOT EXISTS outreach (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    founder_id INTEGER NOT NULL REFERENCES founders(id),
    subject TEXT,
    body TEXT,
    status TEXT DEFAULT 'drafted',
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);
"""


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    conn.executescript(SCHEMA)
    conn.commit()
    conn.close()
