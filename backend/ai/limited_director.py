import hashlib
import re

from backend.director.schemas import ScenePlan


def generate_limited_plan(prompt: str, title: str) -> dict:
    topic = re.sub(r'\s+', ' ', prompt.strip()) or 'an unusual everyday mystery'
    seed = int(hashlib.sha256((topic + '|' + title).encode()).hexdigest()[:8], 16)
    lower_topic = topic.lower()
    if 'dog' in lower_topic or 'puppy' in lower_topic:
        story = [
            ('A neighborhood dog arrives at the curb as if he has already seen tomorrow.', 'looking_around', 'curious', 'wide', 'slow_push_in'),
            ('He studies the address on one small envelope and slips it into his mouth.', 'walking', 'determined', 'medium', 'tracking'),
            ('The first obstacle is a runaway skateboard speeding toward the sidewalk.', 'running', 'determined', 'low_angle', 'tracking'),
            ('He hops over it, loses the envelope, and watches it slide into a grocery cart.', 'surprised_reaction', 'shocked', 'close_up', 'quick_push_in'),
            ('Now the cart is rolling downhill with the delivery and the dog in pursuit.', 'running', 'determined', 'low_angle', 'fast_push'),
            ('A shopper finally notices the situation and opens a bag of food.', 'pointing', 'confused', 'over_the_shoulder', 'pan'),
            ('The dog takes the bait, circles the cart, and catches the rolling package.', 'wave', 'amused', 'medium', 'tracking'),
            ('Then he realizes the address belongs to the same house he started beside.', 'listening', 'shocked', 'close_up', 'quick_push_in'),
            ('The dog tries to walk away normally while everyone watches him.', 'walking', 'determined', 'wide', 'slow_zoom'),
            ('One neighbor accepts the package and hands him a tiny red delivery vest.', 'waving', 'amused', 'medium', 'static'),
            ('By sunset, there is a queue of people waiting for the new delivery service.', 'looking_around', 'curious', 'high_angle', 'tilt'),
            ('The dog opens his own first bill and immediately chews it.', 'laugh', 'amused', 'close_up', 'quick_push_in'),
        ]
    elif 'bus' in lower_topic or 'umbrella' in lower_topic:
        story = [
            ('A city bus opens its doors and one passenger leaves behind a bright umbrella.', 'looking_around', 'curious', 'wide', 'slow_push_in'),
            ('The driver picks it up, expects to return it, and finds three more behind a seat.', 'walking', 'confused', 'medium', 'tracking'),
            ('At the next stop, an umbrella floats into the bus by itself.', 'surprised_reaction', 'shocked', 'close_up', 'quick_push_in'),
            ('Soon every person on board is holding an umbrella that belongs to somebody else.', 'pointing', 'frustrated', 'over_the_shoulder', 'pan'),
            ('The route turns into a rescue mission for one very wet suitcase.', 'running', 'determined', 'low_angle', 'fast_push'),
            ('The suitcase opens, and dozens of tiny umbrellas unfold at the same time.', 'surprised_reaction', 'shocked', 'high_angle', 'tilt'),
            ('The driver pulls the emergency stop because the ceiling is now a rainstorm.', 'wave', 'amused', 'medium', 'tracking'),
            ('Passengers begin swapping umbrellas according to impossible little labels.', 'listening', 'curious', 'over_the_shoulder', 'pan'),
            ('The final umbrella leads the bus to a stranded dog in the pouring rain.', 'running', 'determined', 'low_angle', 'tracking'),
            ('Everyone reaches out, but the dog chooses the ugliest umbrella in the pile.', 'surprised_reaction', 'amused', 'close_up', 'quick_push_in'),
            ('The bus arrives with every lost umbrella claimed except one.', 'waving', 'curious', 'wide', 'slow_zoom'),
            ('It belongs to the bus, and somehow it has been waiting for this moment.', 'laugh', 'amused', 'medium', 'static'),
        ]
    elif 'museum' in lower_topic or 'key' in lower_topic:
        story = [
            ('A museum guard discovers that one tiny key is missing from every display case.', 'looking_around', 'curious', 'wide', 'slow_push_in'),
            ('She opens the lost-key drawer and finds the key hiding in a different century.', 'walking', 'confused', 'medium', 'tracking'),
            ('The key leaps across the map as if it knows which room comes next.', 'running', 'determined', 'low_angle', 'tracking'),
            ('She grabs a velvet rope and follows it through a silent prehistoric hall.', 'grabbing', 'determined', 'close_up', 'quick_push_in'),
            ('A plaster dinosaur suddenly turns toward the key with surprising interest.', 'surprised_reaction', 'shocked', 'high_angle', 'tilt'),
            ('The guard follows the key into a room that was not on any museum map.', 'running', 'determined', 'wide', 'tracking'),
            ('A second guard arrives, but the key has already unlocked a tiny door.', 'pointing', 'confused', 'over_the_shoulder', 'pan'),
            ('The door opens onto the museum courtyard in the middle of a snowstorm.', 'waving', 'shocked', 'low_angle', 'fast_push'),
            ('They run for the gate while every exhibit follows the key by shadow.', 'running', 'determined', 'medium', 'tracking'),
            ('The guard drops the key, and it rolls into a stranger wearing a museum badge.', 'dropping', 'surprised', 'close_up', 'quick_push_in'),
            ('The badge opens in three directions, revealing the key is the ticket home.', 'turning', 'amused', 'wide', 'slow_zoom'),
            ('By closing time, the key is missing again, and nobody has stopped looking.', 'laugh', 'amused', 'medium', 'static'),
        ]
    elif 'observatory' in lower_topic or 'backyard' in lower_topic:
        story = [
            ('A backyard telescope wakes up and points toward a night that does not exist.', 'looking_around', 'curious', 'wide', 'slow_push_in'),
            ('The neighbor climbs the ladder and sees an office building among the stars.', 'climbing', 'confused', 'medium', 'tracking'),
            ('The telescope lens opens like a door and pulls the ladder closer.', 'grabbing', 'determined', 'close_up', 'quick_push_in'),
            ('A tiny astronomer steps out and asks whether anyone brought a flashlight.', 'surprised_reaction', 'shocked', 'low_angle', 'fast_push'),
            ('The neighbor turns the telescope, and the backyard becomes an alien parking lot.', 'turning', 'determined', 'high_angle', 'tilt'),
            ('One of the visitors is holding a return ticket for Monday morning.', 'pointing', 'curious', 'over_the_shoulder', 'pan'),
            ('They run toward the telescope while meteors become falling garden hoses.', 'running', 'determined', 'wide', 'tracking'),
            ('The astronaut drops the ticket, and it floats straight into the grill.', 'dropping', 'shocked', 'close_up', 'quick_push_in'),
            ('The neighbor catches the ticket with a marshmallow fork and dives through the lens.', 'grabbing', 'determined', 'medium', 'fast_push'),
            ('Everyone lands back in the yard before the next meteorite is launched.', 'surprised_reaction', 'amused', 'low_angle', 'tracking'),
            ('The telescope rotates once more and politely points toward the house.', 'turning', 'curious', 'wide', 'slow_zoom'),
            ('The backyard is ordinary again, except the moon owes it a flashlight.', 'laugh', 'amused', 'close_up', 'quick_push_in'),
        ]
    else:
        story = [
            (beat[0], beat[1], beat[2], beat[3], beat[4]) for beat in [
                ('The first strange detail appears almost without warning.', 'looking_around', 'curious', 'wide', 'slow_push_in'),
                ('The main character notices the problem and decides to investigate.', 'walking', 'determined', 'medium', 'tracking'),
                ('A familiar place suddenly feels like an impossible obstacle course.', 'looking_around', 'surprised', 'high_angle', 'tilt'),
                ('They try the sensible approach, but it produces a more ridiculous result.', 'pointing', 'frustrated', 'over_the_shoulder', 'pan'),
                ('One fast decision turns the small problem into a much bigger one.', 'running', 'determined', 'low_angle', 'fast_push'),
                ('The next consequence arrives just before anyone can explain it.', 'surprised_reaction', 'shocked', 'close_up', 'quick_push_in'),
                ('They improvise with the nearest object and make everything stranger.', 'wave', 'amused', 'medium', 'tracking'),
                ('Someone else appears and reacts to the increasingly bad plan.', 'listening', 'confused', 'over_the_shoulder', 'pan'),
                ('The character picks up speed as the situation gets completely out of control.', 'running', 'determined', 'low_angle', 'tracking'),
                ('A sudden reveal changes what the character thought was happening.', 'surprised_reaction', 'shocked', 'close_up', 'quick_push_in'),
                ('The unexpected escape attempt works badly and creates the final consequence.', 'waving', 'frustrated', 'wide', 'slow_zoom'),
                ('The punchline is that one tiny detail was responsible for the entire adventure.', 'laugh', 'amused', 'medium', 'static'),
            ]
        ]
    environments = [
        ('city_street', 'warm_evening'),
        ('school_classroom', 'bright_daylight'),
        ('park', 'golden_hour'),
        ('office', 'cool_fluorescent'),
        ('residential_neighborhood', 'soft_afternoon'),
        ('restaurant', 'warm_evening'),
        ('science_museum', 'dramatic_evening'),
    ]
    names = [('Mira', 'calm curious student'), ('Theo', 'energetic observant friend'), ('June', 'wry older neighbor')]
    hero_name = names[(seed + 1) % len(names)][0]
    friend_name = names[(seed + 2) % len(names)][0]
    opening = f'Here is the moment {topic} stopped being ordinary.'
    scenes = []
    for i, beat in enumerate(story):
        narration, action, expression, shot, movement = beat
        environment, lighting = environments[(seed + i * 2) % len(environments)]
        if 'museum' in lower_topic or 'key' in lower_topic:
            environment, lighting = ('science_museum', 'dramatic_evening') if i % 2 == 0 else ('residential_neighborhood', 'warm_evening')
        elif 'observatory' in lower_topic or 'backyard' in lower_topic:
            environment, lighting = ('park', 'night_sky') if i % 2 == 0 else ('residential_neighborhood', 'night_sky')
        if i == 0:
            text = f'{opening} {narration}'
            character_id = 'hero'
        elif i in (3, 7):
            text = narration
            character_id = 'friend'
        else:
            text = narration
            character_id = 'hero'
        duration = 3.0 + (((seed + i * 3) % 5) - 2) * 0.14
        duration = round(max(2.1, min(4.3, duration)), 2)
        scene = ScenePlan(
            scene_id=f'scene_{i + 1:03}',
            duration=duration,
            environment=environment,
            lighting=lighting,
            camera={'shot': shot, 'movement': movement},
            characters=[{
                'character_id': character_id,
                'position': [(-1.2 if i % 2 == 0 else 1.2), 0.0, 2.0 + i * 0.18],
                'rotation': [0.0, 3.14 if i % 2 == 0 else 0.0, 0.0],
                'action': action,
                'expression': expression,
                'dialogue': '',
            }],
            sound_effects=['whoosh' if i == 0 else ('comedic_hit' if i in (5, 11) else 'footsteps')],
            transition='hard_cut' if i else 'fade',
            narration=text,
            caption=text,
        )
        scenes.append(scene)

    return {
        'title': title,
        'mode': 'limited_local',
        'topic': topic,
        'story_engine': 'narrator_driven',
        'characters_generally_speak': False,
        'music_mood': ['energetic', 'mysterious', 'warm', 'educational'][seed % 4],
        'characters': [
            {'character_id': 'hero', 'name': hero_name, 'voice': 'piper-amy', 'description': 'consistent main character', 'appearance': {'species': 'dog' if 'dog' in lower_topic or 'puppy' in lower_topic else ('bus_driver' if 'bus' in lower_topic or 'umbrella' in lower_topic else 'human'), 'clothing': ['coral', 'blue', 'gold'][seed % 3], 'hair': ['short', 'braided', 'curly'][seed % 3]}},
            {'character_id': 'friend', 'name': friend_name, 'voice': 'piper-ryan', 'description': 'occasional reacting character', 'appearance': {'clothing': ['teal', 'violet', 'green'][seed % 3], 'hair': ['swept', 'buzzed', 'bob'][seed % 3]}},
            {'character_id': 'narrator', 'name': 'Narrator', 'voice': 'piper-amy', 'description': 'primary consistent narrator'},
        ],
        'scenes': [scene.model_dump() for scene in scenes],
        'rendering': {'width': 1080, 'height': 1920, 'fps': 30, 'format': 'mp4', 'codec': 'h264'},
    }
