import sqlite3
import sys
from contextlib import contextmanager
from pathlib import Path

if getattr(sys, 'frozen', False):
    DB_PATH = Path(sys.executable).resolve().parent / 'data' / 'lowpoly_editor.sqlite3'
else:
    DB_PATH = Path(__file__).resolve().parents[2] / 'data' / 'lowpoly_editor.sqlite3'


def initialize_database() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute('''CREATE TABLE IF NOT EXISTS projects (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            description TEXT NOT NULL DEFAULT '',
            prompt TEXT NOT NULL DEFAULT '',
            status TEXT NOT NULL DEFAULT 'draft',
            data TEXT NOT NULL DEFAULT '{}',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )''')


@contextmanager
def connection():
    initialize_database()
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    try:
        yield db
    finally:
        db.close()
