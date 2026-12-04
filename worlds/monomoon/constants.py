from dataclasses import dataclass
import json
from typing import List
import csv
import pkgutil


# load from csv, copied from the google sheet
stream = pkgutil.get_data(__name__, "data/pickups.csv").decode("utf-8-sig")
pickups_csv: List[List[str]] = list(csv.reader(stream.splitlines(), delimiter='\t'))
stream = pkgutil.get_data(__name__, "data/checkpoints.csv").decode("utf-8-sig")
checkpoints_csv: List[List[str]] = list(csv.reader(stream.splitlines(), delimiter='\t'))
stream = pkgutil.get_data(__name__, "data/output.json").decode("utf-8-sig")
logic_json = json.loads(stream)

# cleanup json
for region_name, data in logic_json.items():    
    for loc in data.get("locations", []):
        loc["name"] = loc["name"].strip()
    for event in data.get("events", []):
        event["name"] = event["name"].strip()
    for conn in data.get("connections", []):
        conn["connects"] = conn["connects"].strip()






@dataclass
class RawCollectible:
    node_name: str
    ap_id: int

GAME_NAME = "MONOMOON"
MOON_PIECE_COUNT = 4
RELIC_COUNT = 8
ORB_COUNT_PER_COLOUR = 7
ORB_COLOURS = ['Red', 'Yellow', 'Blue', 'Green']
