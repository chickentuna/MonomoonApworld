from typing import Dict

from BaseClasses import Item, ItemClassification
from .constants import GAME_NAME, ORB_COLOURS, Goal, pickups_csv

FILLER_NAME:str = "Moon Dust"
PROGRESSIVE_ACORN_SQUIRREL:str = 'Progressive Acorns+Squirrels'

ABILITIES = {
    12000: 'Ability: Dizzy',
    12001: 'Ability: Sleep',
    12002: 'Ability: Roll',
    12003: 'Ability: Progressive Roll',
    12005: 'Ability: Self Infusion',
    12006: 'Ability: Frame Locking',
    12007: 'Ability: Extended Bounds'
}

PROGRESSIVE_COUNT = {
    'Ability: Progressive Roll': 3,
    PROGRESSIVE_ACORN_SQUIRREL: 2
}

TRAPS = {
    13000: 'Trap: Drunk Moon',
    13001: 'Trap: Polymoon',
    13002: 'Trap: Inverted Moon',
    13003: 'Trap: Earthquake'
}
TRAP_NAMES = [name[len('Trap: '):] for name in TRAPS.values()]


MECHANISMS = {
    10000: 'Pulleys',
    10001: 'Directional Blocks',
    10002: 'Bouncy Flowers',
    10003: 'Moon Crate',
    10004: 'Sliding Tiles',
    10005: 'Pull Down Platforms',
    10006: 'Acorns',
    10007: 'Blue Crystal Tiles',
    10008: 'Green Crystal Tiles',
    10009: 'Yellow Crystal Tiles',
    10010: 'Crystal Tiles',
    10011: 'Submarine',
    10012: 'Bubble Pumps',
    10013: 'Low Gravity Wands',
    10014: 'Repel Stones',
    10015: 'Spring Platforms',
    10016: 'Moonlight Platforms',
    10017: 'Rail Platforms',
    10018: 'Pipe Levers',
    10019: 'Swinging Hammers',
    10020: 'Mech'
}
CREATURES = {
    11000: 'Wind Blowers',
    11001: 'Box Crabs',
    11002: 'Grabbers',
    11003: 'Moles',
    11004: 'Porcupines',
    11005: 'Frogs',
    11006: 'Bumpers',
    11007: 'Grapplers',
    11008: 'Armadillos',
    11009: 'Goats',
    11010: 'LilyBads',
    11011: 'Worms',
    11012: 'Squirrels'
}

item_name_to_id: Dict[str, int] = {
    FILLER_NAME: 1,
    PROGRESSIVE_ACORN_SQUIRREL: 9000
}
for row in pickups_csv:
    id, name, _ = row
    id = int(id)
    if name not in item_name_to_id:
        # we consider orbs as 1 item, same for moon fragment, so we keep the first id in the list
        item_name_to_id[name] = id
for id in ABILITIES:
    item_name_to_id[ABILITIES[id]] = id
for id in TRAPS:
    item_name_to_id[TRAPS[id]] = id
for id in MECHANISMS:
    item_name_to_id[MECHANISMS[id]] = id
for id in CREATURES:
    item_name_to_id[CREATURES[id]] = id

PAGES_WITH_DIAMOND_WALL_CLUE = {
    'Page: Chest Diamonds Wall',
    'Page: Telescopes',
    'Page: Waterworks Water Wheel',
    'Page: Slide',
    'Page: Ending',
    'Page: Constellation Owl'
}


class MonomoonItem(Item):
    game = GAME_NAME

def classification(name: str, goals:set[str]) -> ItemClassification:
    for_full_moon = ItemClassification.progression if Goal.FULL_MOON in goals else ItemClassification.filler

    if name in ['Page: Engineers Tower', 'Page: Castle Power Mechanism', 'Page: Sky Dragon Puzzle Hint','Moon Fragment', 'Crown Emblem', 'Sky Emblem', 'Sea Emblem', 'Earth Emblem',
                'Dragon Egg Crack', 'Braziers', PROGRESSIVE_ACORN_SQUIRREL]:
        return ItemClassification.progression
    if name in PAGES_WITH_DIAMOND_WALL_CLUE:
            return ItemClassification.progression
    if 'Page: Chest' in name:
        return ItemClassification.progression
    if name in ABILITIES.values():
        return ItemClassification.progression
    if name in MECHANISMS.values():
            return ItemClassification.progression
    if name in CREATURES.values():
        return ItemClassification.progression
    if name.endswith('Relic'):
        return for_full_moon
    for col in ORB_COLOURS:
        if name.startswith(f'{col} Orb'):
            return ItemClassification.progression
    if name in ['Lyre', 'Map', 'Map Markers']:
        return ItemClassification.progression | ItemClassification.useful
    if name in ['Conch']:
        return ItemClassification.useful
    if name in TRAPS.values():
        return ItemClassification.trap

    return ItemClassification.filler

item_name_groups = {
    "Orbs": {"Yellow Orb", "Red Orb", 'Blue Orb', 'Green Orb'},
    "Pages": {name for name in item_name_to_id if name.startswith('Page: ')},
    "Relics": {name for name in item_name_to_id if not name.startswith('Page: ') and name.endswith('Relic')},
    "Emblems": {name for name in item_name_to_id if not name.startswith('Page: ') and name.endswith('Emblem')},
    "Abilities": {name for name in item_name_to_id if name.startswith('Ability:')},
    "Traps": {name for name in item_name_to_id if name.startswith('Trap:')},
    "Mechanisms": {name for name in item_name_to_id if name in MECHANISMS.values()},
    "Creatures": {name for name in item_name_to_id if name in CREATURES.values()},
}