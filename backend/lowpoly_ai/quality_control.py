from pathlib import Path
import json
import subprocess
import shutil


def probe_video(path: Path) -> dict:
    ffprobe = shutil.which('ffprobe')
    if not ffprobe or not path.exists():
        return {'valid': False, 'reason': 'ffprobe unavailable or video missing'}
    result = subprocess.run(
        [ffprobe, '-v', 'error', '-show_entries', 'stream=codec_name,width,height,r_frame_rate,duration,nb_frames,channels,sample_rate', '-of', 'json', str(path)],
        capture_output=True, text=True, timeout=60,
    )
    if result.returncode != 0:
        return {'valid': False, 'reason': result.stderr[-1000:]}
    streams = json.loads(result.stdout).get('streams', [])
    video = next((item for item in streams if item.get('codec_name') in ('h264', 'hevc')), {})
    audio = next((item for item in streams if item.get('channels') is not None), {})
    valid = (
        video.get('width') == 1080
        and video.get('height') == 1920
        and video.get('r_frame_rate') == '30/1'
        and int(video.get('nb_frames', 0) or 0) > 0
        and int(audio.get('channels', 0) or 0) >= 2
    )
    audio_report = {'present': bool(audio)}
    if audio:
        volume_result = subprocess.run(
            [shutil.which('ffmpeg'), '-v', 'info', '-i', str(path), '-map', '0:a:0', '-af', 'volumedetect', '-f', 'null', '-'],
            capture_output=True, text=True, timeout=60,
        ) if shutil.which('ffmpeg') else None
        if volume_result:
            text = volume_result.stderr
            mean_match = __import__('re').search(r'mean_volume:\s*(-?[\d.]+)\s*dB', text)
            peak_match = __import__('re').search(r'max_volume:\s*(-?[\d.]+)\s*dB', text)
            audio_report.update({
                'mean_db': float(mean_match.group(1)) if mean_match else None,
                'peak_db': float(peak_match.group(1)) if peak_match else None,
                'audible': bool(mean_match and float(mean_match.group(1)) > -50),
                'method': 'ffmpeg-volumedetect',
            })
    frame_result = subprocess.run(
        [shutil.which('ffmpeg'), '-v', 'info', '-i', str(path), '-vf', 'blackdetect=d=0.5:pix_th=0.10', '-an', '-f', 'null', '-'],
        capture_output=True, text=True, timeout=120,
    ) if shutil.which('ffmpeg') else None
    black_segments = []
    if frame_result:
        import re
        for match in re.findall(r'black_start:([\d.]+).*?black_end:([\d.]+).*?black_duration:([\d.]+)', frame_result.stderr):
            black_segments.append({'start': float(match[0]), 'end': float(match[1]), 'duration': float(match[2])})
    if audio_report.get('audible') is False:
        valid = False
    return {
        'valid': valid,
        'video': video,
        'audio': audio,
        'audio_validation': audio_report,
        'black_segments': black_segments,
        'visual_black_check': {'method': 'ffmpeg-blackdetect', 'segments': len(black_segments)},
        'duration_seconds': float(video.get('duration', 0) or 0),
        'method': 'ffprobe-stream-and-ffmpeg-audio-frame-validation',
    }


def evaluate_plan(plan: dict) -> dict:
    scenes = plan.get('scenes', [])
    shot_durations = [float(scene.get('duration', 0)) for scene in scenes]
    static_actions = {'idle', 'standing', 'talking', 'listening'}
    static_count = sum(
        1 for scene in scenes
        if scene.get('characters') and scene['characters'][0].get('action', 'idle') in static_actions
    )
    narration_coverage = sum(bool(scene.get('narration', '').strip()) for scene in scenes)
    checks = {
        'scene_count': len(scenes),
        'coherent_duration': 36.0 <= sum(shot_durations) <= 41.0,
        'shot_duration_range': bool(shot_durations) and all(2.1 <= duration <= 4.3 for duration in shot_durations),
        'narration_continuous': narration_coverage == len(scenes),
        'no_character_dialogue': all(not character.get('dialogue', '').strip() for scene in scenes for character in scene.get('characters', [])),
        'low_static_scene_count': static_count <= max(1, len(scenes) // 4),
        'fast_paced_shots': len(scenes) >= 9,
        'captions_present': sum(bool(scene.get('caption') or scene.get('narration')) for scene in scenes) == len(scenes),
        'character_actions_present': all(bool(scene.get('characters')) for scene in scenes),
        'camera_variety': len({scene.get('camera', {}).get('shot') for scene in scenes}) >= 2,
        'environment_variety': len({scene.get('environment') for scene in scenes}) >= 2,
    }
    checks['passed'] = all(checks[key] for key in checks if key != 'scene_count')
    checks['recommendations'] = []
    if not checks['captions_present']:
        checks['recommendations'].append('Add narration or caption text to every scene.')
    if not checks['camera_variety']:
        checks['recommendations'].append('Use at least two distinct shot types.')
    if not checks['environment_variety']:
        checks['recommendations'].append('Show at least two relevant environments.')
    if not checks['character_actions_present']:
        checks['recommendations'].append('Assign a character action to every scene.')
    return checks
