import json
import urllib.request
from pydantic import ValidationError

from backend.director.schemas import ScenePlan


SYSTEM_PROMPT = """You are a local video production director. Return only valid JSON with keys title, characters, scenes.
Characters are objects: character_id,name,description,voice_category,appearance.
Scenes are objects: scene_id,duration,environment,lighting,camera,characters,sound_effects,transition,narration,caption.
Camera: shot and movement. Character: character_id,position,rotation,action,expression,dialogue.
No executable code. Create a completely original coherent short with 9-14 individual shots, each 2.1-4.3 seconds. Use one consistent primary narrator. Characters should not normally have dialogue. Every shot must show a meaningful action. Avoid repeated structure and keep narration synchronized."""


def repair_json(text: str) -> dict:
    start = text.find('{')
    end = text.rfind('}')
    if start < 0 or end < start:
        raise ValueError('Response did not contain JSON')
    return json.loads(text[start:end + 1])


def validate_plan(data: dict) -> dict:
    if not isinstance(data.get('characters'), list) or not isinstance(data.get('scenes'), list):
        raise ValueError('Plan requires characters and scenes arrays')
    for index, scene in enumerate(data['scenes']):
        scene.setdefault('scene_id', f'scene_{index + 1:03}')
        ScenePlan.model_validate(scene)
    return data


def generate_local_plan(prompt: str, title: str, model: str = 'llama3.2:1b', base_url: str = 'http://127.0.0.1:11434') -> dict:
    try:
        from backend.lowpoly_ai.local_engine import _read_config
        config = _read_config()
        model = config.get('ollama_model', model)
    except Exception:
        pass
    request_prompt = SYSTEM_PROMPT + '\n\nProject title: ' + title + '\nPrompt: ' + prompt
    payload = json.dumps({'model': model, 'prompt': request_prompt, 'stream': False, 'format': 'json'}).encode()
    request = urllib.request.Request(base_url.rstrip('/') + '/api/generate', data=payload, headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            result = json.loads(response.read().decode())
    except Exception as error:
        return {'available': False, 'mode': 'fallback_required', 'error': str(error)}

    try:
        plan = validate_plan(repair_json(result.get('response', '')))
        return {'available': True, 'mode': 'local_llm', 'plan': plan}
    except (json.JSONDecodeError, ValueError, ValidationError) as error:
        return {'available': True, 'mode': 'repair_failed', 'error': str(error), 'raw': result.get('response', '')}
