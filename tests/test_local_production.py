from pathlib import Path
from fastapi.testclient import TestClient
from backend.api.main import app
from backend.ai.production_director import repair_json, validate_plan
from backend.audio.music import generate_music, generate_sfx
from backend.director.timeline import build_timeline

client = TestClient(app)
ROOT = Path(__file__).resolve().parents[1]


def test_local_director_returns_honest_result_without_ollama():
    response = client.post('/api/ai/local-director', json={'prompt': 'A funny school story', 'title': 'School Test', 'model': 'llama3.2:1b'})
    assert response.status_code == 200
    assert 'mode' in response.json()


def test_scene_json_repair_and_validation():
    data = repair_json('{"characters":[{"character_id":"hero","name":"Hero"}],"scenes":[{"scene_id":"scene_001","duration":3,"environment":"street","characters":[],"camera":{"shot":"medium","movement":"static"}}]}')
    validated = validate_plan(data)
    assert validated['scenes'][0]['scene_id'] == 'scene_001'


def test_procedural_music_and_sfx_are_real_wav_files(tmp_path):
    music = generate_music(tmp_path / 'music.wav', 1.0, 'energetic')
    sfx = generate_sfx(tmp_path / 'whoosh.wav', 'whoosh', 0.2)
    assert Path(music['path']).stat().st_size > 1000
    assert Path(sfx['path']).stat().st_size > 100


def test_ten_voice_catalog_is_declared_and_neural_models_exist():
    response = client.get('/api/voices')
    assert response.status_code == 200
    body = response.json()
    assert len(body['voices']) == 10
    neural_files = list((ROOT / 'models' / 'tts').glob('*.onnx'))
    assert len(neural_files) >= 3


def test_automatic_edit_timeline_is_built():
    plan = {'music_mood':'energetic','scenes':[{'scene_id':'scene_001','duration':4,'camera':{'shot':'close_up','movement':'quick_push'},'characters':[{'character_id':'hero','action':'talking','expression':'happy','dialogue':'Hello'}],'sound_effects':['whoosh'],'transition':'cut'}]}
    timeline = build_timeline(plan)
    assert timeline['fps'] == 30
    assert timeline['shots'][0]['shot'] == 'close_up'
    assert timeline['actions'][0]['dialogue'] == 'Hello'
    assert timeline['sfx'][0]['kind'] == 'whoosh'
