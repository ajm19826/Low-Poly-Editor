import hashlib


MIN_SHOT_SECONDS = 2.1
MAX_SHOT_SECONDS = 4.3


def validate_shot_timeline(plan: dict) -> dict:
    scenes = plan.get('scenes', [])
    violations = []
    for scene in scenes:
        duration = float(scene.get('duration', 0))
        if duration < MIN_SHOT_SECONDS or duration > MAX_SHOT_SECONDS:
            violations.append({
                'scene_id': scene.get('scene_id'),
                'duration': duration,
                'reason': 'shot duration must be between 2.1 and 4.3 seconds',
            })
    total = sum(float(scene.get('duration', 0)) for scene in scenes)
    return {
        'valid': not violations and 36.0 <= total <= 41.0,
        'shot_count': len(scenes),
        'duration': round(total, 2),
        'minimum_duration': MIN_SHOT_SECONDS,
        'maximum_duration': MAX_SHOT_SECONDS,
        'violations': violations,
    }


def split_narration_beats(narration: str, beat_count: int) -> list[str]:
    sentences = [part.strip() for part in narration.replace('?', '?|').replace('.', '.|').replace('!', '!|').split('|') if part.strip()]
    if not sentences:
        sentences = [narration.strip()]
    result = []
    for index in range(beat_count):
        if sentences:
            result.append(sentences[index % len(sentences)])
        else:
            result.append(narration)
    return result


def normalize_shot_timeline(plan: dict, target_seconds: float = 38.0) -> dict:
    target_seconds = max(36.0, min(41.0, float(target_seconds)))
    seed = int(hashlib.sha256((plan.get('topic', '') + plan.get('title', '')).encode()).hexdigest()[:8], 16)
    existing = plan.get('scenes', [])
    if len(existing) >= 9:
        expanded = existing
    else:
        expanded = existing

    shot_count = 12
    base = target_seconds / shot_count
    durations = []
    for index in range(shot_count):
        variation = ((seed + index * 7) % 5 - 2) * 0.08
        duration = round(max(MIN_SHOT_SECONDS, min(MAX_SHOT_SECONDS, base + variation)), 2)
        durations.append(duration)

    difference = round(target_seconds - sum(durations), 2)
    durations[-1] = round(durations[-1] + difference, 2)
    plan['scenes'] = expanded[:0]

    for index, duration in enumerate(durations):
        source = existing[index % max(1, len(existing))] if existing else {}
        source_characters = source.get('characters', [])
        character_id = source_characters[0].get('character_id', 'hero') if source_characters else 'hero'
        plan['scenes'].append({
            'scene_id': f'scene_{index + 1:03}',
            'duration': duration,
            'environment': source.get('environment', 'city_street'),
            'lighting': source.get('lighting', 'bright_daylight'),
            'camera': source.get('camera', {'shot': 'medium', 'movement': 'tracking'}),
            'characters': [{
                'character_id': character_id,
                'position': [(-1.2 if index % 2 == 0 else 1.2), 0.0, 2.0 + (index % 4) * 0.45],
                'rotation': [0.0, 3.14 if index % 2 == 0 else 0.0, 0.0],
                'action': source_characters[0].get('action', 'walking') if source_characters else 'walking',
                'expression': source_characters[0].get('expression', 'determined') if source_characters else 'determined',
                'dialogue': '',
            }],
            'sound_effects': source.get('sound_effects', ['whoosh' if index == 0 else 'footsteps']),
            'transition': 'hard_cut' if index % 3 else 'cut',
            'narration': source.get('narration', 'The next moment reveals the consequence.'),
            'caption': source.get('caption', ''),
            'props': source.get('props', []),
            'visual_metaphor': source.get('visual_metaphor', ''),
            'narrator_segment': True,
        })
    validation = validate_shot_timeline(plan)
    if not validation['valid']:
        raise RuntimeError('Generated shot timeline failed duration validation')
    plan['shot_timeline'] = validation
    return plan
