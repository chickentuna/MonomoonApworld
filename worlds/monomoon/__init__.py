import typing

from BaseClasses import Item, ItemClassification, Region, Tutorial
from Options import OptionError
from worlds.AutoWorld import WebWorld, World

from .constants import GAME_NAME, pickups_csv, logic_json, Goal
from .items import FILLER_NAME, PROGRESSIVE_COUNT, TRAP_NAMES, MonomoonItem, classification, item_name_to_id, item_name_groups, ABILITIES
from .locations import MonomoonLocation, location_name_to_id, pickup_locations, checkpoints, custom_locations
from .options import MonomoonOptions
from rule_builder.rules import Has, HasAll
import logging

USE_JSON_LOGIC = False

logger = logging.getLogger("Monomoon")
handler = logging.FileHandler("monomoon_logic.log", mode="w", encoding="utf-8")
handler.setFormatter(logging.Formatter("[%(name)s at %(asctime)s]: %(message)s"))
logger.addHandler(handler)
logger.setLevel(logging.DEBUG)

class MonomoonWeb(WebWorld):
    tutorials = [Tutorial(
        "Multiworld Setup Guide",
        "How to set up the MONOMOON randomizer.",
        "English",
        "setup_en.md",
        "setup/en",
        ["chickentuna", "XuaTheGrate"],
    )]



class MonomoonWorld(World):
    """In MONOMOON, the way forward is reserved for the knowing and the daring.
    Guided by moonlight, you’ll uncover hidden truths and wander through a tiny and mysterious open world."""

    game = GAME_NAME
    web = MonomoonWeb()
    options_dataclass = MonomoonOptions
    options: MonomoonOptions
    item_name_to_id = item_name_to_id
    location_name_to_id = location_name_to_id
    origin_region_name = 'START'
    item_name_groups = item_name_groups

    def generate_early(self):
        if not self.options.goals:
            raise OptionError('You must pick at least one goal')

        if not self.options.random_start_location:
            return
        # Rando start
        logic = logic_json
        regions_with_spawnpoint = []
        for region_name in logic:
            spawnpoint_obj = logic[region_name].get('Spawnpoint')
            if not spawnpoint_obj:
                continue
            spawnpoint: list[int] = spawnpoint_obj.get('pos')
            if spawnpoint and len(spawnpoint) >= 2:
                regions_with_spawnpoint.append(region_name)
        start_region = self.random.choice(regions_with_spawnpoint)
        self.origin_region_name = start_region


    def fill_slot_data(self):
        
        opts: dict[str, typing.Any] = self.options.as_dict(
            "goals",
            "random_start_location",
            "shuffle_abilities",
            "checkpoint_sanity",
            "moon_script_only",
            "start_with_map",
            "progressive_roll",
            "randomize_puzzles"
        )

        extra: dict[str,int] = {}
        if self.options.random_start_location:
            spawn = logic_json[self.origin_region_name]["Spawnpoint"]["pos"]
            extra["spawn_x"] = int(spawn[0])
            extra["spawn_y"] = int(spawn[1])
        

        return {
            **opts,
            **extra
        }

    def create_region(self, name) -> Region:
        region = Region(name, self.player, self.multiworld)
        self.multiworld.regions.append(region)
        return region

    def rule_from_dict_with_unknown_item_filter(self, rule: dict):
        return self.rule_from_dict(self.filter_out_unknown_items(rule))

    def filter_out_unknown_items(self, rule:dict):
        true_rule:dict = {
            "rule": "True_",
            "options": rule["options"],
            "args": {}
        }

        # recursively return rules with rewritten item_names/item_name args
        if "children" in rule:
            return {
                **rule,
                "children": [
                    self.filter_out_unknown_items(c) for c in rule["children"]
                ]
            }
        args = rule.get("args", {})

        # Replace False rules
        if rule["rule"] == "False_":
            return true_rule

        if "item_name" in args:
            if args["item_name"] and args["item_name"] not in self.known_items_and_events:
                return true_rule
        return rule

    def create_regions_from(self, json: dict) -> None:
        logic = logic_json
        
        regions = {name: self.create_region(name) for name in logic}

        connection_names:set[str] = set()

        locations_in_json:set[str] = set()
        events_in_json:set[str] = set()
        self.known_items_and_events = list(item_name_to_id.keys())
        for region_name, data in logic.items():
            region = regions[region_name]
            for event in data.get("events", []):
                self.known_items_and_events.append(event["name"])

        for region_name, data in logic.items():
            region = regions[region_name]
            for loc in data.get("locations", []):

                if loc["name"] not in self.location_name_to_id:
                    probable_cp = next((x for x in checkpoints.keys() if x.endswith(loc["name"])), None)
                    if not probable_cp:
                        probable_cp = next((x for x in self.location_name_to_id.keys() if x.replace(' ', '') == loc["name"].replace(' ', '')), None)

                    if probable_cp:
                        logger.debug(f"Replacing {loc["name"]} with: {probable_cp}")
                        loc["name"] = probable_cp
                    else:
                        logger.warning("Location name unknown: " + loc["name"])
                        continue
                
                if loc["name"] in checkpoints and not self.options.checkpoint_sanity:
                    logger.debug("Ignoring checkpoint: " + loc["name"])
                    continue

                location_id_from_json = loc["id"]
                location_id_from_csv = location_name_to_id.get(loc["name"])
                if location_id_from_json != location_id_from_csv:
                    logger.warning(f"id mismatch on location id: {location_id_from_json} vs {location_id_from_csv}")
                location = MonomoonLocation(self.player, loc["name"], loc["id"], region)
                region.locations.append(location)
                self.set_rule(location, self.rule_from_dict_with_unknown_item_filter(loc["access_rule"]))
                locations_in_json.add(loc["name"])

            for event in data.get("events", []):
                loc = self.add_event(region, event["name"])
                self.set_rule(loc, self.rule_from_dict_with_unknown_item_filter(event["access_rule"]))
                events_in_json.add(event["name"])

            for conn in data.get("connections", []):
                if conn["name"] in connection_names:
                    logger.warning("Duplicate connection detected: " + conn["name"])
                    continue
                connection_names.add(conn["name"])
                
                connects_to = conn["connects"]
                if connects_to not in regions:
                    logger.debug("Cannot make connection to: " + connects_to)
                    continue

                self.create_entrance(
                    region,
                    regions[connects_to],
                    self.rule_from_dict_with_unknown_item_filter(conn["access_rule"]),
                    name=conn["name"],
                )
        unspecified = self.create_region("unspecified")
        regions[self.origin_region_name].connect(unspecified)

        for name, loc_id in pickup_locations.items():
            if name not in locations_in_json:
                unspecified.locations.append(MonomoonLocation(self.player, name, loc_id, unspecified))
        if self.options.checkpoint_sanity.value:
            for name, loc_id in checkpoints.items():
                if name not in locations_in_json and self.options.checkpoint_sanity:
                    unspecified.locations.append(MonomoonLocation(self.player, name, loc_id, unspecified))
        
        # Ending events
        for name in ["Fix Moon", "The End", "Full Moon"]:
            if name not in events_in_json:
                self.add_event(unspecified, name)

    def create_regions(self) -> None:
        if USE_JSON_LOGIC:
            self.create_regions_from(logic_json)
        else:
            self.create_debug_regions()

    def create_debug_regions(self) -> None:
        entrance = self.create_region("START")
        everything = self.create_region("Everything")
        for name, loc_id in pickup_locations.items():
            everything.locations.append(MonomoonLocation(self.player, name, loc_id, everything))
        if self.options.checkpoint_sanity.value:
            for name, loc_id in checkpoints.items():
                everything.locations.append(MonomoonLocation(self.player, name, loc_id, everything))
        for name, loc_id in custom_locations.items():
            everything.locations.append(MonomoonLocation(self.player, name, loc_id, everything))

        entrance.connect(everything)

        # Events
        moon_region = self.get_region("Everything")
        shrine_region = self.get_region("Everything")
        statue_region = self.get_region("Everything")

        self.add_event(moon_region, "Fix Moon")
        self.add_event(shrine_region, "The End")
        self.add_event(statue_region, "Full Moon")


    def create_items(self) -> None:
        for row in pickups_csv:
            _, name, _ = row
            if name == "Map" and self.options.start_with_map.value:
                self.multiworld.push_precollected(self.create_item(name))
            else:
                self.multiworld.itempool.append(self.create_item(name))
        if self.options.shuffle_abilities.value:
            for id in ABILITIES:
                name = ABILITIES[id]
                amount = PROGRESSIVE_COUNT.get(name, 1)
                for _ in range(amount):
                    self.multiworld.itempool.append(self.create_item(name))

                
        my_item_count = len([_ for item in self.multiworld.itempool if item.player == self.player])
        my_location_count = len(self.multiworld.get_unfilled_locations(self.player))
        self.create_filler_items(my_location_count - my_item_count)



    def create_filler_items(self, item_difference):
        pool = self.multiworld.itempool
        if item_difference:
            trap_percentage = self.options.trap_percentage
            traps = int(item_difference * trap_percentage / 100.0)
            non_traps = item_difference - traps

            if non_traps:
                for i in range(0, non_traps):
                    pool.append(self.create_filler())

            if traps:
                total_weight = sum(self.options.trap_weights.values())

                if total_weight == 0:
                    raise OptionError("Sum of trap weights must be at least one.")

                trap_counts = {name: int(weight * traps / total_weight)
                               for name, weight in self.options.trap_weights.items()}

                trap_difference = traps - sum(trap_counts.values())
                if trap_difference > 0:
                    allowed_traps = [name for name in TRAP_NAMES if self.options.trap_weights[name] > 0]
                    for i in range(0, trap_difference):
                        trap_counts[allowed_traps[i % len(allowed_traps)]] += 1

                for name, count in trap_counts.items():
                    for i in range(0, count):
                        pool.append(self.create_item('Trap: ' + name))

    def get_filler_item_name(self) -> str:
        return FILLER_NAME

    def create_item(self, name: str) -> Item:
        return MonomoonItem(name, classification(name, self.options.goals.value), item_name_to_id[name], self.player)

    def add_event(self, region, name):
        loc = MonomoonLocation(self.player, name, None, region)
        loc.place_locked_item(MonomoonItem(
            name, ItemClassification.progression, None, self.player))
        region.locations.append(loc)
        return loc

    def set_rules(self) -> None:

        self.set_rule(self.get_location('Fruit Relic'), Has('Map'))
        self.set_rule(self.get_location('Mirror Relic'), HasAll('Map', 'Lyre', 'Map Markers', 'Map'))
        self.set_rule(self.get_location('Sea Dragon'), Has('Lyre'))
        self.set_rule(self.get_location('Castle Golden Quill'), HasAll('Lyre', 'Map Markers', 'Map'))
        self.set_rule(self.get_location('Swamp Quill (3,9)'), Has('Lyre'))
        self.set_rule(self.get_location('Swamp Blue Orb (4,11)'), HasAll('Lyre', 'Map Markers', 'Map'))
        self.set_rule(self.get_location('Sea Cave Red Orb (7,3)'), Has('Lyre'))
        
        # Eye room
        self.set_rule(self.get_location('Sea Cave Golden Quill (13,2)'), HasAll('Lyre', 'Map', 'Map Markers'))

        # Beyond City Entrance
        self.set_rule(self.get_location('City Quill (27,9)'), HasAll('Map Markers', 'Map'))
        self.set_rule(self.get_location('Caverns Green Orb (28,12)'), HasAll('Map Markers', 'Map'))
        self.set_rule(self.get_location('City Telescope'), HasAll('Map Markers', 'Map'))
        self.set_rule(self.get_location('Hourglass Relic'), HasAll('Map Markers', 'Map'))
        self.set_rule(self.get_location('City Red Orb (28,5)'), HasAll('Map Markers', 'Map'))
        self.set_rule(self.get_location('City Quill (27,3)'), HasAll('Map Markers', 'Map'))
        self.set_rule(self.get_location('City Red Orb (24,6)'), HasAll('Map Markers', 'Map'))
        self.set_rule(self.get_location('Catacombs Green Orb (23,7)'), HasAll('Map Markers', 'Map'))
        self.set_rule(self.get_location('City Quill (23,6)'), HasAll('Map Markers', 'Map'))
        self.set_rule(self.get_location('Conch'), HasAll('Map Markers', 'Map'))
        self.set_rule(self.get_location('Abyss Red Orb (17,2)'), HasAll('Map Markers', 'Map'))
        self.set_rule(self.get_location('Abyss Golden Quill (14,2)'), HasAll('Map Markers', 'Map'))
        self.set_rule(self.get_location('Catacombs Quill (25,8)'), HasAll('Map Markers', 'Map'))
        self.set_rule(self.get_location('Den Green Orb (23,13)'), HasAll('Map Markers', 'Map'))
        self.set_rule(self.get_location('Skull Relic'), HasAll('Map Markers', 'Map')) # needs torch

        # Not really necessary but can help
        self.set_rule(self.get_location('Castle Quill East'), Has('Page: Castle Power Mechanism'))

        # Beyond roof (need lyre for cube or map markers for torches)
        self.set_rule(self.get_location('Glade Yellow Orb (16,17)'), HasAll('Map Markers', 'Map') | Has('Lyre'))

        # Sky Ruins
        self.set_rule(self.get_location('Sky Ruins Quill (19,16)'), HasAll(
                "Sky Emblem",
                "Sea Emblem",
                "Earth Emblem",
                "Crown Emblem",
            )
        )

        # Endings

        self.set_rule(self.get_location("Fix Moon"), Has("Moon Fragment", 4) & (HasAll('Map Markers', 'Map') | Has('Lyre')))
        # Scales Relic
        self.set_rule(self.get_location('Scales Relic'), HasAll('Map Markers', 'Map', 'Fix Moon'))
        # Crown Emblem
        self.set_rule(self.get_location('Fix Moon Reward'), Has('Fix Moon'))

        self.set_rule(self.get_location("The End"), HasAll(
                "Sky Emblem",
                "Sea Emblem",
                "Earth Emblem",
                "Crown Emblem",
                "Lyre",
                "Map Markers",
                "Map",
                "Page: Chest Two-Button Door",
                "Page: Chest Repel Stone",
                "Page: Chest Diamonds Wall",
                "Page: Chest Ritual Bed",
            )
        )

        # Crown Relic
        self.set_rule(self.get_location('Complete Crown Constellation'), Has('The End'))
       
        if Goal.FULL_MOON in self.options.goals.value:
            self.set_rule(self.get_location("Full Moon"), Has('Skull Relic')
                & Has('Amulet Relic')
                & Has('Fruit Relic')
                & Has('Mirror Relic')
                & Has('Hourglass Relic')
                & Has('Wand Relic')
                & Has('Scales Relic')
                & Has('Crown Relic')
                & Has("Yellow Orb", 7)
                & Has("Green Orb", 7)
                & Has("Red Orb", 7)
                & Has("Blue Orb", 7)
                & Has("Map")
                & Has("Map Markers")
            )

        self.set_completion_rule(HasAll(*self.options.goals.value))
