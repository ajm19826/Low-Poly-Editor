from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi import UploadFile, File
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
import json
import uuid
import shutil
from pathlib import Path
from datetime import datetime, timezone
from backend.projects.repository import create_project, get_project, list_projects, update_project
from backend.ai.limited_director import generate_limited_plan
from backend.ai.ollama import generate_with_ollama
from backend.ai.production_director import generate_local_plan
from backend.audio.music import generate_music, generate_sfx
from backend.storage.database import connection
from backend.characters.service import initialize_characters_table, list_characters
from backend.voices.service import VOICE_CATALOG, assign_auto, cache_path, find_voice
from backend.voices.tts import synthesize
from backend.subtitles.captions import scene_captions
from backend.subtitles.ass import ass_content
from backend.voicepacks.voicepack import export_voicepack, inspect_voicepack, import_voicepack
from backend.rendering.worker import render_project
from backend.director.timeline import build_timeline

app = FastAPI(title='Low Poly AI Video Editor', version='0.1.0')
app.add_middleware(CORSMiddleware, allow_origins=['http://localhost:5173', 'http://127.0.0.1:5173'], allow_credentials=True, allow_methods=['*'], allow_headers=['*'])

PROJECT_ROOT = Path(__file__).resolve().parents[2]
render_jobs: dict[str, dict] = {}


class ProjectCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = ''
    prompt: str = ''


class ProjectUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    prompt: str | None = None
    status: str | None = None
    data: dict | None = None


class CharacterCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: str = ''
    personality: str = ''
    appearance: dict = Field(default_factory=dict)


class DialogueCreate(BaseModel):
    text: str = Field(min_length=1)
    character_id: str = 'character'
    voice: dict = Field(default_factory=dict)


class OllamaRequest(BaseModel):
    prompt: str
    model: str = 'llama3.2:3b'


class LocalDirectorRequest(BaseModel):
    prompt: str
    title: str = 'Untitled Local Video'
    model: str = 'llama3.2:1b'


class MusicRequest(BaseModel):
    duration: float = Field(default=30.0, gt=0, le=600)
    mood: str = 'energetic'


class SfxRequest(BaseModel):
    kind: str = 'whoosh'
    duration: float = Field(default=0.8, gt=0, le=10)


@app.get('/api/health')
def health():
    return {'status': 'ok', 'mode': 'local'}


@app.get('/api/projects')
def projects():
    return list_projects()


@app.post('/api/projects', status_code=201)
def add_project(payload: ProjectCreate):
    return create_project(payload.title, payload.description, payload.prompt)


@app.post('/api/projects/{project_id}/generate')
def generate_project_plan(project_id: str):
    project = get_project(project_id)
    if not project:
        raise HTTPException(404, 'Project not found')
    local_result = generate_local_plan(project['prompt'], project['title'])
    if local_result.get('available') and local_result.get('plan'):
        plan = local_result['plan']
        plan['mode'] = 'local_llm'
    else:
        plan = generate_limited_plan(project['prompt'], project['title'])
        plan['mode'] = 'honest_limited_fallback'
        plan['fallback_reason'] = local_result.get('error', 'No local LLM model is reachable')
    updated = update_project(project_id, status='planned', data=plan)
    initialize_characters_table()
    with connection() as db:
        for character in plan['characters']:
            character_id = character['character_id']
            voice = assign_auto(character)
            db.execute('''INSERT OR REPLACE INTO characters
                (id,project_id,name,description,personality,appearance,voice,model_reference,updated_at)
                VALUES (?,?,?,?,?,?,?,?,?)''',
                (f"{project_id}:{character_id}", project_id, character['name'], character.get('description', ''), '', '{}', json.dumps(voice), '', datetime.now(timezone.utc).isoformat()))
        db.commit()
    return updated


@app.post('/api/ai/ollama')
def ai_ollama(payload: OllamaRequest):
    return generate_with_ollama(payload.prompt, payload.model)


@app.get('/api/projects/{project_id}')
def project(project_id: str):
    result = get_project(project_id)
    if not result:
        raise HTTPException(404, 'Project not found')
    return result


@app.get('/api/projects/{project_id}/characters')
def characters(project_id: str):
    if not get_project(project_id):
        raise HTTPException(404, 'Project not found')
    initialize_characters_table()
    return list_characters(project_id)


@app.post('/api/projects/{project_id}/characters', status_code=201)
def add_character(project_id: str, payload: CharacterCreate):
    if not get_project(project_id):
        raise HTTPException(404, 'Project not found')
    initialize_characters_table()
    voice = assign_auto(payload.model_dump())
    character_id = str(uuid.uuid4())
    with connection() as db:
        db.execute('''INSERT INTO characters
            (id,project_id,name,description,personality,appearance,voice,model_reference,updated_at)
            VALUES (?,?,?,?,?,?,?,?,?)''',
            (character_id, project_id, payload.name, payload.description, payload.personality, json.dumps(payload.appearance), json.dumps(voice), '', datetime.now(timezone.utc).isoformat()))
        db.commit()
    return {'id': character_id, 'name': payload.name, 'voice': voice}


@app.get('/api/voices')
def voices():
    model_files = list((PROJECT_ROOT / 'models' / 'tts').glob('*.onnx'))
    return {'voices': VOICE_CATALOG, 'engine': 'piper-primary-sapi-fallback', 'download_required': False, 'neural_voice_bases_installed': len(model_files)}


@app.post('/api/voices/{voice_id}/preview')
def voice_preview(voice_id: str):
    voice = find_voice(voice_id)
    output = PROJECT_ROOT / 'exports' / f"voice-preview-{voice_id}.wav"
    settings = {'engine': voice['engine'], 'model_id': voice['model_id'], 'speaker_id': voice_id, 'length_scale': voice['length_scale'], 'volume': 1.0}
    result = synthesize(f"This is {voice['name']}, a local neural voice preview.", output, settings)
    return {'voice': voice, 'preview': result}


@app.post('/api/projects/{project_id}/dialogue')
def generate_dialogue(project_id: str, payload: DialogueCreate):
    if not get_project(project_id):
        raise HTTPException(404, 'Project not found')
    settings = payload.voice or assign_auto({'name': payload.character_id, 'description': ''})
    voice_id = settings.get('speaker_id')
    if voice_id and voice_id.startswith('voice-'):
        catalog_voice = find_voice(voice_id)
        settings = {'engine': catalog_voice['engine'], 'model_id': catalog_voice['model_id'], 'speaker_id': voice_id, 'length_scale': catalog_voice['length_scale'], 'volume': settings.get('volume', 1.0)}
    cached = cache_path(payload.text, settings)
    if not cached.exists():
        synthesize(payload.text, cached, settings)
    return {'path': str(cached), 'cached': cached.exists(), 'size': cached.stat().st_size, 'character_id': payload.character_id, 'text': payload.text}


@app.get('/api/projects/{project_id}/captions.srt')
def captions_srt(project_id: str):
    project = get_project(project_id)
    if not project:
        raise HTTPException(404, 'Project not found')
    return {'content': scene_captions(project.get('data', {}))}


@app.get('/api/projects/{project_id}/captions.ass')
def captions_ass(project_id: str):
    project = get_project(project_id)
    if not project:
        raise HTTPException(404, 'Project not found')
    return {'content': ass_content(project.get('data', {}))}


@app.post('/api/benchmark/render')
def benchmark_render():
    project = create_project('3D Hallway Benchmark', 'Two students, a hallway, surprise, pointing, and a run away.', 'A student walks into a school hallway. Another student approaches him. They have a short comedic conversation. One becomes surprised, points at the other, and runs away.')
    plan = {'title': project['title'], 'mode': 'threejs_benchmark', 'characters': [
        {'character_id': 'student', 'name': 'Student', 'description': 'young energetic student'},
        {'character_id': 'friend', 'name': 'Friend', 'description': 'friendly school student'},
    ], 'scenes': [
        {'scene_id':'scene_001','duration':30,'environment':'school_hallway','lighting':'bright_daylight','camera':{'shot':'wide','movement':'tracking'},'characters':[{'character_id':'student','position':[0,0,0],'action':'walk_forward','expression':'curious','dialogue':'You said this hallway was completely empty!'},{'character_id':'friend','position':[1.7,-1.5],'action':'walk_forward','expression':'amused','dialogue':'It was. Then you showed up.'}], 'transition':'cut'}
    ]}
    update_project(project['id'], status='planned', data=plan)
    project = get_project(project['id'])
    job_id = str(uuid.uuid4())
    output = PROJECT_ROOT / 'exports' / f'benchmark-30s-{job_id}.mp4'
    render_jobs[job_id] = {'job_id': job_id, 'project_id': project['id'], 'status':'rendering','progress':0}
    try:
        result = render_project(project, output)
        update_project(project['id'], status='rendered')
        render_jobs[job_id].update({'status':'complete','progress':100, **result})
    except Exception as error:
        update_project(project['id'], status='render_failed')
        render_jobs[job_id].update({'status':'failed','error':str(error),'progress':0})
    return render_jobs[job_id]


@app.post('/api/projects/{project_id}/render')
def render(project_id: str):
    project = get_project(project_id)
    if not project:
        raise HTTPException(404, 'Project not found')
    job_id = str(uuid.uuid4())
    output = PROJECT_ROOT / 'exports' / f'{project_id}-{job_id}.mp4'
    render_jobs[job_id] = {'job_id': job_id, 'project_id': project_id, 'status': 'rendering', 'progress': 0}
    update_project(project_id, status='rendering')
    try:
        result = render_project(project, output)
        update_project(project_id, status='rendered')
        render_jobs[job_id].update({'status': 'complete', 'progress': 100, **result})
    except Exception as error:
        update_project(project_id, status='render_failed')
        render_jobs[job_id].update({'status': 'failed', 'error': str(error), 'progress': 0})
    return render_jobs[job_id]


@app.get('/api/render-jobs/{job_id}')
def render_job(job_id: str):
    if job_id not in render_jobs:
        raise HTTPException(404, 'Render job not found')
    return render_jobs[job_id]


@app.post('/api/projects/{project_id}/voicepack/export')
def voicepack_export(project_id: str):
    project = get_project(project_id)
    if not project:
        raise HTTPException(404, 'Project not found')
    output = PROJECT_ROOT / 'exports' / f'{project["title"][:40].replace(" ", "-")}-VoicePack.zip'
    return export_voicepack(project, output)


@app.post('/api/voicepacks/inspect')
def voicepack_inspect(file: UploadFile = File(...)):
    temp = PROJECT_ROOT / 'data' / 'uploads' / file.filename
    temp.parent.mkdir(parents=True, exist_ok=True)
    with temp.open('wb') as output:
        shutil.copyfileobj(file.file, output)
    return inspect_voicepack(temp)


@app.post('/api/voicepacks/import')
def voicepack_import(file: UploadFile = File(...)):
    temp = PROJECT_ROOT / 'data' / 'uploads' / file.filename
    temp.parent.mkdir(parents=True, exist_ok=True)
    with temp.open('wb') as output:
        shutil.copyfileobj(file.file, output)
    destination = PROJECT_ROOT / 'assets' / 'imported-voicepacks' / temp.stem
    return import_voicepack(temp, destination)


@app.patch('/api/projects/{project_id}')
def edit_project(project_id: str, payload: ProjectUpdate):
    if not get_project(project_id):
        raise HTTPException(404, 'Project not found')
    return update_project(project_id, **payload.model_dump(exclude_none=True))


@app.get('/api/exports/{filename}')
def download_export(filename: str):
    if not filename.endswith('.mp4') or '/' in filename or '\\' in filename:
        raise HTTPException(400, 'Invalid export filename')
    path = PROJECT_ROOT / 'exports' / filename
    if not path.exists():
        raise HTTPException(404, 'Export not found')
    return FileResponse(path, media_type='video/mp4', filename=filename)


@app.post('/api/ai/local-director')
def local_director(payload: LocalDirectorRequest):
    result = generate_local_plan(payload.prompt, payload.title, payload.model)
    if result.get('available') and result.get('plan'):
        return result
    return {'available': False, 'mode': 'honest_fallback_required', 'detail': result.get('error', 'No local LLM model is reachable'), 'fallback': 'Use explicit limited fallback only after presenting the limitation'}


@app.post('/api/audio/music')
def create_music(payload: MusicRequest):
    output = PROJECT_ROOT / 'exports' / f'procedural-{payload.mood}-{int(payload.duration)}s.wav'
    return generate_music(output, payload.duration, payload.mood)


@app.post('/api/audio/sfx')
def create_sfx(payload: SfxRequest):
    output = PROJECT_ROOT / 'exports' / f'{payload.kind}-{int(payload.duration * 100)}ms.wav'
    return generate_sfx(output, payload.kind, payload.duration)


@app.get('/api/projects/{project_id}/timeline')
def project_timeline(project_id: str):
    project = get_project(project_id)
    if not project:
        raise HTTPException(404, 'Project not found')
    return build_timeline(project.get('data', {}), fps=30)
