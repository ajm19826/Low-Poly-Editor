import hashlib
import json
import shutil
import urllib.request
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / 'data' / 'lowpoly_ai_inference.json'


def _read_config() -> dict:
    if not CONFIG_PATH.exists():
        return {}
    try:
        return json.loads(CONFIG_PATH.read_text(encoding='utf-8'))
    except json.JSONDecodeError:
        return {}


def status() -> dict:
    config = _read_config()
    ollama_available = False
    try:
        urllib.request.urlopen('http://127.0.0.1:11434/api/tags', timeout=2).close()
        ollama_available = True
    except Exception:
        pass
    llama_cli = config.get('llama_cli') or shutil.which('llama-cli') or shutil.which('llama')
    gguf_model = config.get('gguf_model')
    gguf_ready = bool(llama_cli and gguf_model and Path(gguf_model).exists())
    return {
        'ollama_available': ollama_available,
        'ollama_model': config.get('ollama_model', 'llama3.2:1b'),
        'gguf_ready': gguf_ready,
        'gguf_model': gguf_model,
        'llama_cli': llama_cli,
        'neural_script_inference': 'available' if ollama_available or gguf_ready else 'not-configured',
        'fallback': 'validated-local-production-director',
        'last_loading': 'lazy',
    }


def configure(payload: dict) -> dict:
    allowed = {}
    if payload.get('ollama_model'):
        allowed['ollama_model'] = str(payload['ollama_model'])[:100]
    if payload.get('gguf_model'):
        allowed['gguf_model'] = str(payload['gguf_model'])
    if payload.get('llama_cli'):
        allowed['llama_cli'] = str(payload['llama_cli'])
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(json.dumps(allowed, indent=2), encoding='utf-8')
    return status()
