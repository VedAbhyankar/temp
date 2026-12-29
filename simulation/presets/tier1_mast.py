"""Tier 1's stone from the mast (Pass 1, P5): a stone let go at the masthead of a ship going at a steady speed.

The stone shares the ship's velocity when it is let go, so in the ship's frame it falls straight down to the mast's
foot; in the shore's it lands ahead, and its horizontal range relative to the mast holds 0 m. Galileo's Dialogue gives
no figures for the mast, the ship's speed or the stone's height: the 5 m/s and the 20 m are chosen, and the explainer
states them as chosen (historical_presets.md:64). The fall is under the Earth's real pull (`planet earth`). It is built
from its program, worlds/tier1/STONE_FROM_THE_MAST.scene (Tier 1 is cut over: language_spec.md 11.4).
"""

from mathematics.core.quantity import METRE_PER_SECOND, decimal
from simulation.presets.programs import from_programs

SHIP_SPEED = decimal("5", METRE_PER_SECOND)  # chosen: the ship's steady speed, the program's `5 m/s` (tests/test_tier1_mast.py reads it)

TIER1_MAST_PRESETS = from_programs(1, ("STONE_FROM_THE_MAST",))

__all__ = ["TIER1_MAST_PRESETS", "SHIP_SPEED"]
