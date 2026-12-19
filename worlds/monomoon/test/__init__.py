from test.bases import WorldTestBase
from .. import MonomoonWorld


class MonomoonTestBase(WorldTestBase):
    game = "MONOMOON"
    world: MonomoonWorld

#e.g. pytest worlds\monomoon\test -s -k <name>