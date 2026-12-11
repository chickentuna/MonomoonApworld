from dataclasses import dataclass
import json
from typing import List
import csv
import pkgutil


def read_file(path:str) -> str:
    stream = pkgutil.get_data(__name__, path)
    if stream:
        return stream.decode("utf-8-sig")
    raise FileNotFoundError(f'file not found (wtf?): {path} ')


# load from csv, copied from the google sheet
stream = read_file("data/pickups.csv")
pickups_csv: List[List[str]] = list(csv.reader(stream.splitlines(), delimiter='\t'))
stream = read_file("data/checkpoints.csv")
checkpoints_csv: List[List[str]] = list(csv.reader(stream.splitlines(), delimiter='\t'))
stream = read_file("data/output.json")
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

class Goal:
    FIX_MOON = 'Fix Moon'
    THE_END = 'The End'
    FULL_MOON = 'Full Moon'