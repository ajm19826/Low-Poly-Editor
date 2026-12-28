from datetime import timedelta


def srt_timestamp(seconds: float) -> str:
    delta = timedelta(seconds=max(0.0, seconds))
    total = int(delta.total_seconds())
    millis = int(round((delta.total_seconds() - total) * 1000))
    hours, remainder = divmod(total, 3600)
    minutes, secs = divmod(remainder, 60)
    return f'{hours:02}:{minutes:02}:{secs:02},{millis:03}'


def scene_captions(plan: dict) -> str:
    entries = []
    cursor = 0.0
    index = 1
    for scene in plan.get('scenes', []):
        for character in scene.get('characters', []):
            text = character.get('dialogue', '').strip()
            if not text:
                continue
            duration = min(max(len(text) / 13.0, 1.5), float(scene['duration']) / max(1, len(scene['characters'])))
            entries.append(f'{index}\n{srt_timestamp(cursor)} --> {srt_timestamp(cursor + duration)}\n{text}\n')
            cursor += duration
            index += 1
        cursor = sum(float(item['duration']) for item in plan['scenes'][:plan['scenes'].index(scene) + 1])
    return '\n'.join(entries)
