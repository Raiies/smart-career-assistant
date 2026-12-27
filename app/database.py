import csv
import json
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIELDS = ["title", "company", "description", "skills", "min_years", "education_level"]


@contextmanager
def connect():
    conn = sqlite3.connect(os.getenv("SCA_DB", ROOT / "career.db"))
    conn.row_factory = sqlite3.Row
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def init():
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS jobs(id INTEGER PRIMARY KEY, title TEXT, company TEXT,
                      description TEXT, skills TEXT, min_years REAL, education_level INTEGER)""")
        db.execute("""CREATE TABLE IF NOT EXISTS candidates(id INTEGER PRIMARY KEY, profile TEXT,
                      learned TEXT DEFAULT '[]', created TEXT DEFAULT CURRENT_TIMESTAMP)""")
        empty = db.execute("SELECT COUNT(*) FROM jobs").fetchone()[0] == 0
    if empty:
        with open(ROOT / "data" / "jobs.csv", newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                add_job(row)


def add_job(job: dict) -> int:
    with connect() as db:
        return db.execute(f"INSERT INTO jobs({','.join(FIELDS)}) VALUES(?,?,?,?,?,?)",
                          [job[k] for k in FIELDS]).lastrowid


def list_jobs() -> list[dict]:
    with connect() as db:
        return [dict(r) for r in db.execute("SELECT * FROM jobs ORDER BY id")]


def save_candidate(profile: dict) -> int:
    with connect() as db:
        return db.execute("INSERT INTO candidates(profile) VALUES(?)", [json.dumps(profile)]).lastrowid


def get_candidate(cid: int) -> tuple[dict, list[str]] | None:
    with connect() as db:
        row = db.execute("SELECT profile, learned FROM candidates WHERE id=?", [cid]).fetchone()
    return (json.loads(row["profile"]), json.loads(row["learned"])) if row else None


def set_learned(cid: int, learned: list[str]):
    with connect() as db:
        db.execute("UPDATE candidates SET learned=? WHERE id=?", [json.dumps(learned), cid])


def delete_candidate(cid: int):
    with connect() as db:
        db.execute("DELETE FROM candidates WHERE id=?", [cid])
