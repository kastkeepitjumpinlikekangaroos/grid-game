#!/usr/bin/env python3
"""Generate the sheets of the MMO's mobs (sprites/mob_*.png): one for each zone of the world, in a
file for each row of it (design/mmo.md, *Mobs*; scripts/SPRITES.md, *The mobs*).

    python3 scripts/generate_mobs.py            # run from the repo's root
"""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import generate_character
from generate_mobs_north import MOB_NORTH_DRAW_FUNCTIONS
from generate_mobs_middle import MOB_MIDDLE_DRAW_FUNCTIONS
from generate_mobs_south import MOB_SOUTH_DRAW_FUNCTIONS

# The world's three rows, each with the mobs of its three zones
ROWS = [
    ("north", MOB_NORTH_DRAW_FUNCTIONS),     # the Tundra, the Wildwood, the Archipelago
    ("middle", MOB_MIDDLE_DRAW_FUNCTIONS),   # the Necropolis, the Citadel, the Colony
    ("south", MOB_SOUTH_DRAW_FUNCTIONS),     # the Cinderlands, the Dunes, the Acropolis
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
