#!/usr/bin/env python3
"""Generate the sheets of the MMO's mobs (sprites/mob_*.png): one for each land of each zone of the
world (design/mmo.md, *Mobs*; scripts/SPRITES.md, *The mobs*). The nine zones' first mobs, one a zone,
are in a file for each row of the world; the mobs of a zone's other four lands in a file for the zone;
and a zone added since the nine has all five of its mobs in a file of its own (the Hollow's, the Tangle's,
the Aerie's, the Shogunate's, the Metropolis's).

    python3 scripts/generate_mobs.py            # run from the repo's root
"""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import generate_character
from generate_mobs_north import MOB_NORTH_DRAW_FUNCTIONS
from generate_mobs_middle import MOB_MIDDLE_DRAW_FUNCTIONS
from generate_mobs_south import MOB_SOUTH_DRAW_FUNCTIONS
from generate_mobs_citadel import MOB_CITADEL_DRAW_FUNCTIONS
from generate_mobs_wildwood import MOB_WILDWOOD_DRAW_FUNCTIONS
from generate_mobs_tundra import MOB_TUNDRA_DRAW_FUNCTIONS
from generate_mobs_archipelago import MOB_ARCHIPELAGO_DRAW_FUNCTIONS
from generate_mobs_necropolis import MOB_NECROPOLIS_DRAW_FUNCTIONS
from generate_mobs_colony import MOB_COLONY_DRAW_FUNCTIONS
from generate_mobs_cinderlands import MOB_CINDERLANDS_DRAW_FUNCTIONS
from generate_mobs_dunes import MOB_DUNES_DRAW_FUNCTIONS
from generate_mobs_acropolis import MOB_ACROPOLIS_DRAW_FUNCTIONS
from generate_mobs_hollow import MOB_HOLLOW_DRAW_FUNCTIONS
from generate_mobs_tangle import MOB_TANGLE_DRAW_FUNCTIONS
from generate_mobs_aerie import MOB_AERIE_DRAW_FUNCTIONS
from generate_mobs_shogunate import MOB_SHOGUNATE_DRAW_FUNCTIONS
from generate_mobs_metropolis import MOB_METROPOLIS_DRAW_FUNCTIONS
from generate_mobs_arcanum import MOB_ARCANUM_DRAW_FUNCTIONS
from generate_mobs_carnival import MOB_CARNIVAL_DRAW_FUNCTIONS
from generate_mobs_ironpeaks import MOB_IRONPEAKS_DRAW_FUNCTIONS
from generate_mobs_reef import MOB_REEF_DRAW_FUNCTIONS

# The world's three rows, each with the first mobs of its three zones, and then each zone's other four
ROWS = [
    ("north", MOB_NORTH_DRAW_FUNCTIONS),     # the Tundra's, the Wildwood's, the Archipelago's
    ("middle", MOB_MIDDLE_DRAW_FUNCTIONS),   # the Necropolis's, the Citadel's, the Colony's
    ("south", MOB_SOUTH_DRAW_FUNCTIONS),     # the Cinderlands', the Dunes', the Acropolis's
    ("citadel", MOB_CITADEL_DRAW_FUNCTIONS),
    ("wildwood", MOB_WILDWOOD_DRAW_FUNCTIONS),
    ("tundra", MOB_TUNDRA_DRAW_FUNCTIONS),
    ("archipelago", MOB_ARCHIPELAGO_DRAW_FUNCTIONS),
    ("necropolis", MOB_NECROPOLIS_DRAW_FUNCTIONS),
    ("colony", MOB_COLONY_DRAW_FUNCTIONS),
    ("cinderlands", MOB_CINDERLANDS_DRAW_FUNCTIONS),
    ("dunes", MOB_DUNES_DRAW_FUNCTIONS),
    ("acropolis", MOB_ACROPOLIS_DRAW_FUNCTIONS),
    # the zones added since the nine: all five of each's mobs in its own file
    ("hollow", MOB_HOLLOW_DRAW_FUNCTIONS),
    ("tangle", MOB_TANGLE_DRAW_FUNCTIONS),
    ("aerie", MOB_AERIE_DRAW_FUNCTIONS),
    ("shogunate", MOB_SHOGUNATE_DRAW_FUNCTIONS),
    ("metropolis", MOB_METROPOLIS_DRAW_FUNCTIONS),
    # ...and since the world was four times as wide
    ("arcanum", MOB_ARCANUM_DRAW_FUNCTIONS),
    ("carnival", MOB_CARNIVAL_DRAW_FUNCTIONS),
    ("ironpeaks", MOB_IRONPEAKS_DRAW_FUNCTIONS),
    ("reef", MOB_REEF_DRAW_FUNCTIONS),
]


def main():
    total = 0
    for row, draw_functions in ROWS:
        for name, draw_func in draw_functions.items():
            generate_character(name, draw_func=draw_func)
        total += len(draw_functions)
    print(f"\nGenerated {total} mob sprites.")


if __name__ == "__main__":
    main()
