import json
import subprocess
import shutil
import wave
import time
from pathlib import Path
from backend.voices.tts import synthesize
from backend.audio.music import generate_music
from backend.audio.music import generate_sfx
from backend.lowpoly_ai.hardware import process_memory_profile

PROJECT_ROOT = Path(__file__).resolve().parents[2]
FFMPEG = shutil.which('ffmpeg') or r'C:\ffmpeg\bin\ffmpeg.exe'


def run(command: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(command, capture_output=True, text=True, timeout=1800)


def render_project(project: dict, output_path: Path) -> dict:
    started = time.perf_counter()
    stage_times = {}
    stage_start = started
    plan = project.get('data', {})
    if not plan:
        raise RuntimeError('Project has no scene plan')

    work = output_path.parent / '.threejs-render' / project['id']
    frame_dir = work / 'frames'
    work.mkdir(parents=True, exist_ok=True)
    frame_dir.mkdir(parents=True, exist_ok=True)
    checkpoint = work / 'checkpoint.json'
    plan_path = work / 'plan.json'
    plan_path.write_text(json.dumps(plan, ensure_ascii=False), encoding='utf-8')

    node_script = PROJECT_ROOT / 'frontend' / 'scripts' / 'render-three.cjs'
    fps = 30
    duration = max(15.0, sum(float(scene.get('duration', 6.0)) for scene in plan.get('scenes', [])))
    duration = min(duration, 60.0)
    frame_count = int(round(duration * fps))
    for stale_frame in frame_dir.glob('frame_*.jpg'):
        stale_frame.unlink(missing_ok=True)
    result = run(['node', str(node_script), str(frame_dir), str(frame_count), str(fps), '0', str(plan_path)])
    if result.returncode != 0:
        raise RuntimeError(result.stderr[-4000:] or result.stdout[-4000:])
    stage_times['threejs_frames_seconds'] = round(time.perf_counter() - stage_start, 3)
    stage_start = time.perf_counter()

    voice_files = []
    sfx_files = []
    scene_starts = []
    elapsed = 0.0
    for scene_index, scene in enumerate(plan.get('scenes', [])):
        scene_starts.append(elapsed)
        narration = scene.get('narration', '').strip()
        text = narration or scene.get('caption', '').strip() or 'The next action reveals the consequence.'
        voice_file = work / f'voice_{scene_index:02}.wav'
        synthesize(text, voice_file, {
            'engine': 'piper',
            'model_id': 'piper-amy',
            'speaker_id': 'piper-amy',
            'length_scale': 0.88,
            'volume': 1.0,
        })
        voice_files.append(voice_file)
        elapsed += float(scene.get('duration', 6.0))
        sfx_kind = scene.get('sound_effects', ['room_tone'])[0] if scene.get('sound_effects') else 'room_tone'
        if sfx_kind not in ('room_tone', 'ambient'):
            sfx_file = work / f'sfx_{scene_index:02}.wav'
            generate_sfx(sfx_file, sfx_kind, 0.8)
            sfx_files.append(sfx_file)
    stage_times['tts_sfx_seconds'] = round(time.perf_counter() - stage_start, 3)
    stage_start = time.perf_counter()

    silent_video = work / 'animation.mp4'
    command = [FFMPEG, '-y', '-framerate', str(fps), '-i', str(frame_dir / 'frame_%05d.jpg'), '-an', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-t', str(duration), str(silent_video)]
    result = run(command)
    if result.returncode != 0:
        raise RuntimeError(result.stderr[-4000:])
    stage_times['silent_video_seconds'] = round(time.perf_counter() - stage_start, 3)
    stage_start = time.perf_counter()

    music_path = work / 'music.wav'
    generate_music(music_path, duration, plan.get('music_mood', 'energetic'))
    audio_command = [FFMPEG, '-y', '-i', str(silent_video), '-i', str(music_path)]
    for voice_file in voice_files:
        audio_command += ['-i', str(voice_file)]
    for sfx_file in sfx_files:
        audio_command += ['-i', str(sfx_file)]

    filters = ['[1:a]volume=0.28,aresample=44100[music]']
    if voice_files:
        padded_inputs = []
        for index, scene in enumerate(plan.get('scenes', [])):
            shot_duration = float(scene.get('duration', 3.0))
            padded_inputs.append(f'[v{index}]')
            filters.append(f'[{index + 2}:a]apad,atrim=duration={shot_duration:.2f},volume=1.5[a0{index}]')
            filters[-1] = f'[{index + 2}:a]apad,atrim=duration={shot_duration:.2f},volume=1.5[v{index}]'
        concat_inputs = ''.join(padded_inputs)
        filters.append(f'{concat_inputs}concat=n={len(voice_files)}:v=0:a=1,atrim=duration={duration:.2f},loudnorm=I=-14:LRA=7:TP=-1,aresample=44100[voice]')
        mix_inputs = '[music][voice]'
        if sfx_files:
            sfx_inputs = ''.join(f'[{index + 2 + len(voice_files)}:a]' for index in range(len(sfx_files)))
            filters.append(f'{sfx_inputs}concat=n={len(sfx_files)}:v=0:a=1,apad,atrim=duration={duration},volume=0.45,aresample=44100[sfx]')
            mix_inputs += '[sfx]'
        filters.append(f'{mix_inputs}amix=inputs={2 + (1 if sfx_files else 0)}:duration=longest:dropout_transition=0.2:normalize=0,volume=1.15,loudnorm=I=-10:LRA=5:TP=-1,alimiter=limit=0.95,aresample=44100,aformat=channel_layouts=stereo[a]')
    else:
        filters.append('[1:a]volume=0.8,loudnorm=I=-10:LRA=5:TP=-1,aresample=44100,aformat=channel_layouts=stereo[a]')

    output_path.parent.mkdir(parents=True, exist_ok=True)
    audio_command += [
        '-filter_complex', ';'.join(filters),
        '-map', '0:v:0', '-map', '[a]',
        '-t', str(duration),
        '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
        '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-ac', '2',
        '-movflags', '+faststart', str(output_path),
    ]

    result = run(audio_command)
    if result.returncode != 0:
        raise RuntimeError(result.stderr[-4000:])
    stage_times['audio_mix_seconds'] = round(time.perf_counter() - stage_start, 3)
    stage_times['total_seconds'] = round(time.perf_counter() - started, 3)
    stage_times['process_memory'] = process_memory_profile()

    checkpoint.write_text(
        json.dumps({
            'completed_frames': frame_count,
            'fps': fps,
            'duration': duration,
            'complete': True,
            'output': str(output_path),
            'audio': 'plan_dialogue_tts_and_generated_music',
            'captions': 'frame-embedded',
            'aspect': '9:16',
            'timings': stage_times,
        }, ensure_ascii=False, indent=2),
        encoding='utf-8',
    )
    if not output_path.exists() or output_path.stat().st_size == 0:
        raise RuntimeError('FFmpeg did not create a video file')
    return {'path': str(output_path), 'size': output_path.stat().st_size, 'frames': frame_count, 'fps': fps, 'resolution': '1080x1920', 'aspect': '9:16', 'engine': 'threejs', 'audio': 'character_tts_and_generated_music', 'timings': stage_times}
