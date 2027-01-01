import json
import secrets
import urllib.parse
import urllib.request
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CONFIG_ROOT = Path.home() / '.lowpoly-ai'
CREDENTIALS_PATH = CONFIG_ROOT / 'youtube-client.json'
TOKEN_PATH = CONFIG_ROOT / 'youtube-token.json'


def status() -> dict:
    return {
        'configured': CREDENTIALS_PATH.exists(),
        'authorized': TOKEN_PATH.exists(),
        'credentials_location': str(CREDENTIALS_PATH),
        'token_location': str(TOKEN_PATH),
        'api': 'YouTube Data API v3',
        'oauth_scopes': [
            'https://www.googleapis.com/auth/youtube.upload',
            'https://www.googleapis.com/auth/youtube',
        ],
        'status': 'authorized' if TOKEN_PATH.exists() else ('credentials-present-needs-authorization' if CREDENTIALS_PATH.exists() else 'not-configured'),
    }


def configure_credentials(payload: dict) -> dict:
    if not isinstance(payload, dict) or not payload:
        raise ValueError('Credentials payload is required')
    if 'private_key' in payload or 'client_secret' not in str(payload):
        raise ValueError('Provide an OAuth client JSON downloaded by the user; service-account/private keys are not accepted')
    CONFIG_ROOT.mkdir(parents=True, exist_ok=True)
    CREDENTIALS_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')
    try:
        CREDENTIALS_PATH.chmod(0o600)
    except (AttributeError, OSError):
        pass
    return status()


def authorization_url(redirect_uri: str) -> dict:
    if not CREDENTIALS_PATH.exists():
        raise RuntimeError('YouTube OAuth credentials are not configured')
    payload = json.loads(CREDENTIALS_PATH.read_text(encoding='utf-8'))
    client = payload.get('installed') or payload.get('web') or {}
    client_id = client.get('client_id')
    if not client_id:
        raise RuntimeError('OAuth client_id is missing')
    state = secrets.token_urlsafe(24)
    params = urllib.parse.urlencode({
        'client_id': client_id,
        'redirect_uri': redirect_uri,
        'response_type': 'code',
        'scope': 'https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube',
        'access_type': 'offline',
        'prompt': 'consent',
        'state': state,
    })
    return {'authorization_url': 'https://accounts.google.com/o/oauth2/v2/auth?' + params, 'state': state, 'redirect_uri': redirect_uri}


def exchange_authorization_code(code: str, redirect_uri: str) -> dict:
    if not CREDENTIALS_PATH.exists():
        raise RuntimeError('YouTube OAuth credentials are not configured')
    payload = json.loads(CREDENTIALS_PATH.read_text(encoding='utf-8'))
    client = payload.get('installed') or payload.get('web') or {}
    form = urllib.parse.urlencode({
        'code': code,
        'client_id': client.get('client_id'),
        'client_secret': client.get('client_secret'),
        'redirect_uri': redirect_uri,
        'grant_type': 'authorization_code',
    }).encode()
    request = urllib.request.Request('https://oauth2.googleapis.com/token', data=form, headers={'Content-Type': 'application/x-www-form-urlencoded'})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            token = json.loads(response.read().decode())
    except Exception as error:
        raise RuntimeError(f'OAuth token exchange failed: {error}') from error
    CONFIG_ROOT.mkdir(parents=True, exist_ok=True)
    TOKEN_PATH.write_text(json.dumps(token, ensure_ascii=False, indent=2), encoding='utf-8')
    try:
        TOKEN_PATH.chmod(0o600)
    except (AttributeError, OSError):
        pass
    return status()
