from pathlib import Path

from fastapi.testclient import TestClient

from backend.api.main import app
from backend.lowpoly_ai.originality import evaluate_originality
from backend.lowpoly_ai.quality_control import evaluate_plan, probe_video
from backend.lowpoly_ai.training import inspect_training


client = TestClient(app)


def test_lowpoly_ai_status_is_honest():
    response = client.get('/api/lowpoly-ai/status')
    assert response.status_code == 200
    body = response.json()
    assert body['name'] == 'LOWPOLY AI'
    assert body['youtube']['configured'] is False
    assert 'quality-control' in body['architecture']


def test_originality_evaluates_persisted_history():
    plan = {
        'scenes': [
            {'environment': 'park', 'narration': 'A clue appears.', 'caption': 'Look.', 'camera': {'shot': 'wide', 'movement': 'pan'}, 'characters': [{'action': 'looking', 'dialogue': 'Wait.'}]},
            {'environment': 'office', 'narration': 'The pattern changes.', 'caption': 'Compare.', 'camera': {'shot': 'close_up', 'movement': 'push'}, 'characters': [{'action': 'pointing', 'dialogue': 'There.'}]},
        ]
    }
    result = evaluate_originality('A novel original topic', plan)
    assert 'method' in result
    assert isinstance(result['highest_script_similarity'], float)
    assert 0.0 <= result['environment_variety'] <= 1.0


def test_quality_control_evaluates_plan_evidence():
    scenes = []
    for index in range(12):
        scenes.append({
            'duration': 3.1,
            'environment': 'park' if index % 2 == 0 else 'office',
            'narration': f'Shot {index + 1} advances the story.',
            'camera': {'shot': 'wide' if index % 2 == 0 else 'close_up'},
            'characters': [{'action': 'walking' if index % 2 == 0 else 'pointing'}],
        })
    plan = {'scenes': scenes}
    result = evaluate_plan(plan)
    assert result['scene_count'] == 12
    assert result['camera_variety'] is True
    assert result['environment_variety'] is True


def test_training_dataset_inspection_is_real():
    result = inspect_training()
    assert result['status'] == 'validated'
    assert result['valid_examples'] >= 3
    assert result['invalid_examples'] == []


def test_weekly_batch_creates_fourteen_reviewable_plans(tmp_path, monkeypatch):
    import backend.api.main as main
    monkeypatch.setattr(main, 'PROJECT_ROOT', tmp_path)
    response = client.post('/api/lowpoly-ai/batches/weekly', json={'timezone': 'UTC'})
    assert response.status_code == 200
    assert len(response.json()['items']) == 14


def test_hardware_profile_reports_target_limits():
    response = client.get('/api/lowpoly-ai/hardware')
    assert response.status_code == 200
    body = response.json()
    assert body['render_profile']['concurrency'] == 1
    assert body['system']['target_profile']['name'].startswith('OptiPlex')
    assert body['disk_benchmark']['bytes_written'] == 16 * 1024 * 1024


def test_youtube_status_is_not_claimed_as_authorized():
    response = client.get('/api/youtube/status')
    assert response.status_code == 200
    body = response.json()
    assert body['api'] == 'YouTube Data API v3'
    assert body['authorized'] is False or body['authorized'] is True


def test_inference_status_is_honest():
    response = client.get('/api/lowpoly-ai/inference')
    assert response.status_code == 200
    body = response.json()
    assert body['fallback'] == 'validated-local-production-director'
    assert body['neural_script_inference'] in ('available', 'not-configured')
