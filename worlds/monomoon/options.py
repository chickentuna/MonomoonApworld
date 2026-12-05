from dataclasses import dataclass

from Options import OptionCounter, PerGameCommonOptions, DefaultOnToggle, Choice, Range, Toggle, Visibility
from .items import TRAP_NAMES

class Goal(Choice):
    """
    - **Fix Moon:** Collect the four moon fragment items and fix the moon.
    - **The End**: Collect all emblems and complete the crown constellation.
    - **Full Moon:** Collect all relics and dragon egg orbs and birth the dragon.
    """
    display_name = "Goal"
    option_fix_moon = 0
    option_the_end = 1
    option_full_moon = 2
    
    default = 0

class RandomStartLocation(DefaultOnToggle):
    """TODO: Pick a random checkpoint as your start location if it can garantee world completion."""
    display_name = "Random Start Location"
    visibility = Visibility.none

class ShuffleAbilities(DefaultOnToggle):
    """Adds knowledge-gated movement mechanics into the pool. These include:
        - Rolling (can be progressive to unlock bonking off walls and smashing cracks)
        - Dizzy
        - Sleep
        - Floating
        - Frame lock
        - Extended bounds
    """
    display_name = "Shuffle movement abilities"

class CheckpointSanity(DefaultOnToggle):
    """Each checkpoint is a location.
    """
    display_name = "Checkpointsanity"

class MoonScriptOnly(Toggle):
    """Archipelago popups are all written in the game's alphabet. Non-alpha falls back on regular font.
    """
    display_name = "Moon script only"

class StartWithMap(DefaultOnToggle):
    """ Removes the map item from the pool so you can fast travel from the start
    """
    display_name = "Start with map"

class ProgressiveRoll(DefaultOnToggle):
    """ Adds three Progressive Roll items to the pool. One unlocks rolling, the next unlocks bonking off a wall, the third unlocks smashing breakable walls.
    Has no effect if "Shuffle movement abilities" is off.
    """
    display_name = "Progressive roll"


class TrapPercentage(Range):
    """Replaces junk items with traps, at the specified rate."""
    display_name = "Trap Percentage"
    range_start = 0
    range_end = 100
    default = 20

class RandomizePuzzles(DefaultOnToggle):
    """ Randomize the solution for the Castle Power Switch.
    TODO: Engineer's tower, wand trial, melodies"""
    display_name = "Randomize puzzle solutions"

class TrapWeights(OptionCounter):
    """Specify the distribution of traps that should be placed into the pool.

    If you don't want a specific type of trap, set the weight to zero.
    """
    display_name = "Trap Weights"
    valid_keys = TRAP_NAMES
    min = 0
    default = {trap_name: 1 for trap_name in TRAP_NAMES}

@dataclass
class MonomoonOptions(PerGameCommonOptions):
    goal: Goal
    moon_script_only: MoonScriptOnly
    start_with_map: StartWithMap
    random_start_location: RandomStartLocation
    shuffle_abilities: ShuffleAbilities
    checkpoint_sanity: CheckpointSanity
    progressive_roll: ProgressiveRoll
    trap_percentage: TrapPercentage
    trap_weights: TrapWeights
    randomize_puzzles: RandomizePuzzles