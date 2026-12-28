import hashlib
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
AUDIO_CACHE = PROJECT_ROOT / 'data' / 'audio-cache'

VOICE_CATALOG = [
    {'id':'voice-01-natural-male','name':'Natural Adult Male','language':'en-US','characteristics':'natural adult male','engine':'piper','model_id':'piper-lessac','length_scale':1.0,'installed':True},
    {'id':'voice-02-deep-male','name':'Deep Adult Male','language':'en-US','characteristics':'deeper male','engine':'piper','model_id':'piper-ryan','length_scale':1.08,'installed':True},
    {'id':'voice-03-young-male','name':'Young Adult Male','language':'en-US','characteristics':'younger energetic male','engine':'piper','model_id':'piper-ryan','length_scale':0.88,'installed':True},
    {'id':'voice-04-warm-male','name':'Warm Adult Male','language':'en-US','characteristics':'warm grounded male','engine':'piper','model_id':'piper-lessac','length_scale':1.12,'installed':True},
    {'id':'voice-05-natural-female','name':'Natural Adult Female','language':'en-US','characteristics':'natural adult female','engine':'piper','model_id':'piper-amy','length_scale':1.0,'installed':True},
    {'id':'voice-06-deep-female','name':'Deep Adult Female','language':'en-US','characteristics':'lower warm female','engine':'piper','model_id':'piper-amy','length_scale':1.14,'installed':True},
    {'id':'voice-07-young-female','name':'Young Adult Female','language':'en-US','characteristics':'young expressive female','engine':'piper','model_id':'piper-amy','length_scale':0.86,'installed':True},
    {'id':'voice-08-warm-female','name':'Warm Adult Female','language':'en-US','characteristics':'warm calm female','engine':'piper','model_id':'piper-amy','length_scale':1.10,'installed':True},
    {'id':'voice-09-energetic','name':'Energetic Expressive','language':'en-US','characteristics':'fast comedic expressive','engine':'piper','model_id':'piper-ryan','length_scale':0.78,'installed':True},
    {'id':'voice-10-narrator','name':'Calm Narrator','language':'en-US','characteristics':'slow calm narrator','engine':'piper','model_id':'piper-lessac','length_scale':1.18,'installed':True},
]


def find_voice(voice_id: str | None = None) -> dict:
    if voice_id:
        for voice in VOICE_CATALOG:
            if voice['id'] == voice_id:
                return voice
    return VOICE_CATALOG[0]


def assign_auto(character: dict) -> dict:
    description = (character.get('name', '') + ' ' + character.get('description', '')).lower()
    if any(word in description for word in ('narrator', 'teacher', 'calm')):
        voice = find_voice('voice-10-narrator')
    elif any(word in description for word in ('friend', 'female', 'girl', 'woman')):
        voice = find_voice('voice-05-natural-female')
    elif any(word in description for word in ('teen', 'young', 'student', 'hero')):
        voice = find_voice('voice-03-young-male')
    else:
        voice = find_voice('voice-01-natural-male')
    return {'engine': voice['engine'], 'model_id': voice['model_id'], 'speaker_id': voice['id'], 'language': voice['language'], 'length_scale': voice['length_scale'], 'volume': 1.0}


def audio_cache_key(text: str, settings: dict) -> str:
    payload = json.dumps({'text': text, 'settings': settings}, sort_keys=True)
    return hashlib.sha256(payload.encode()).hexdigest()


def cache_path(text: str, settings: dict) -> Path:
    AUDIO_CACHE.mkdir(parents=True, exist_ok=True)
    return AUDIO_CACHE / f"{audio_cache_key(text, settings)}.wav"
