from backend.ai.limited_director import generate_limited_plan
from backend.director.shot_timeline import validate_shot_timeline


def test_museum_key_and_observatory_stories_are_distinct():
    museum = generate_limited_plan(
        'Why a lost museum key kept changing rooms',
        'Museum Key',
    )
    observatory = generate_limited_plan(
        'A backyard observatory opened onto the wrong night',
        'Wrong Night',
    )
    museum_text = ' '.join(scene['narration'] for scene in museum['scenes']).lower()
    observatory_text = ' '.join(scene['narration'] for scene in observatory['scenes']).lower()
    assert 'dinosaur' in museum_text
    assert 'telescope' in observatory_text
    assert museum_text != observatory_text
    assert all(not scene['characters'][0]['dialogue'] for scene in museum['scenes'])
    assert all(not scene['characters'][0]['dialogue'] for scene in observatory['scenes'])


def test_phase12_shots_remain_2_1_to_4_3_seconds():
    plan = generate_limited_plan(
        'Why a lost museum key kept changing rooms',
        'Museum Key',
    )
    result = validate_shot_timeline(plan)
    assert result['valid'] is True


def test_phase12_render_records_timing_and_memory_metadata():
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    worker = (root / 'backend' / 'rendering' / 'worker.py').read_text(encoding='utf-8')
    hardware = (root / 'backend' / 'lowpoly_ai' / 'hardware.py').read_text(encoding='utf-8')
    assert "stage_times['total_seconds']" in worker
    assert "threejs_frames_seconds" in worker
    assert "process_memory_profile" in worker
    assert "peak_working_set_bytes" in hardware
