from dataclasses import dataclass

from Options import FreeText, OptionCounter, OptionSet, PerGameCommonOptions, DefaultOnToggle, Choice, Range, StartInventoryPool, Toggle, Visibility
from .items import TRAP_NAMES
from .constants import Goal


class Goals(OptionSet):
    """
    Pick any combination of goals, they can all be performed independantly.
    - **Fix Moon:** Collect the four moon fragment items and fix the moon.
    - **Crown**: Collect all emblems, pots, chests, and fountains, then complete the crown constellation.
    - **Full Moon:** Collect all relics and 28 orbs and hatch the dragon.
    """
    valid_keys=[Goal.FIX_MOON, Goal.CROWN, Goal.FULL_MOON]
    display_name = 'Goal'
    default = { Goal.FIX_MOON }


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

class ShuffleMechanisms(DefaultOnToggle):
    """Adds traversal objects to the pool such as Pulleys, Bouncy Flowers, Repel Stones, Bubble Pumps, Submarine, Crystal Tiles, etc.
    Activating the Green/Blue/Yellow Crystal generators become locations.
    The Acorn item is replaced with a Progressive Acorns+Squirrels item if shuffle_creatures is also enabled.
    """
    auto_display_name = True

class ShuffleCreatures(Toggle):
    """TODO
    The Squirrels item is replaced with a Progressive Acorns+Squirrels item if shuffle_mechanisms is also enabled.
    """
    visibility = Visibility.none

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


class DisguiseTraps(Toggle):
    """Disguise in game trap sprites as other progression items. Look carefully to discern whether an item is a trap or not."""
    display_name = "Disguise traps"

class TrapPercentage(Range):
    """Replaces junk items with traps, at the specified rate."""
    display_name = "Trap Percentage"
    range_start = 0
    range_end = 100
    default = 20

class RandomizePuzzles(DefaultOnToggle):
    """ Randomize the solution for the Castle Power Switch and the Diamond Wall.
    TODO: Engineer's tower, wand trial, melodies"""
    display_name = "Randomize puzzle solutions"

class RandomizePlayerPalette(Toggle):
    """ Gives your hair, clothes and shoes a random colour. """
    display_name = "Randomize player palette"

class TrapWeights(OptionCounter):
    """Specify the distribution of traps that should be placed into the pool.

    If you don't want a specific type of trap, set the weight to zero.
    """
    display_name = "Trap Weights"
    valid_keys = TRAP_NAMES
    min = 0
    default = {trap_name: 1 for trap_name in TRAP_NAMES}

class RandomStartLocation(Choice):
    """ Spawn somewhere random when you leave the start limbo.
    Use "Warp to Start" menu item if you get stuck somewhere.
    - **False:** start at the vanilla location.
    - **True:** start at a random location, excluding the vanilla one.
    - **Include Vanilla:** start at a random location, including the vanilla one.
    """
    display_name = "Random Start Location"
    option_false = 0
    option_true = 1
    option_include_vanilla = 2
    default = 0

class StartRegion(FreeText):
    """Force the start location to the given region. FOR TESTING PURPOSES ONLY."""
    display_name = "Debug Start Region"
    default = ""
    visibility = Visibility.none

class SplitCrystalTiles(DefaultOnToggle):
    """If on, shuffles three seperate items for the blue, green, and yellow crystal tiles.
    If off, the Crystal Tiles item lets you cycle through all three.
    Has no effect if "Shuffle mechanisms" is off."""
    display_name = "Split Crystal Tile Items"


@dataclass
class MonomoonOptions(PerGameCommonOptions):
    goals: Goals
    moon_script_only: MoonScriptOnly
    start_with_map: StartWithMap
    random_start_location: RandomStartLocation
    shuffle_abilities: ShuffleAbilities
    checkpoint_sanity: CheckpointSanity
    progressive_roll: ProgressiveRoll
    trap_percentage: TrapPercentage
    trap_weights: TrapWeights
    disguise_traps: DisguiseTraps
    randomize_puzzles: RandomizePuzzles
    randomize_player_palette: RandomizePlayerPalette
    start_region: StartRegion
    split_crystal_tiles: SplitCrystalTiles
    shuffle_mechanisms: ShuffleMechanisms
    shuffle_creatures: ShuffleCreatures
    start_inventory_from_pool: StartInventoryPool
