from pathlib import Path
from backend.voices.service import VOICE_CATALOG
from backend.voices.tts import synthesize

output_dir = Path(r'D:\Coding Projects\Low Poly Editor\exports\voice-previews')
output_dir.mkdir(parents=True, exist_ok=True)

for voice in VOICE_CATALOG:
    output = output_dir / f"{voice['id']}.wav"
    result = synthesize(
        f"This is {voice['name']}, a local neural voice preview.",
        output,
        {
            'engine': voice['engine'],
            'model_id': voice['model_id'],
            'length_scale': voice['length_scale'],
            'volume': 1.0,
        },
    )
    print(voice['id'], result['engine'], result['size'])
