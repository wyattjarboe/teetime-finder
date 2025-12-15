import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("teetimes.db")

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_conn() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            town TEXT NOT NULL,
            booking_url TEXT
        );

        CREATE TABLE IF NOT EXISTS tee_times (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_id INTEGER NOT NULL,
            date TEXT NOT NULL,         -- YYYY-MM-DD
            time TEXT NOT NULL,         -- HH:MM (24h)
            players INTEGER NOT NULL,
            status TEXT NOT NULL,       -- 'open' or 'taken'
            notes TEXT,
            FOREIGN KEY(course_id) REFERENCES courses(id)
        );
        """)
        