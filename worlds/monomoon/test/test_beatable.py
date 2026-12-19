from test.bases import WorldTestBase
from worlds.monomoon.test import MonomoonTestBase
from Options import OptionError
from ..constants import logic_json
from ..options import CheckpointSanity, Goals, MonomoonOptions, ShuffleAbilities, ShuffleCreatures, ShuffleMechanisms, StartWithMap, ProgressiveRoll, RandomStartLocation
from Fill import distribute_items_restrictive

class TestTooManyShuffles(MonomoonTestBase):
    options = {
        "shuffle_abilities": True,
        "shuffle_mechanisms": True,
        "shuffle_creatures": True,
        "progressive_roll": True,
        "split_crystal_tiles": True,
        "checkpoint_sanity": False,
        "start_with_map": False,
        "random_start_location": False,
        "goals": Goals.valid_keys
    }
    auto_construct = False
    def test_too_many_items_raises(self):
        with self.assertRaises(OptionError):
            self.world_setup()


class TestMax(MonomoonTestBase):
    
    options = {
        "shuffle_abilities": ShuffleAbilities.option_true,
        'shuffle_creatures': ShuffleCreatures.option_true,
        'shuffle_mechanisms': ShuffleMechanisms.option_true,
        "progressive_roll": ProgressiveRoll.option_true,
        "checkpoint_sanity": CheckpointSanity.option_true,
        "start_with_map": StartWithMap.option_false,
        "random_start_location": RandomStartLocation.option_false,
        "goals": Goals.valid_keys
    }

    #TODO: this isn't a test, move it to util scripts or something
    def test_print_percentage_of_beatable_per_region(self):
        return
        success_count = {}
        
        for region in logic_json:
            success_count[region] = 0
            for _ in range(10):
                try:
                    self.options["start_region"] = region
                    self.world_setup()
                    distribute_items_restrictive(self.multiworld)
                    self.world.post_fill()
                    
                    if self.multiworld.can_beat_game():
                        success_count[region] += 1
                except Exception:
                    pass

        regions = sorted(logic_json.keys(), key=lambda r: success_count[r])

        print('\n=== Success rates ===')
        for r in regions:
            print(f'{r}: {success_count[r] / 10:.0%}')
        print('=== Unknown items: ===')
        print('\n'.join(self.world.unknown_items))
        self.assertFalse(False)
