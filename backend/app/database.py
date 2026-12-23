"""SQLite connection and schema initialization."""
import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Any, Iterator

from .config import DB_PATH

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    full_name TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'Investigating Officer',
    badge_id TEXT NOT NULL,
    station TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS complaints (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    case_id TEXT UNIQUE NOT NULL,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    language TEXT NOT NULL DEFAULT 'English',
    complainant_name TEXT NOT NULL,
    complainant_phone TEXT DEFAULT '',
    complainant_email TEXT DEFAULT '',
    district TEXT DEFAULT 'Chennai',
    category TEXT DEFAULT 'Other Cybercrime',
    amount_loss REAL DEFAULT 0,
    entities_json TEXT NOT NULL DEFAULT '{}',
    evidence_json TEXT NOT NULL DEFAULT '[]',
    status TEXT NOT NULL DEFAULT 'Registered',
    risk_level TEXT NOT NULL DEFAULT 'Pending',
    risk_score INTEGER NOT NULL DEFAULT 0,
    ai_summary TEXT DEFAULT '',
    ai_analysis_json TEXT NOT NULL DEFAULT '{}',
    agent_trace_json TEXT NOT NULL DEFAULT '[]',
    linked_cases_json TEXT NOT NULL DEFAULT '[]',
    cluster_id TEXT DEFAULT '',
    assigned_officer TEXT DEFAULT 'Inspector K. Arun Kumar',
    review_notes TEXT DEFAULT '',
    reviewed_by TEXT DEFAULT '',
    reviewed_at TEXT DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    txn_ref TEXT UNIQUE NOT NULL,
    from_account TEXT NOT NULL,
    to_account TEXT NOT NULL,
    amount REAL NOT NULL,
    channel TEXT NOT NULL DEFAULT 'UPI',
    timestamp TEXT NOT NULL,
    complaint_id INTEGER REFERENCES complaints(id) ON DELETE SET NULL,
    flagged INTEGER NOT NULL DEFAULT 1,
    flag_reason TEXT DEFAULT '',
    risk_level TEXT DEFAULT 'High'
);

CREATE TABLE IF NOT EXISTS alerts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    complaint_id INTEGER REFERENCES complaints(id) ON DELETE CASCADE,
    case_id TEXT NOT NULL,
    severity TEXT NOT NULL,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    category TEXT NOT NULL DEFAULT 'Risk Alert',
    status TEXT NOT NULL DEFAULT 'Open',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    report_no TEXT UNIQUE NOT NULL,
    complaint_id INTEGER REFERENCES complaints(id) ON DELETE CASCADE,
    case_id TEXT NOT NULL,
    generated_by TEXT NOT NULL,
    summary TEXT DEFAULT '',
    generated_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_complaints_status ON complaints(status);
CREATE INDEX IF NOT EXISTS idx_complaints_risk ON complaints(risk_level);
CREATE INDEX IF NOT EXISTS idx_alerts_severity ON alerts(severity);
CREATE INDEX IF NOT EXISTS idx_transactions_complaint ON transactions(complaint_id);
"""


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def dumps(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False)


def loads(value: str | None, default: Any):
    if not value:
        return default
    try:
        return json.loads(value)
    except (ValueError, TypeError):
        return default


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def db() -> Iterator[sqlite3.Connection]:
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    with db() as conn:
        conn.executescript(SCHEMA)
