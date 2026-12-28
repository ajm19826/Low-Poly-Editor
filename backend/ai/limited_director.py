from backend.director.schemas import ScenePlan


def generate_limited_plan(prompt: str, title: str) -> dict:
    topic = prompt.strip() or 'an unexpected school adventure'
    scenes = [
        ScenePlan(scene_id='scene_001', duration=8, environment='school_hallway', lighting='bright_daylight', camera={'shot': 'wide', 'movement': 'slow_push_in'}, characters=[{'character_id': 'narrator', 'position': [0, 0, 0], 'action': 'idle', 'expression': 'welcoming', 'dialogue': f'Here begins {title}, a story about {topic}.'}], sound_effects=['room_tone'], transition='fade'),
        ScenePlan(scene_id='scene_002', duration=12, environment='school_hallway', lighting='bright_daylight', camera={'shot': 'medium', 'movement': 'pan'}, characters=[{'character_id': 'hero', 'position': [-1, 0, 1], 'action': 'walk_forward', 'expression': 'confused', 'dialogue': 'I had no idea today would get this strange.'}], sound_effects=['footsteps'], transition='cut'),
        ScenePlan(scene_id='scene_003', duration=10, environment='government_building', lighting='dramatic_evening', camera={'shot': 'close_up', 'movement': 'quick_push_in'}, characters=[{'character_id': 'hero', 'position': [0, 0, 0], 'action': 'surprised_reaction', 'expression': 'shocked', 'dialogue': 'Wait... am I really in charge now?'}, {'character_id': 'friend', 'position': [2, 0, 0], 'action': 'pointing', 'expression': 'amused', 'dialogue': 'That is probably going to be a problem.'}], sound_effects=['comedic_hit'], transition='cut'),
    ]
    return {
        'title': title,
        'mode': 'limited_local',
        'characters': [
            {'character_id': 'narrator', 'name': 'Narrator', 'voice': 'narrator-calm'},
            {'character_id': 'hero', 'name': 'Hero', 'voice': 'teen-energetic'},
            {'character_id': 'friend', 'name': 'Friend', 'voice': 'young-friendly'},
        ],
        'scenes': [scene.model_dump() for scene in scenes],
    }
