from pydantic import BaseModel, Field


class TimelineAction(BaseModel):
    start: float = Field(ge=0)
    duration: float = Field(gt=0)
    character_id: str
    action: str = 'idle'
    expression: str = 'neutral'
    dialogue: str = ''


class TimelineShot(BaseModel):
    start: float = Field(ge=0)
    duration: float = Field(gt=0)
    shot: str = 'medium'
    camera_movement: str = 'static'
    transition: str = 'cut'


class Timeline(BaseModel):
    fps: int = Field(default=30, ge=24, le=60)
    resolution: str = '1080x1920'
    shots: list[TimelineShot] = Field(default_factory=list)
    actions: list[TimelineAction] = Field(default_factory=list)
    music_mood: str = 'energetic'
    sfx: list[dict] = Field(default_factory=list)


def build_timeline(plan: dict, fps: int = 30) -> dict:
    shots = []
    actions = []
    sfx = []
    cursor = 0.0
    for scene_index, scene in enumerate(plan.get('scenes', [])):
        duration = float(scene.get('duration', 3.0))
        camera = scene.get('camera', {})
        shots.append(TimelineShot(start=cursor, duration=duration, shot=camera.get('shot', 'medium'), camera_movement=camera.get('movement', 'static'), transition=scene.get('transition', 'cut')).model_dump())
        for character in scene.get('characters', []):
            actions.append(TimelineAction(start=cursor, duration=max(0.6, duration / max(1, len(scene.get('characters', [])))), character_id=character.get('character_id', 'character'), action=character.get('action', 'idle'), expression=character.get('expression', 'neutral'), dialogue=character.get('dialogue', '')).model_dump())
        for effect in scene.get('sound_effects', []):
            sfx.append({'start': cursor, 'kind': effect, 'duration': 0.8})
        cursor += duration
    timeline = Timeline(fps=fps, shots=shots, actions=actions, sfx=sfx, music_mood=plan.get('music_mood', 'energetic'))
    return timeline.model_dump()
