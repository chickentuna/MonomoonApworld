from test.bases import WorldTestBase
from worlds.monomoon.test import MonomoonTestBase
from .. import MonomoonWorld
from ..options import CheckpointSanity, Goals, ShuffleAbilities, StartWithMap, ProgressiveRoll, RandomStartLocation

class TestUnreachable(MonomoonTestBase):
    options = {
        "checkpoint_sanity": CheckpointSanity.option_true,
        "goals": Goals.valid_keys,
        "start_with_map": StartWithMap.option_true,
        "random_start_location": RandomStartLocation.option_true,
        "shuffle_abilities": ShuffleAbilities.option_true,
        "progressive_roll": ProgressiveRoll.option_true
    }

    def test_print_unreachable(self):
        state = self.multiworld.get_all_state()
        unreachable = [
            r
            for r in self.multiworld.get_regions()
            if not r.can_reach(state)
        ]
        
        if unreachable:
            print('**UNREACHABLE**')
            print("\n".join(r.name for r in unreachable))
            print('***************')

        for region in unreachable:
            print(f"\n{region.name} is unreachable")
            if not region.entrances:
                print("  no entrance leads here")
            for entrance in region.entrances:
                parent_ok = entrance.parent_region.can_reach(state) if entrance.parent_region else True
                rule_ok = entrance.access_rule(state)
                text = entrance.access_rule.explain_str(state)
                if parent_ok:
                    print(f"  from {entrance.parent_region.name if entrance.parent_region else "<n/a>"}: parent reachable={parent_ok}, rule passes={rule_ok}, rule={text}")