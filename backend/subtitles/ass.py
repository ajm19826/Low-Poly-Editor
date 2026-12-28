def ass_content(plan: dict) -> str:
    header = '''[Script Info]\nTitle: Low Poly Studio\nScriptType: v4.00+\n
[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding1\nStyle: Default,Arial,48,&H0000D9FF,&H000000FF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,3,1,2,20,20,30,1\n
[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n'''
    cursor = 0.0
    events = []
    for scene in plan.get('scenes', []):
        for character in scene.get('characters', []):
            text = character.get('dialogue', '').strip()
            if text:
                duration = min(max(len(text) / 13.0, 1.5), float(scene['duration']))
                start = f'{int(cursor//3600):01}:{int((cursor%3600)//60):02}:{cursor%60:05.2f}'
                end = f'{int((cursor+duration)//3600):01}:{int(((cursor+duration)%3600)//60):02}:{(cursor+duration)%60:05.2f}'
                events.append(f'Dialogue: 0,{start},{end},Default,,0,0,0,,{text}')
                cursor += duration
        cursor = sum(float(item['duration']) for item in plan['scenes'][:plan['scenes'].index(scene) + 1])
    return header + '\n'.join(events)
