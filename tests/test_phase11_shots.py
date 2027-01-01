from backend.director.shot_timeline import validate_shot_timeline, normalize_shot_timeline


def test_shot_timeline_rejects_invalid_duration():
    plan = {'scenes': [{'scene_id': 'bad', 'duration': 6.0}]}
    result = validate_shot_timeline(plan)
    assert result['valid'] is False
    assert result['violations'][0]['scene_id'] == 'bad'


def test_shot_timeline_normalizes_to_fast_standard_format():
    plan = {
        'title': 'Test',
        'topic': 'A new story',
        'scenes': [{
            'scene_id': 'source',
            'duration': 8.0,
            'environment': 'park',
            'narration': 'The action changes.',
            'camera': {'shot': 'wide', 'movement': 'tracking'},
            'characters': [{'character_id': 'hero', 'action': 'running', 'expression': 'determined'}],
        }],
    }
    normalized = normalize_shot_timeline(plan, 38.0)
    result = validate_shot_timeline(normalized)
    assert result['valid'] is True
    assert 9 <= result['shot_count'] <= 14
    assert all(2.1 <= float(scene['duration']) <= 4.3 for scene in normalized['scenes'])


def test_topic_specific_narrator_beats_are_not_generic():
    from backend.ai.limited_director import generate_limited_plan
    dog = generate_limited_plan('Why a neighborhood dog became a professional delivery runner', 'Delivery Dog')
    bus = generate_limited_plan('What happened when a city bus started collecting lost umbrellas', 'Umbrella Bus')
    dog_text = ' '.join(scene['narration'] for scene in dog['scenes']).lower()
    bus_text = ' '.join(scene['narration'] for scene in bus['scenes']).lower()
    assert 'skateboard' in dog_text
    assert 'grocery cart' in dog_text
    assert 'umbrella' in bus_text
    assert 'driver' in bus_text
    assert all(not scene['characters'][0]['dialogue'] for scene in dog['scenes'])
