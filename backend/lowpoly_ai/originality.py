import json
import re
from pathlib import Path

from backend.storage.database import connection


def _tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def _jaccard(left: set[str], right: set[str]) -> float:
    if not left or not right:
        return 0.0
    return len(left & right) / len(left | right)


def evaluate_originality(topic: str, plan: dict) -> dict:
    script_parts = [topic]
    storyboard_parts = []
    for scene in plan.get('scenes', []):
        script_parts.append(str(scene.get('narration', '')))
        script_parts.append(str(scene.get('caption', '')))
        storyboard_parts.append(str(scene.get('environment', '')))
        storyboard_parts.append(str(scene.get('camera', {}).get('shot', '')))
        storyboard_parts.append(str(scene.get('camera', {}).get('movement', '')))
        for character in scene.get('characters', []):
            script_parts.append(str(character.get('dialogue', '')))
            storyboard_parts.append(str(character.get('action', '')))

    script_text = ' '.join(script_parts)
    storyboard_text = ' '.join(storyboard_parts)
    script_tokens = _tokens(script_text)
    storyboard_tokens = _tokens(storyboard_text)
    highest_script = 0.0
    highest_storyboard = 0.0
    compared = 0

    with connection() as db:
        rows = db.execute(
            'SELECT script_text, storyboard_text FROM production_history ORDER BY created_at DESC LIMIT 100'
        ).fetchall()
    for row in rows:
        compared += 1
        highest_script = max(highest_script, _jaccard(script_tokens, _tokens(row['script_text'])))
        highest_storyboard = max(highest_storyboard, _jaccard(storyboard_tokens, _tokens(row['storyboard_text'])))

    environments = [scene.get('environment', '') for scene in plan.get('scenes', [])]
    cameras = [scene.get('camera', {}).get('shot', '') for scene in plan.get('scenes', [])]
    scene_distinctiveness = len(set(environments)) / max(1, len(environments))
    camera_distinctiveness = len(set(cameras)) / max(1, len(cameras))
    variation_score = round((scene_distinctiveness + camera_distinctiveness) / 2.0, 3)
    excessive_similarity = highest_script >= 0.72 or (highest_script >= 0.58 and highest_storyboard >= 0.75)

    return {
        'compared_productions': compared,
        'highest_script_similarity': round(highest_script, 3),
        'highest_storyboard_similarity': round(highest_storyboard, 3),
        'environment_variety': round(scene_distinctiveness, 3),
        'camera_variety': round(camera_distinctiveness, 3),
        'variation_score': variation_score,
        'excessive_similarity': excessive_similarity,
        'method': 'token-jaccard-over-persisted-production-history',
    }


def record_production(project: dict) -> dict:
    plan = project.get('data', {})
    topic = project.get('prompt', project.get('title', ''))
    script_parts = [str(plan.get('title', ''))]
    storyboard_parts = []
    for scene in plan.get('scenes', []):
        script_parts.extend([str(scene.get('narration', '')), str(scene.get('caption', ''))])
        storyboard_parts.append(str(scene.get('environment', '')))
        storyboard_parts.append(str(scene.get('camera', {}).get('shot', '')))
        storyboard_parts.append(str(scene.get('camera', {}).get('movement', '')))
        for character in scene.get('characters', []):
            script_parts.append(str(character.get('dialogue', '')))
            storyboard_parts.append(str(character.get('action', '')))

    evaluation = evaluate_originality(topic, plan)
    import uuid
    from datetime import datetime, timezone
    history_id = str(uuid.uuid4())
    with connection() as db:
        db.execute(
            'INSERT INTO production_history (id,project_id,topic,script_text,storyboard_text,evaluation,output_path,created_at) VALUES (?,?,?,?,?,?,?,?)',
            (history_id, project['id'], topic, ' '.join(script_parts), ' '.join(storyboard_parts), json.dumps(evaluation), '', datetime.now(timezone.utc).isoformat()),
        )
        db.commit()
    return {'history_id': history_id, 'evaluation': evaluation}
