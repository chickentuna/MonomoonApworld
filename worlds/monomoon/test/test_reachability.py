from test.bases import WorldTestBase
from worlds.monomoon.test import MonomoonTestBase
from .. import MonomoonWorld


class TestMax(MonomoonTestBase):
    options = {
        "shuffle_abilities": True,
        "progressive_roll": True,
        "checkpoint_sanity": True,
        "start_with_map": False
    }


class TestChill(MonomoonTestBase):
    options = {
        "shuffle_abilities": False,
        "progressive_roll": False,
        "checkpoint_sanity": False,
        "start_with_map": True
    }
