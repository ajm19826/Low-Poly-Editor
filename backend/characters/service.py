import sqlite3
from backend.storage.database import connection


def initialize_characters_table():
    with connection() as db:
        db.execute('''CREATE TABLE IF NOT EXISTS characters (
            id TEXT PRIMARY KEY,
            project_id TEXT NOT NULL,
            name TEXT NOT NULL,
            description TEXT NOT NULL DEFAULT '',
            personality TEXT NOT NULL DEFAULT '',
            appearance TEXT NOT NULL DEFAULT '{}',
            voice TEXT NOT NULL DEFAULT '{}',
            model_reference TEXT NOT NULL DEFAULT '',
            updated_at TEXT NOT NULL,
            FOREIGN KEY(project_id) REFERENCES projects(id)
        )''')


def list_characters(project_id: str) -> list[dict]:
    initialize_characters_table()
    with connection() as db:
        rows = db.execute('SELECT * FROM characters WHERE project_id=?', (project_id,)).fetchall()
    return [dict(row) for row in rows]
