import glob
import wave
from pathlib import Path

voice_dir = Path(r'D:\Coding Projects\Low Poly Editor\exports\.threejs-render\youtube-short-67-final')
voice_files = sorted(voice_dir.glob('voice_*.wav'))
output = voice_dir / 'raw-character-dialogue.wav'

with wave.open(str(output), 'wb') as output_wave:
    output_wave.setnchannels(1)
    output_wave.setsampwidth(2)
    output_wave.setframerate(44100)

    for voice_file in voice_files:
        with wave.open(str(voice_file), 'rb') as voice:
            frames = voice.readframes(voice.getnframes())
            if voice.getnchannels() == 1:
                output_wave.writeframes(frames)
            else:
                import array
                samples = array.array('h')
                samples.frombytes(frames)
                mono = array.array('h', samples[0::2])
                output_wave.writeframes(mono.tobytes())

print(output)
print(output.stat().st_size)
