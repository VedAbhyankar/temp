"""Tier 1's stone from the mast (Pass 1, P5): a stone let go at the masthead of a ship going at a steady speed.

The stone shares the ship's velocity when it is let go, so in the ship's frame it falls straight down to the mast's
foot; in the shore's it lands ahead, and its horizontal range relative to the mast holds 0 m. Galileo's Dialogue gives
no figures for the mast, the ship's speed or the stone's height: the 5 m/s and the 20 m are chosen, and the explainer states them as chosen (historical_presets.md:64). The fall is under the Earth's real pull (scene.set_planet).
"""

from mathematics.quantity import METRE, METRE_PER_SECOND, METRE_PER_SECOND_SQUARED, SECOND, decimal
from physics.kinematics import curvilinear
from mathematics.vector import Vector2
from mathematics.units_dynamics import KILOGRAM
from simulation.presets.preset import Preset

SHIP_SPEED = decimal("5", METRE_PER_SECOND)  # chosen: the ship's steady speed
MAST = decimal("20", METRE)  # chosen: the masthead's height above the deck, the deck at the sea's level
BALL_MASS = decimal("1", KILOGRAM)  # a stone with a mass, so the planet's pull acts on it


def stone_from_the_mast(scene):
    """A ship's mast foot moves at a steady speed; a stone let go at the masthead falls under Earth's pull."""
    scene.set_axes(2)
    scene.set_planet("earth")
    scene.set_step_size(decimal("0.001", SECOND))
    zero = 0.0 * METRE_PER_SECOND_SQUARED
    ship = curvilinear.constant_acceleration(
        Vector2(0.0 * METRE, 0.0 * METRE),
        Vector2(SHIP_SPEED, 0.0 * METRE_PER_SECOND),
        Vector2(zero, zero),
    )
    scene.add_path("Ship's mast foot", ship)
    stone = scene.add_body(
        "Stone from the masthead",
        Vector2(0.0 * METRE, MAST),
        Vector2(SHIP_SPEED, 0.0 * METRE_PER_SECOND),
        BALL_MASS,
    )
    scene.watch_position(stone.id, 0.0 * METRE, axis=1)
    scene.stop_at_time(decimal("2.5", SECOND))


TIER1_MAST_PRESETS = [
    Preset(
        "STONE_FROM_THE_MAST",
        "A stone from the masthead of a moving ship",
        "A ship at 5 m/s, a stone let go from a 20 m mast: it lands at the mast's foot in the ship's frame, and "
        "ahead of the shore's point under the mast in the shore's. Galileo's own figures are not given.",
        stone_from_the_mast,
        focus="Stone from the masthead",
        view="plane",
        tier=1,
        shows=("velocity",),
        no_evidence="a thought experiment: the argument is the scenario's, and no measured motion is modelled",
    )
]

__all__ = ["TIER1_MAST_PRESETS", "SHIP_SPEED"]
