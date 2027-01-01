def ass_content(plan: dict) -> str:
    def wrap_caption(text: str, width: int = 24) -> str:
        words = text.split()
        lines = []
        current = []
        for word in words:
            candidate = ' '.join(current + [word])
            if len(candidate) > width and current:
                lines.append(' '.join(current))
                current = [word]
            else:
                current.append(word)
        if current:
            lines.append(' '.join(current))
        return '\\N'.join(lines[:3])

    header = '''[Script Info]\nTitle: Low Poly Studio\nScriptType: v4.00+\n
[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding1\nStyle: Default,Arial,44,&H0000D9FF,&H000000FF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,3,1,2,35,35,220,1\n
[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n'''
    cursor = 0.0
    events = []
    for scene in plan.get('scenes', []):
        narration = scene.get('narration', '').strip()
        if narration:
            duration = min(max(len(narration) / 15.0, 2.0), float(scene['duration']))
            start = f'{int(cursor//3600):01}:{int((cursor%3600)//60):02}:{cursor%60:05.2f}'
            end = f'{int((cursor+duration)//3600):01}:{int(((cursor+duration)%3600)//60):02}:{(cursor+duration)%60:05.2f}'
            events.append(f'Dialogue: 0,{start},{end},Default,,0,0,0,,{wrap_caption(narration)}')
        else:
            text = scene.get('caption', '').strip()
            if not text:
                for character in scene.get('characters', []):
                    text = character.get('dialogue', '').strip()
                    if text:
                        break
            if text:
                duration = min(max(len(text) / 13.0, 1.5), float(scene['duration']))
                start = f'{int(cursor//3600):01}:{int((cursor%3600)//60):02}:{cursor%60:05.2f}'
                end = f'{int((cursor+duration)//3600):01}:{int(((cursor+duration)%3600)//60):02}:{(cursor+duration)%60:05.2f}'
                events.append(f'Dialogue: 0,{start},{end},Default,,0,0,0,,{wrap_caption(text)}')
        cursor = sum(float(item['duration']) for item in plan['scenes'][:plan['scenes'].index(scene) + 1])
    return header + '\n'.join(events)
