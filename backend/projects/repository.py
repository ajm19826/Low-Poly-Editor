import json
import uuid
from datetime import datetime, timezone
from backend.storage.database import connection


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def create_project(title: str, description: str = '', prompt: str = '') -> dict:
    project_id = str(uuid.uuid4())
    now = utc_now()
    with connection() as db:
        db.execute(
            'INSERT INTO projects (id,title,description,prompt,status,data,created_at,updated_at) VALUES (?,?,?,?,?,?,?,?)',
            (project_id, title, description, prompt, 'draft', '{}', now, now),
        )
        db.commit()
    return get_project(project_id)


def get_project(project_id: str) -> dict:
    with connection() as db:
        row = db.execute('SELECT * FROM projects WHERE id=?', (project_id,)).fetchone()
    if row is None:
        return {}
    result = dict(row)
    result['data'] = json.loads(result['data'])
    return result


def list_projects() -> list[dict]:
    with connection() as db:
        rows = db.execute('SELECT * FROM projects ORDER BY updated_at DESC').fetchall()
    projects = []
    for row in rows:
        item = dict(row)
        item['data'] = json.loads(item['data'])
        projects.append(item)
    return projects


def update_project(project_id: str, **changes) -> dict:
    allowed = {'title', 'description', 'prompt', 'status', 'data'}
    clean = {key: value for key, value in changes.items() if key in allowed}
    if 'data' in clean:
        clean['data'] = json.dumps(clean['data'])
    if not clean:
        return get_project(project_id)
    clean['updated_at'] = utc_now()
    assignments = ', '.join(f'{key}=?' for key in clean)
    values = list(clean.values()) + [project_id]
    with connection() as db:
        db.execute(f'UPDATE projects SET {assignments} WHERE id=?', values)
        db.commit()
    return get_project(project_id)
