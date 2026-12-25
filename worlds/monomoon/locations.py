from typing import Dict, Tuple

from BaseClasses import Location

from .constants import GAME_NAME, pickups_csv, checkpoints_csv

CRYSTAL_LOCATIONS: Dict[str, Tuple[int,str]] = {
    'GreenCrystalTiles': (8005, 'Green Crystal Generator'),
    'BlueCrystalTiles': (8006, 'Blue Crystal Generator'),
    'YellowCrystalTiles': (8007, 'Yellow Crystal Generator')
}

location_name_to_id: Dict[str, int] = {}
checkpoints:  Dict[str, int] = {}
pickup_locations:  Dict[str, int] = {}
custom_locations:  Dict[str, int] = {}

for row in pickups_csv:
    id, _, loc_name = row
    id = int(id)
    location_name_to_id[loc_name] = id
    pickup_locations[loc_name] = id

for row in checkpoints_csv:
    id, _, loc_name = row
    id = int(id)
    location_name_to_id[loc_name] = id
    checkpoints[loc_name] = id

for i in range(9):
    loc_name = f'Wand Trial Puzzle {i+1}'
    id = 9000 + i
    location_name_to_id[loc_name] = id
    custom_locations[loc_name] = id

class MonomoonLocation(Location):
    game = GAME_NAME


