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
        connection.execute('''CREATE TABLE IF NOT EXISTS production_history (
            id TEXT PRIMARY KEY,
            project_id TEXT NOT NULL,
            topic TEXT NOT NULL,
            script_text TEXT NOT NULL,
            storyboard_text TEXT NOT NULL,
            evaluation TEXT NOT NULL DEFAULT '{}',
            output_path TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL
        )''')
        connection.execute('''CREATE TABLE IF NOT EXISTS test_cycles (
            id TEXT PRIMARY KEY,
            objective TEXT NOT NULL,
            status TEXT NOT NULL,
            result TEXT NOT NULL DEFAULT '{}',
            created_at TEXT NOT NULL
        )''')
        connection.execute('''CREATE TABLE IF NOT EXISTS production_batches (
            id TEXT PRIMARY KEY,
            status TEXT NOT NULL,
            data TEXT NOT NULL DEFAULT '{}',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )''')
        connection.execute('''CREATE TABLE IF NOT EXISTS production_jobs (
            id TEXT PRIMARY KEY,
            batch_id TEXT NOT NULL,
            project_id TEXT NOT NULL,
            topic TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'queued',
            stage TEXT NOT NULL DEFAULT 'queued',
            progress INTEGER NOT NULL DEFAULT 0,
            attempts INTEGER NOT NULL DEFAULT 0,
            result TEXT NOT NULL DEFAULT '{}',
            error TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )''')
        connection.execute('''CREATE TABLE IF NOT EXISTS publishing_schedule (
            id TEXT PRIMARY KEY,
            batch_id TEXT NOT NULL,
            project_id TEXT NOT NULL,
            local_datetime TEXT NOT NULL,
            timezone TEXT NOT NULL,
            approval_required INTEGER NOT NULL DEFAULT 1,
            approved INTEGER NOT NULL DEFAULT 0,
            status TEXT NOT NULL DEFAULT 'planned',
            youtube_video_id TEXT NOT NULL DEFAULT '',
            upload_error TEXT NOT NULL DEFAULT '',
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
