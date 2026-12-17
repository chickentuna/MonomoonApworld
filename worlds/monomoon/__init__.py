import typing

from BaseClasses import Item, ItemClassification, Region, Tutorial
from Options import OptionError
from worlds.AutoWorld import WebWorld, World
from typing import Any

from .constants import GAME_NAME, pickups_csv, logic_json, Goal
from .items import CREATURES, FILLER_NAME, MECHANISMS, PROGRESSIVE_COUNT, TRAP_NAMES, MonomoonItem, classification, item_name_to_id, item_name_groups, ABILITIES
from .locations import MonomoonLocation, location_name_to_id, checkpoints
from .options import MonomoonOptions
from rule_builder.rules import Has, HasAll
import logging

USE_JSON_LOGIC = True

EVENT_NAME_REMAP = {
    'FixMoon': 'Fix Moon',
    'TheEnd': 'The End',
    'FullMoon': 'Full Moon'
}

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
    ut_can_gen_without_yaml = True

    def generate_early(self):
        # Universal Tracker yaml-less options
        re_gen_passthrough = getattr(self.multiworld, "re_gen_passthrough", {})
        if re_gen_passthrough and self.game in re_gen_passthrough:
            slot_data: dict[str, Any] = re_gen_passthrough[self.game]
            for key, value in slot_data.items():
                opt = getattr(self.options, key, None)
                if opt is not None:
                    setattr(self.options, key, opt.from_any(value))
            # Don't re-roll a start
            self.options.random_start_location.value = 0
                    
        if self.options.start_region.value and self.options.start_region.value in logic_json:
            self.origin_region_name = self.options.start_region.value

        if not self.options.goals:
            raise OptionError('You must pick at least one goal')

        if not self.options.random_start_location:
            return
        # Rando start
        logic = logic_json
        regions_with_spawnpoint = []
        for region_name in logic:
            spawnpoint_obj = logic[region_name].get('spawnpoint')
            if not spawnpoint_obj:
                continue
            spawnpoint: list[int] = spawnpoint_obj.get('pos')
            if spawnpoint and len(spawnpoint) >= 2:
                regions_with_spawnpoint.append(region_name)
        start_region = self.random.choice(regions_with_spawnpoint)
        self.origin_region_name = start_region


    def fill_slot_data(self):
        
        opts: dict[str, Any] = self.options.as_dict(
            "goals",
            "random_start_location",
            "shuffle_abilities",
            "checkpoint_sanity",
            "moon_script_only",
            "start_with_map",
            "progressive_roll",
            "randomize_puzzles"
        )

        extra: dict[str, Any] = {}
        if self.options.random_start_location:
            spawn = logic_json[self.origin_region_name]["spawnpoint"]["pos"]
            extra["spawn_x"] = int(spawn[0])
            extra["spawn_y"] = int(spawn[1])

        extra["apworld_version"] = self.world_version.as_simple_string()
        extra["start_region"] = self.origin_region_name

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
                self.unknown_items.add(args["item_name"])
                return true_rule
        return rule

    def create_regions_from(self, logic: dict) -> None:
        self.unknown_items = set()
        regions = {name: self.create_region(name) for name in logic}

        connection_names:set[str] = set()

        locations_in_json:set[str] = set()
        events_in_json:set[str] = set()
        self.known_items_and_events = list(item_name_to_id.keys())
        for region_name, data in logic.items():
            region = regions[region_name]
            for event in data.get("events", []):
                event_name: str = event['name']
                event_name = EVENT_NAME_REMAP.get(event_name, event_name)
                self.known_items_and_events.append(event_name)

        for region_name, data in logic.items():
            region = regions[region_name]
            for loc in data.get("locations", []):

                if loc["name"] not in self.location_name_to_id:
                    logger.error("Location name unknown: " + loc["name"])
                    continue
                
                # TODO: don't rely on checkpoints.csv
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
                event_name: str = event['name']
                event_name = EVENT_NAME_REMAP.get(event_name, event_name)
                if event_name == 'Full Moon' and Goal.FULL_MOON not in self.options.goals.value:
                    continue
                loc = self.add_event(region, event_name)
                self.set_rule(loc, self.rule_from_dict_with_unknown_item_filter(event["access_rule"]))
                events_in_json.add(event_name)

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

    def create_regions(self) -> None:
        self.create_regions_from(logic_json)

    def create_items(self) -> None:
        for row in pickups_csv:
            _, name, _ = row
            if name == "Map" and self.options.start_with_map.value:
                self.multiworld.push_precollected(self.create_item(name))
            else:
                self.multiworld.itempool.append(self.create_item(name))

        custom_items = []
        if self.options.shuffle_abilities.value:
            custom_items += ABILITIES.values()
            if self.options.progressive_roll:
                custom_items.remove("Ability: Roll")
            else:
                custom_items.remove("Ability: Progressive Roll")

        if self.options.shuffle_creatures.value:
            custom_items += CREATURES.values()
        if self.options.shuffle_mechanisms.value:
            custom_items += MECHANISMS.values()
            if self.options.split_crystal_tiles:
                custom_items.remove('Crystal Tiles')
            else:
                custom_items.remove('Blue Crystal Tiles')
                custom_items.remove('Green Crystal Tiles')
                custom_items.remove('Yellow Crystal Tiles')
        

        for name in custom_items:
            amount = PROGRESSIVE_COUNT.get(name, 1)
            for _ in range(amount):
                self.multiworld.itempool.append(self.create_item(name))

        my_item_count = len([_ for item in self.multiworld.itempool if item.player == self.player])
        my_location_count = len(self.multiworld.get_unfilled_locations(self.player))
        self.create_filler_items(my_location_count - my_item_count)
        if my_location_count < my_item_count:
            raise OptionError(f"Too many items ({my_item_count}) for not enough locations ({my_location_count}): difference of {my_item_count - my_location_count}")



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
        self.set_completion_rule(HasAll(*self.options.goals.value))
