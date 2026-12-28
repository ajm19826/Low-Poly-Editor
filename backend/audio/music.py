import math
import wave
from pathlib import Path


def generate_music(output_path: Path, duration: float = 30.0, mood: str = 'energetic', sample_rate: int = 44100) -> dict:
    tempo_bpm = 128 if mood in ('energetic', 'comedy') else 92
    beats = tempo_bpm / 60.0
    output_path.parent.mkdir(parents=True, exist_ok=True)
    chord_roots = [220.0, 261.6256, 196.0, 329.6276]
    with wave.open(str(output_path), 'wb') as output:
        output.setnchannels(2)
        output.setsampwidth(2)
        output.setframerate(sample_rate)
        frames = bytearray()
        for index in range(int(duration * sample_rate)):
            t = index / sample_rate
            beat_phase = (t * beats) % 1.0
            chord = chord_roots[int(t * beats / 4) % len(chord_roots)]
            bass = math.sin(2 * math.pi * chord / 2 * t) * 0.20
            melody = math.sin(2 * math.pi * chord * 2 * t) * 0.10
            kick = 0.32 * math.exp(-beat_phase * 12) * math.sin(2 * math.pi * (55 - 35 * beat_phase) * t)
            hat_phase = (t * beats * 2) % 1.0
            hat = (0.035 if hat_phase < 0.08 else 0.0) * math.sin(2 * math.pi * 5000 * t)
            left = max(-0.95, min(0.95, bass + melody + kick + hat))
            right = max(-0.95, min(0.95, bass + melody * 0.96 + kick + hat * 0.85))
            frames.extend(int(left * 32767).to_bytes(2, 'little', signed=True))
            frames.extend(int(right * 32767).to_bytes(2, 'little', signed=True))
        output.writeframes(frames)
    return {'path': str(output_path), 'duration': duration, 'mood': mood, 'engine': 'procedural-local', 'size': output_path.stat().st_size}


def generate_sfx(output_path: Path, kind: str = 'whoosh', duration: float = 0.8) -> dict:
    sample_rate = 44100
    with wave.open(str(output_path), 'wb') as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(sample_rate)
        frames = bytearray()
        for index in range(int(duration * sample_rate)):
            t = index / sample_rate
            progress = t / duration
            if kind == 'footstep':
                sample = 0.40 * math.sin(2 * math.pi * 75 * t) * math.exp(-progress * 8)
            elif kind == 'impact':
                sample = 0.65 * math.sin(2 * math.pi * (90 - 50 * progress) * t) * math.exp(-progress * 7)
            else:
                sample = 0.20 * math.sin(2 * math.pi * (300 + progress * 1400) * t) * math.exp(-progress * 3)
            frames.extend(int(max(-1, min(1, sample)) * 32767).to_bytes(2, 'little', signed=True))
        output.writeframes(frames)
    return {'path': str(output_path), 'duration': duration, 'kind': kind, 'engine': 'procedural-local'}
