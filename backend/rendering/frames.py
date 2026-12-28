from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def create_scene_frame(output_path: Path, scene: dict, width: int = 1280, height: int = 720, frame: int = 0) -> dict:
    image = Image.new('RGB', (width, height), '#10191b')
    draw = ImageDraw.Draw(image)
    sky = (16, 29, 32)
    ground = (45, 76, 67)
    draw.rectangle((0, 0, width, int(height * 0.72)), fill=sky)
    draw.polygon([(0, height), (0, int(height * 0.72)), (width, int(height * 0.72)), (width, height)], fill=ground)
    for x in range(-100, width + 100, 160):
        draw.polygon([(x, int(height * 0.72)), (x + 80, int(height * 0.48)), (x + 160, int(height * 0.72))], fill=(38, 62, 58))
    pulse = (frame % 30) / 30.0
    for index, character in enumerate(scene.get('characters', [])):
        cx = width // 2 + (index - (len(scene['characters']) - 1) / 2) * 260
        cy = int(height * 0.64)
        action = character.get('action', 'idle')
        bounce = int(pulse * 8) if action in ('talking', 'surprised_reaction', 'laughing') else 0
        cy -= bounce
        draw.polygon([(cx - 45, cy - 220), (cx + 35, cy - 235), (cx + 48, cy - 150), (cx - 48, cy - 150)], fill=(213, 170, 115))
        draw.polygon([(cx - 75, cy - 155), (cx + 75, cy - 155), (cx + 55, cy), (cx - 55, cy)], fill=(105, 191, 193))
        draw.ellipse((cx - 22, cy - 205, cx - 7, cy - 190), fill=(20, 33, 38))
        draw.ellipse((cx + 7, cy - 205, cx + 22, cy - 190), fill=(20, 33, 38))
        dialogue = character.get('dialogue', '')
        if dialogue:
            font = ImageFont.load_default()
            box = draw.textbbox((0, 0), dialogue, font=font)
            tw = box[2] - box[0]
            left = max(20, cx - tw // 2 - 12)
            draw.rounded_rectangle((left, 20, min(width - 20, left + tw + 24), 75), radius=12, fill=(10, 17, 19))
            draw.text((left + 12, 36), dialogue[:90], fill='#FFD900', font=font, stroke_width=2, stroke_fill='#000000')
    output_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(output_path, 'PNG')
    return {'path': str(output_path), 'width': width, 'height': height}
