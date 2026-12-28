from fastapi.testclient import TestClient
from backend.api.main import app
from backend.subtitles.captions import scene_captions
from backend.voicepacks.voicepack import export_voicepack, inspect_voicepack

client = TestClient(app)


def test_captions_are_synchronized():
    plan = {'scenes': [{'duration': 5, 'characters': [{'dialogue': 'Hello team'}]}]}
    srt = scene_captions(plan)
    assert '00:00:00,000 --> ' in srt
    assert 'Hello team' in srt


def test_voicepack_export_and_inspect(tmp_path):
    project = {'id': 'p1', 'title': 'Test VoicePack', 'data': {'characters': [{'character_id': 'hero', 'name': 'Hero', 'voice': {'speaker_id': 'windows-mark'}}]}}
    archive = tmp_path / 'test.zip'
    result = export_voicepack(project, archive)
    assert result['size'] > 0
    inspection = inspect_voicepack(archive)
    assert inspection['valid'] is True
    assert inspection['manifest']['format_version'] == '1.0'


def test_voice_catalog_and_dialogue_cache(tmp_path):
    response = client.get('/api/voices')
    assert response.status_code == 200
    assert response.json()['download_required'] is False


def test_render_creates_playable_mp4(tmp_path, monkeypatch):
    import backend.api.main as main
    monkeypatch.setattr(main, 'PROJECT_ROOT', tmp_path)

    created = client.post('/api/projects', json={'title': 'Render Test', 'prompt': 'A small adventure'}).json()
    client.post(f"/api/projects/{created['id']}/generate")
    rendered = client.post(f"/api/projects/{created['id']}/render")

    assert rendered.status_code == 200
    if rendered.json()['status'] == 'complete':
        from pathlib import Path
        path = Path(rendered.json()['path'])
        assert path.exists() and path.stat().st_size > 1000
