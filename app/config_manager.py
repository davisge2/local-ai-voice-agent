import sqlite3
from pathlib import Path
from datetime import datetime
from .util_paths import data_dir

DB_PATH = data_dir() / "agent.sqlite"

class ConfigDB:
    def __init__(self):
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(DB_PATH) as con:
            cur = con.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS config(
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                )""")
            cur.execute("""
                CREATE TABLE IF NOT EXISTS conversations(
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ts TEXT NOT NULL,
                    caller TEXT,
                    transcript TEXT,
                    response TEXT,
                    appt INTEGER DEFAULT 0,
                    emailed INTEGER DEFAULT 0
                )""")
            con.commit()

    def get(self, key: str, default: str = "") -> str:
        with sqlite3.connect(DB_PATH) as con:
            cur = con.cursor()
            cur.execute("SELECT value FROM config WHERE key=?", (key,))
            row = cur.fetchone()
            return row[0] if row else default

    def set(self, key: str, value: str) -> None:
        with sqlite3.connect(DB_PATH) as con:
            cur = con.cursor()
            cur.execute("INSERT OR REPLACE INTO config(key, value) VALUES(?,?)", (key, value))
            con.commit()

    def save_convo(self, caller: str, transcript: str, response: str,
                   appt: int=0, emailed: int=0):
        with sqlite3.connect(DB_PATH) as con:
            cur = con.cursor()
            cur.execute("""INSERT INTO conversations(ts, caller, transcript, response, appt, emailed)
                           VALUES(?,?,?,?,?,?)""",
                        (datetime.utcnow().isoformat(), caller, transcript, response, appt, emailed))
            con.commit()

    def list_convos_today(self):
        with sqlite3.connect(DB_PATH) as con:
            cur = con.cursor()
            cur.execute("""SELECT ts, caller, transcript, response, appt, emailed
                           FROM conversations
                           WHERE date(ts) = date('now')
                           ORDER BY ts DESC""")
            return cur.fetchall()