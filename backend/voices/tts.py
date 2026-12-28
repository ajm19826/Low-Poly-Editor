from pathlib import Path
import subprocess
import shutil
import pyttsx3

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PIPER_MODELS = PROJECT_ROOT / 'models' / 'tts'
PIPER_EXE = shutil.which('piper')


PIPER_VOICE_MODELS = {
    'piper-lessac': 'en_US-lessac-medium.onnx',
    'piper-amy': 'en_US-amy-medium.onnx',
    'piper-ryan': 'en_US-ryan-medium.onnx',
}


def synthesize(text: str, output_path: Path, settings: dict | None = None) -> dict:
    settings = settings or {}
    engine_name = settings.get('engine', 'piper')
    model_id = settings.get('model_id', 'piper-lessac')

    if engine_name == 'piper' and model_id in PIPER_VOICE_MODELS:
        model_file = PIPER_MODELS / PIPER_VOICE_MODELS[model_id]
        config_file = model_file.with_suffix(model_file.suffix + '.json')
        piper_exe = PIPER_EXE or str(PROJECT_ROOT / '.venv312' / 'Scripts' / 'piper.exe')
        if model_file.exists() and config_file.exists() and Path(piper_exe).exists():
            output_path.parent.mkdir(parents=True, exist_ok=True)
            input_file = output_path.with_suffix('.txt')
            input_file.write_text(text, encoding='utf-8')
            length_scale = float(settings.get('length_scale', 1.0))
            volume = float(settings.get('volume', 1.0))
            command = [piper_exe, '-m', str(model_file), '-c', str(config_file), '-i', str(input_file), '-f', str(output_path), '--length-scale', str(length_scale), '--volume', str(volume)]
            result = subprocess.run(command, capture_output=True, text=True, timeout=180)
            if result.returncode == 0 and output_path.exists() and output_path.stat().st_size > 0:
                input_file.unlink(missing_ok=True)
                return {'path': str(output_path), 'size': output_path.stat().st_size, 'engine': 'piper', 'model_id': model_id, 'text': text}

    # Explicit Windows SAPI fallback. It is reported as fallback and is not represented as neural TTS.
    engine = pyttsx3.init()
    for voice in engine.getProperty('voices'):
        desired = settings.get('speaker_id', '')
        if desired in ('windows-zira', 'windows-david', 'windows-mark'):
            marker = desired.split('-')[1]
            if marker.lower() in voice.name.lower():
                engine.setProperty('voice', voice.id)
                break
    engine.setProperty('rate', int(settings.get('rate', 180)))
    engine.setProperty('volume', float(settings.get('volume', 1.0)))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    engine.save_to_file(text, str(output_path))
    engine.runAndWait()
    engine.stop()
    if not output_path.exists() or output_path.stat().st_size == 0:
        raise RuntimeError('No local TTS engine could produce audio')
    return {'path': str(output_path), 'size': output_path.stat().st_size, 'engine': 'pyttsx3-sapi-fallback', 'text': text}
