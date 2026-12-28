import hashlib
import json
import shutil
import zipfile
from datetime import datetime, timezone
from pathlib import Path


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def safe_member(name: str) -> bool:
    path = Path(name.replace('\\', '/'))
    return not path.is_absolute() and '..' not in path.parts and name not in ('', '.', '/')


def export_voicepack(project: dict, output_path: Path) -> dict:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    data = project.get('data', {})
    characters = data.get('characters', [])
    manifest = {
        'format_version': '1.0',
        'project_name': project['title'],
        'created_at': datetime.now(timezone.utc).isoformat(),
        'tts_engine': 'pyttsx3',
        'engine_version': '2.99',
        'model_references': ['windows-sapi'],
        'characters': characters,
        'files': [],
    }
    with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as archive:
        for character in characters:
            character_id = str(character.get('character_id', 'character')).replace('/', '_')
            voice_json = json.dumps(character, indent=2).encode()
            archive.writestr(f'characters/{character_id}/voice.json', voice_json)
        archive.writestr('LICENSES/third-party-notices.txt', 'Windows SAPI voices are system components; package only compatible voice settings unless redistribution is licensed.\n')
        archive.writestr('README.txt', 'Low Poly Studio VoicePack format 1.0. This archive contains character settings and requires a compatible local Windows SAPI/pyttsx3 environment.\n')
        archive.writestr('manifest.json', json.dumps(manifest, indent=2))
    return {'path': str(output_path), 'size': output_path.stat().st_size, 'manifest': manifest}


def inspect_voicepack(input_path: Path) -> dict:
    with zipfile.ZipFile(input_path, 'r') as archive:
        names = archive.namelist()
        unsafe = [name for name in names if not safe_member(name)]
        if unsafe:
            return {'valid': False, 'error': 'Unsafe archive path', 'unsafe': unsafe}
        if 'manifest.json' not in names:
            return {'valid': False, 'error': 'Missing manifest.json'}
        manifest = json.loads(archive.read('manifest.json'))
        if manifest.get('format_version') != '1.0':
            return {'valid': False, 'error': 'Unsupported VoicePack format'}
        return {'valid': True, 'manifest': manifest, 'members': len(names)}


def import_voicepack(input_path: Path, destination: Path) -> dict:
    inspection = inspect_voicepack(input_path)
    if not inspection['valid']:
        return inspection
    destination.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(input_path, 'r') as archive:
        for member in archive.infolist():
            if not safe_member(member.filename) or member.is_dir():
                continue
            target = destination / member.filename
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.exists():
                continue
            with archive.open(member) as source, target.open('wb') as output:
                shutil.copyfileobj(source, output)
    return {'valid': True, 'destination': str(destination), 'manifest': inspection['manifest']}
