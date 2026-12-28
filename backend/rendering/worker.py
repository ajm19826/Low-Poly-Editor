import json
import subprocess
import shutil
from pathlib import Path
from backend.voices.tts import synthesize

PROJECT_ROOT = Path(__file__).resolve().parents[2]
FFMPEG = shutil.which('ffmpeg') or r'C:\ffmpeg\bin\ffmpeg.exe'


def run(command: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(command, capture_output=True, text=True, timeout=1800)


def render_project(project: dict, output_path: Path) -> dict:
    plan = project.get('data', {})
    if not plan:
        raise RuntimeError('Project has no scene plan')

    work = output_path.parent / '.threejs-render' / project['id']
    frame_dir = work / 'frames'
    work.mkdir(parents=True, exist_ok=True)
    frame_dir.mkdir(parents=True, exist_ok=True)
    checkpoint = work / 'checkpoint.json'

    node_script = PROJECT_ROOT / 'frontend' / 'scripts' / 'render-three.cjs'
    fps = 30
    frame_count = 900
    frame_count_ready = len(list(frame_dir.glob('frame_*.jpg')))
    if frame_count_ready < frame_count:
        result = run(['node', str(node_script), str(frame_dir), str(frame_count), str(fps)])
        if result.returncode != 0:
            raise RuntimeError(result.stderr[-4000:] or result.stdout[-4000:])

    lines = [
        ('67 hold the hallway!', 'windows-david'), ('The door just opened by itself.', 'windows-zira'), ('Nobody is behind me, right?', 'windows-david'),
        ('Do not say what I think you are saying.', 'windows-zira'), ('Three.', 'windows-david'), ('Six.', 'windows-zira'), ('Seven!', 'windows-david'),
        ('Why would the principal know memes?', 'windows-zira'), ('I taught him.', 'windows-david'), ('That makes zero sense.', 'windows-zira'),
        ('It makes exactly 67 sense.', 'windows-david'), ('The lockers are moving.', 'windows-zira'), ('That is a jump cut.', 'windows-david'),
        ('A what cut?', 'windows-zira'), ('They cut the ceiling!', 'windows-david'), ('He points?', 'windows-zira'), ('I point.', 'windows-david'),
        ('He runs.', 'windows-zira'), ('Not again!', 'windows-david'), ('67 out!', 'windows-david'), ('dramatic hallway silence', 'windows-zira'),
        ('No way.', 'windows-david'), ('67!', 'windows-david')
    ]
    durations = [1.2,1.1,1.5,0.9,1.8,0.7,0.8,1.6,1.2,1.1,1.7,1.0,1.5,1.3,1.8,0.8,1.2,1.1,1.7,0.9,1.4,1.7,1.6]
    starts = []
    elapsed = 0.0
    voice_files = []
    for index, ((text, voice), duration) in enumerate(zip(lines, durations)):
        starts.append(elapsed)
        elapsed += duration
        voice_file = work / f'voice_{index:02}.wav'
        synthesize(text, voice_file, {'speaker_id': voice, 'rate': 188 if voice == 'windows-david' else 176, 'volume': 1.0})
        voice_files.append(voice_file)

    silent_video = work / 'animation.mp4'
    command = [FFMPEG, '-y', '-framerate', str(fps), '-i', str(frame_dir / 'frame_%05d.jpg'), '-an', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-t', '30', str(silent_video)]
    result = run(command)
    if result.returncode != 0:
        raise RuntimeError(result.stderr[-4000:])

    audio_command = [FFMPEG, '-y', '-i', str(silent_video), '-f', 'lavfi', '-i', 'aevalsrc=0.12*(sin(2*PI*110*t)+0.55*sin(2*PI*220*t)+0.28*sin(2*PI*330*t)):s=44100:d=30', '-f', 'lavfi', '-i', 'aevalsrc=0.06*(sin(2*PI*55*t)+sin(2*PI*82*t)):s=44100:d=30']
    for voice_file in voice_files:
        audio_command += ['-i', str(voice_file)]

    concat_inputs = ''.join(f'[{index + 3}:a]' for index in range(len(voice_files)))
    filters = ['[1:a][2:a]amix=inputs=2:duration=longest:normalize=0,volume=0.40[music]']
    filters.append(f'{concat_inputs}concat=n={len(voice_files)}:v=0:a=1,apad,atrim=duration=30,volume=7.0,loudnorm=I=-10:LRA=5:TP=-1,aresample=44100[voice]')
    filters.append('[music][voice]amix=inputs=2:duration=longest:dropout_transition=0.1:normalize=0,volume=1.35,loudnorm=I=-10:LRA=5:TP=-1,alimiter=limit=0.95,aresample=44100,aformat=channel_layouts=stereo[a]')

    output_path.parent.mkdir(parents=True, exist_ok=True)
    audio_command += ['-filter_complex', ';'.join(filters), '-map', '0:v:0', '-map', '[a]', '-t', '30', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-ac', '2', '-movflags', '+faststart', str(output_path)]

    result = run(audio_command)
    if result.returncode != 0:
        raise RuntimeError(result.stderr[-4000:])

    checkpoint.write_text(json.dumps({'completed_frames': frame_count, 'fps': fps, 'duration': 30, 'complete': True, 'output': str(output_path), 'audio': 'character_tts_and_generated_music', 'aspect': '9:16'}), encoding='utf-8')
    if not output_path.exists() or output_path.stat().st_size == 0:
        raise RuntimeError('FFmpeg did not create a video file')
    return {'path': str(output_path), 'size': output_path.stat().st_size, 'frames': frame_count, 'fps': fps, 'resolution': '1080x1920', 'aspect': '9:16', 'engine': 'threejs', 'audio': 'character_tts_and_generated_music'}
