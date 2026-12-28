import json
import urllib.request


def generate_with_ollama(prompt: str, model: str = 'llama3.2:3b', base_url: str = 'http://127.0.0.1:11434') -> dict:
    payload = json.dumps({'model': model, 'prompt': prompt, 'stream': False}).encode()
    request = urllib.request.Request(base_url.rstrip('/') + '/api/generate', data=payload, headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            result = json.loads(response.read().decode())
    except Exception as error:
        return {'available': False, 'error': str(error)}
    return {'available': True, 'response': result.get('response', '')}
