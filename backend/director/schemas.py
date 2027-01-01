from pydantic import BaseModel, Field


class CharacterDirection(BaseModel):
    character_id: str
    position: list[float] = Field(min_length=3, max_length=3)
    rotation: list[float] = Field(default=[0.0, 0.0, 0.0], min_length=3, max_length=3)
    action: str = 'idle'
    expression: str = 'neutral'
    dialogue: str = ''


class CameraDirection(BaseModel):
    shot: str = 'medium'
    movement: str = 'static'


class ScenePlan(BaseModel):
    scene_id: str
    duration: float = Field(gt=0, le=300)
    environment: str = 'school_hallway'
    lighting: str = 'bright_daylight'
    camera: CameraDirection = Field(default_factory=CameraDirection)
    characters: list[CharacterDirection] = Field(default_factory=list)
    sound_effects: list[str] = Field(default_factory=list)
    transition: str = 'cut'
    narration: str = ''
    caption: str = ''
    props: list[str] = Field(default_factory=list)
    visual_metaphor: str = ''
