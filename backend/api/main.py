from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi import UploadFile, File
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
import json
import uuid
import shutil
import random
import threading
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
from backend.lowpoly_ai.originality import evaluate_originality, record_production
from backend.lowpoly_ai.quality_control import evaluate_plan, probe_video
from backend.lowpoly_ai.training import inspect_training, train_checkpoint
from backend.lowpoly_ai.hardware import system_profile, benchmark_disk, process_memory_profile
from backend.lowpoly_ai import youtube
from backend.lowpoly_ai import local_engine
from backend.director.shot_timeline import normalize_shot_timeline, validate_shot_timeline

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


class WeeklyBatchRequest(BaseModel):
    timezone: str = 'America/New_York'


class YouTubeCredentials(BaseModel):
    credentials: dict


class YouTubeAuthorization(BaseModel):
    redirect_uri: str


class YouTubeCode(BaseModel):
    code: str
    redirect_uri: str


class PublishingScheduleRequest(BaseModel):
    timezone: str = 'America/New_York'
    preview_and_approval: bool = True


class InferenceConfig(BaseModel):
    ollama_model: str | None = None
    gguf_model: str | None = None
    llama_cli: str | None = None


@app.get('/api/health')
def health():
    return {'status': 'ok', 'mode': 'local'}


@app.get('/api/lowpoly-ai/status')
def lowpoly_ai_status():
    with connection() as db:
        production_count = db.execute('SELECT COUNT(*) FROM production_history').fetchone()[0]
        cycle_count = db.execute('SELECT COUNT(*) FROM test_cycles').fetchone()[0]
    return {
        'name': 'LOWPOLY AI',
        'architecture': ['script-ai', 'storyboard-ai', 'character-ai', 'animation-ai', 'camera-ai', 'audio-ai', 'editing-ai', 'quality-control'],
        'script_engine': 'local-structured-director',
        'fallback_engine': 'ollama-or-limited-local-director',
        'tts': 'piper-neural-with-windows-sapi-fallback',
        'renderer': 'threejs-chromium-ffmpeg',
        'production_history_count': production_count,
        'test_cycle_count': cycle_count,
        'training': inspect_training(),
        'youtube': youtube.status(),
        'weekly_batch': {'status': 'persisted-planning-available', 'target_count': 14},
    }


@app.get('/api/lowpoly-ai/history')
def lowpoly_ai_history():
    with connection() as db:
        rows = db.execute('SELECT * FROM production_history ORDER BY created_at DESC LIMIT 100').fetchall()
    return [dict(row) for row in rows]


@app.get('/api/lowpoly-ai/training')
def lowpoly_training_status():
    return inspect_training()


@app.get('/api/lowpoly-ai/inference')
def lowpoly_inference_status():
    return local_engine.status()


@app.post('/api/lowpoly-ai/inference/configure')
def lowpoly_inference_configure(payload: InferenceConfig):
    return local_engine.configure(payload.model_dump(exclude_none=True))


@app.get('/api/lowpoly-ai/hardware')
def lowpoly_hardware_status():
    return {
        'system': system_profile(),
        'disk_benchmark': benchmark_disk(PROJECT_ROOT / 'exports'),
        'process_memory': process_memory_profile(),
        'render_profile': {'resolution': '1080x1920', 'fps': 30, 'concurrency': 1},
    }


@app.get('/api/youtube/status')
def youtube_status():
    return youtube.status()


@app.post('/api/youtube/credentials')
def youtube_credentials(payload: YouTubeCredentials):
    try:
        return youtube.configure_credentials(payload.credentials)
    except ValueError as error:
        raise HTTPException(400, str(error))


@app.post('/api/youtube/authorization-url')
def youtube_authorization_url(payload: YouTubeAuthorization):
    try:
        return youtube.authorization_url(payload.redirect_uri)
    except (RuntimeError, ValueError) as error:
        raise HTTPException(400, str(error))


@app.post('/api/youtube/authorization-code')
def youtube_authorization_code(payload: YouTubeCode):
    try:
        return youtube.exchange_authorization_code(payload.code, payload.redirect_uri)
    except RuntimeError as error:
        raise HTTPException(400, str(error))


@app.post('/api/lowpoly-ai/training/train')
def lowpoly_training_train():
    try:
        return train_checkpoint()
    except RuntimeError as error:
        raise HTTPException(400, str(error))


@app.post('/api/lowpoly-ai/batches/weekly')
def create_weekly_batch(payload: WeeklyBatchRequest):
    random_topics = [
        'A classroom notice changes an ordinary afternoon',
        'An elevator stops on a floor that does not exist',
        'A neighborhood watch notices a plant moving',
        'Two friends compare memories of the same lunch',
        'A phone keeps translating one ordinary word differently',
        'The museum closes on the wrong side of a clock',
        'A park bench has a view of a future morning',
        'An office printer predicts harmless small surprises',
        'The city bus takes the scenic route without a driver',
        'A restaurant menu changes with the mood of the room',
        'A delivery package contains yesterday',
        'Two siblings discover the city is playing a quiet game',
        'A library book refuses to stay on the same shelf',
        'A street photographer sees every shadow arrive early',
    ]
    batch_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()
    data = {'timezone': payload.timezone, 'status': 'planned', 'items': []}
    for index, topic in enumerate(random_topics):
        project = create_project(topic[:64], 'Weekly LOWPOLY AI batch', topic)
        plan = generate_limited_plan(topic, topic[:64])
        update_project(project['id'], status='planned', data=plan)
        data['items'].append({'project_id': project['id'], 'topic': topic, 'status': 'planned', 'approved': False})
    with connection() as db:
        db.execute(
            'INSERT INTO production_batches (id,status,data,created_at,updated_at) VALUES (?,?,?,?,?)',
            (batch_id, 'awaiting_review', json.dumps(data), now, now),
        )
        db.commit()
    data['batch_id'] = batch_id
    return data


@app.post('/api/lowpoly-ai/batches/{batch_id}/start')
def start_weekly_batch(batch_id: str):
    with connection() as db:
        row = db.execute('SELECT data,status FROM production_batches WHERE id=?', (batch_id,)).fetchone()
        if not row:
            raise HTTPException(404, 'Batch not found')
        data = json.loads(row['data'])
        if db.execute('SELECT COUNT(*) FROM production_jobs WHERE batch_id=?', (batch_id,)).fetchone()[0] == 0:
            now = datetime.now(timezone.utc).isoformat()
            for item in data['items']:
                job_id = str(uuid.uuid4())
                db.execute(
                    'INSERT INTO production_jobs (id,batch_id,project_id,topic,status,stage,progress,attempts,result,error,created_at,updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)',
                    (job_id, batch_id, item['project_id'], item['topic'], 'queued', 'queued', 0, 0, '{}', '', now, now),
                )
        db.execute('UPDATE production_batches SET status=?,updated_at=? WHERE id=?', ('running', datetime.now(timezone.utc).isoformat(), batch_id))
        db.commit()

    def worker():
        while True:
            with connection() as db:
                batch_status = db.execute('SELECT status FROM production_batches WHERE id=?', (batch_id,)).fetchone()
                if not batch_status or batch_status['status'] in ('paused', 'cancelled', 'completed'):
                    break
                job = db.execute(
                    "SELECT * FROM production_jobs WHERE batch_id=? AND status='queued' ORDER BY created_at LIMIT 1",
                    (batch_id,),
                ).fetchone()
                if not job:
                    failed = db.execute("SELECT COUNT(*) FROM production_jobs WHERE batch_id=? AND status='failed'", (batch_id,)).fetchone()[0]
                    final_status = 'completed_with_failures' if failed else 'completed'
                    db.execute('UPDATE production_batches SET status=?,updated_at=? WHERE id=?', (final_status, datetime.now(timezone.utc).isoformat(), batch_id))
                    db.commit()
                    break
                job_id = job['id']
                now = datetime.now(timezone.utc).isoformat()
                db.execute(
                    "UPDATE production_jobs SET status='running',stage='planning',progress=10,attempts=attempts+1,updated_at=? WHERE id=?",
                    (now, job_id),
                )
                db.commit()
            try:
                project = get_project(job['project_id'])
                project = update_project(job['project_id'], data={'duration_seconds': 36 + (int(job_id[-1], 16) % 6), 'orientation': 'Vertical'})
                planned = generate_project_plan(job['project_id'])
                with connection() as db:
                    db.execute("UPDATE production_jobs SET stage='rendering',progress=35,updated_at=? WHERE id=?", (datetime.now(timezone.utc).isoformat(), job_id))
                    db.commit()
                output = PROJECT_ROOT / 'exports' / f'weekly-{batch_id}-{job_id}.mp4'
                result = render_project(planned, output)
                update_project(job['project_id'], status='rendered')
                result['quality_control'] = probe_video(output)
                result['lowpoly_ai'] = record_production(planned)
                with connection() as db:
                    db.execute(
                        "UPDATE production_jobs SET status='complete',stage='complete',progress=100,result=?,updated_at=? WHERE id=?",
                        (json.dumps(result), datetime.now(timezone.utc).isoformat(), job_id),
                    )
                    db.execute('UPDATE production_history SET output_path=? WHERE project_id=?', (str(output), job['project_id']))
                    db.commit()
            except Exception as error:
                with connection() as db:
                    db.execute(
                        "UPDATE production_jobs SET status='failed',stage='failed',error=?,updated_at=? WHERE id=?",
                        (str(error), datetime.now(timezone.utc).isoformat(), job_id),
                    )
                    db.commit()

    threading.Thread(target=worker, daemon=True, name=f'lowpoly-batch-{batch_id[:8]}').start()
    return {'batch_id': batch_id, 'status': 'running', 'resume_url': f'/api/lowpoly-ai/batches/{batch_id}/status'}


@app.get('/api/lowpoly-ai/batches/{batch_id}/status')
def weekly_batch_status(batch_id: str):
    with connection() as db:
        batch = db.execute('SELECT * FROM production_batches WHERE id=?', (batch_id,)).fetchone()
        if not batch:
            raise HTTPException(404, 'Batch not found')
        jobs = db.execute('SELECT * FROM production_jobs WHERE batch_id=? ORDER BY created_at', (batch_id,)).fetchall()
    return {'batch': dict(batch), 'jobs': [dict(job) for job in jobs]}


@app.post('/api/lowpoly-ai/batches/{batch_id}/pause')
def pause_weekly_batch(batch_id: str):
    with connection() as db:
        db.execute('UPDATE production_batches SET status=?,updated_at=? WHERE id=?', ('paused', datetime.now(timezone.utc).isoformat(), batch_id))
        db.commit()
    return {'batch_id': batch_id, 'status': 'paused'}


@app.post('/api/lowpoly-ai/batches/{batch_id}/resume')
def resume_weekly_batch(batch_id: str):
    with connection() as db:
        db.execute('UPDATE production_batches SET status=?,updated_at=? WHERE id=?', ('running', datetime.now(timezone.utc).isoformat(), batch_id))
        db.commit()
    start_weekly_batch(batch_id)
    return {'batch_id': batch_id, 'status': 'running'}


@app.post('/api/lowpoly-ai/batches/{batch_id}/cancel')
def cancel_weekly_batch(batch_id: str):
    with connection() as db:
        db.execute("UPDATE production_batches SET status='cancelled',updated_at=? WHERE id=?", (datetime.now(timezone.utc).isoformat(), batch_id))
        db.execute("UPDATE production_jobs SET status='cancelled',stage='cancelled',updated_at=? WHERE batch_id=? AND status IN ('queued','paused')", (datetime.now(timezone.utc).isoformat(), batch_id))
        db.commit()
    return {'batch_id': batch_id, 'status': 'cancelled'}


@app.post('/api/lowpoly-ai/batches/{batch_id}/retry-failed')
def retry_failed_weekly_jobs(batch_id: str):
    with connection() as db:
        db.execute(
            "UPDATE production_jobs SET status='queued',stage='queued',progress=0,error='',updated_at=? WHERE batch_id=? AND status='failed'",
            (datetime.now(timezone.utc).isoformat(), batch_id),
        )
        db.execute('UPDATE production_batches SET status=?,updated_at=? WHERE id=?', ('running', datetime.now(timezone.utc).isoformat(), batch_id))
        db.commit()
    start_weekly_batch(batch_id)
    return {'batch_id': batch_id, 'status': 'retrying_failed_jobs'}


@app.post('/api/lowpoly-ai/batches/{batch_id}/schedule')
def prepare_publishing_schedule(batch_id: str, payload: PublishingScheduleRequest):
    with connection() as db:
        batch = db.execute('SELECT * FROM production_batches WHERE id=?', (batch_id,)).fetchone()
        if not batch:
            raise HTTPException(404, 'Batch not found')
        jobs = db.execute(
            "SELECT * FROM production_jobs WHERE batch_id=? AND status='complete' ORDER BY created_at",
            (batch_id,),
        ).fetchall()
        if len(jobs) < 14:
            raise HTTPException(400, 'The publishing schedule requires 14 completed videos')
        existing = db.execute('SELECT COUNT(*) FROM publishing_schedule WHERE batch_id=?', (batch_id,)).fetchone()[0]
        if existing:
            raise HTTPException(409, 'A publishing schedule already exists for this batch')

        schedule_times = [('Monday', '01:00'), ('Monday', '18:00'), ('Tuesday', '01:00'), ('Tuesday', '18:00'),
                          ('Wednesday', '01:00'), ('Wednesday', '18:00'), ('Thursday', '01:00'), ('Thursday', '18:00'),
                          ('Friday', '01:00'), ('Friday', '18:00'), ('Saturday', '01:00'), ('Saturday', '18:00'),
                          ('Sunday', '01:00'), ('Sunday', '18:00')]
        now = datetime.now(timezone.utc).isoformat()
        entries = []
        for index, (day, clock) in enumerate(schedule_times):
            result = json.loads(jobs[index]['result']) if jobs[index]['result'] else {}
            schedule_id = str(uuid.uuid4())
            db.execute(
                '''INSERT INTO publishing_schedule
                   (id,batch_id,project_id,local_datetime,timezone,approval_required,approved,status,youtube_video_id,upload_error,updated_at)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?)''',
                (schedule_id, batch_id, jobs[index]['project_id'], f'{day} {clock}', payload.timezone,
                 1 if payload.preview_and_approval else 0, 0, 'awaiting_preview' if payload.preview_and_approval else 'approved',
                 '', '', now),
            )
            entries.append({
                'schedule_id': schedule_id,
                'slot': f'{day} {clock}',
                'project_id': jobs[index]['project_id'],
                'video_path': result.get('path', ''),
                'status': 'awaiting_preview' if payload.preview_and_approval else 'approved',
            })
        db.commit()
    return {'batch_id': batch_id, 'timezone': payload.timezone, 'preview_and_approval': payload.preview_and_approval, 'entries': entries}


@app.get('/api/lowpoly-ai/batches/{batch_id}/schedule')
def get_publishing_schedule(batch_id: str):
    with connection() as db:
        rows = db.execute('SELECT * FROM publishing_schedule WHERE batch_id=? ORDER BY local_datetime', (batch_id,)).fetchall()
    return [dict(row) for row in rows]


@app.post('/api/lowpoly-ai/test-cycle')
def run_test_cycle():
    topics = [
        'Why a familiar shortcut can feel completely new',
        'What if a quiet city began to rearrange its lost objects',
    ]
    cycle_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()
    exports = []
    for index, topic in enumerate(topics):
        project = create_project(topic[:64], f'LOWPOLY AI test cycle {cycle_id}', topic)
        duration = 36 if index == 0 else 39
        update_project(project['id'], data={'duration_seconds': duration, 'orientation': 'Vertical'})
        planned = generate_project_plan(project['id'])
        output = PROJECT_ROOT / 'exports' / f'lowpoly-ai-cycle-{cycle_id}-{index + 1}.mp4'
        job = render_project(planned, output)
        update_project(project['id'], status='rendered')
        job['quality_control'] = probe_video(output)
        job['lowpoly_ai'] = record_production(planned)
        exports.append({
            'topic': topic,
            'project_id': project['id'],
            'path': str(output),
            'duration': duration,
            'quality_control': job['quality_control'],
            'originality': job['lowpoly_ai']['evaluation'],
        })
    with connection() as db:
        db.execute(
            'INSERT INTO test_cycles (id,objective,status,result,created_at) VALUES (?,?,?,?,?)',
            (
                cycle_id,
                'Generate and inspect two distinct 36-39 second LOWPOLY AI productions',
                'completed',
                json.dumps({'exports': exports}),
                now,
            ),
        )
        db.commit()
    return {'cycle_id': cycle_id, 'exports': exports, 'status': 'completed'}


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
        plan['mode'] = 'limited_local'
        plan['fallback_reason'] = local_result.get('error', 'No local LLM model is reachable')
    existing_data = project.get('data', {})
    if isinstance(existing_data, dict):
        requested_duration = int(existing_data.get('duration_seconds', 38))
        requested_duration = min(41, max(36, requested_duration))
    else:
        requested_duration = 38
    plan = normalize_shot_timeline(plan, float(requested_duration))
    validation = validate_shot_timeline(plan)
    if not validation['valid']:
        raise HTTPException(422, f"Rejected invalid production shot timeline: {validation}")
    plan['originality'] = evaluate_originality(project['prompt'], plan)
    plan['quality_plan'] = evaluate_plan(plan)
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
        result['quality_control'] = probe_video(output)
        result['lowpoly_ai'] = record_production(project)
        with connection() as db:
            db.execute(
                'UPDATE production_history SET output_path=? WHERE project_id=?',
                (str(output), project_id),
            )
            db.commit()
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


@app.get('/api/ai/random-topic')
def random_topic():
    topics = [
        'Why people sometimes pretend to check their phones',
        'What would happen if everyone suddenly stopped sleeping',
        'Why do people forget why they entered a room',
        'Why mirrors seem to make small rooms feel larger',
        'What if dreams could temporarily become a shared space',
        'Why everyday objects can trigger a strong memory',
        'What would happen if elevators started moving sideways',
        'Why familiar faces look unusual in photographs',
        'What if lost socks developed a hidden social network',
        'Why a boring routine can suddenly feel unfamiliar',
    ]
    return {'topic': random.choice(topics)}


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
