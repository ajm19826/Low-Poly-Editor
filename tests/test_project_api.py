from fastapi.testclient import TestClient
from backend.api.main import app

client = TestClient(app)


def test_health_is_local():
    response = client.get('/api/health')
    assert response.status_code == 200
    assert response.json()['status'] == 'ok'


def test_project_creation_loading_and_update(tmp_path, monkeypatch):
    import backend.storage.database as database
    database.DB_PATH = tmp_path / 'test.sqlite3'

    created = client.post('/api/projects', json={'title': 'Test Story', 'description': 'A local test project', 'prompt': 'A funny school adventure'})
    assert created.status_code == 201
    project = created.json()

    loaded = client.get(f"/api/projects/{project['id']}")
    assert loaded.status_code == 200
    assert loaded.json()['title'] == 'Test Story'

    updated = client.patch(f"/api/projects/{project['id']}", json={'status': 'rendering', 'data': {'scene_count': 3}})
    assert updated.status_code == 200
    assert updated.json()['status'] == 'rendering'
    assert updated.json()['data']['scene_count'] == 3


def test_limited_director_creates_valid_scene_plan(tmp_path):
    import backend.storage.database as database
    database.DB_PATH = tmp_path / 'director.sqlite3'

    created = client.post('/api/projects', json={'title': 'Accidental President', 'prompt': 'A teenager accidentally becomes school president'}).json()
    generated = client.post(f"/api/projects/{created['id']}/generate")

    assert generated.status_code == 200
    plan = generated.json()['data']
    assert plan['mode'] == 'limited_local'
    assert len(plan['characters']) >= 3
    assert len(plan['scenes']) == 12
    assert all(scene['duration'] > 0 for scene in plan['scenes'])
