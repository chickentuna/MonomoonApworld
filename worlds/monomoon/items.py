from typing import Dict

from BaseClasses import Item, ItemClassification
from .constants import GAME_NAME, ORB_COLOURS, Goal, pickups_csv

FILLER_NAME = "Moon Dust"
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
    'Ability: Progressive Roll': 3
}

TRAPS = {
    13000: 'Trap: Drunk Moon',
    13001: 'Trap: Polymoon'
}
TRAP_NAMES = [name[len('Trap: '):] for name in TRAPS.values()]

item_name_to_id: Dict[str, int] = {
    FILLER_NAME: 1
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

PAGES_WITH_DIAMOND_WALL_CLUE = {
    'Page: Chest Diamonds Wall',
    'Page: Telescopes',
    'Page: Waterworks Water Wheel',
    'Page: Slide',
    'Page: Ending'
}


class MonomoonItem(Item):
    game = GAME_NAME

def classification(name: str, goals:set[str]) -> ItemClassification:
    for_full_moon = ItemClassification.progression if Goal.FULL_MOON in goals else ItemClassification.filler

    
    if name in ['Page: Castle Power Mechanism', 'Moon Fragment', 'Crown Emblem', 'Sky Emblem', 'Sea Emblem', 'Earth Emblem',
                'Dragon Egg Crack', 'Braziers', 'Castle Power']:
        return ItemClassification.progression
    if name in PAGES_WITH_DIAMOND_WALL_CLUE:
        return ItemClassification.progression
    if 'Page: Chest' in name:
        return ItemClassification.progression
    if name in ABILITIES.values():
        return ItemClassification.progression
    if name.endswith('Relic'):
        return for_full_moon
    for col in ORB_COLOURS:
        if name.startswith(f'{col} Orb'):
            return for_full_moon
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
}