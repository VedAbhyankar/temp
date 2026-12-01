"""Tier 1's worlds, built at Stop 1: the alternate universes and sweeps its families lacked.

SPEEDS_THAT_DO_NOT_ADD bends A1.13 (velocities add) to a limiting speed, a preview of Tier 13a said as
such. Each build function calls the Scene's public methods and nothing else, so its explainer can show the
very same code. Derivation: docs/notes/tier_notes/tier1.md, entry 35.
"""

from mathematics.quantity import METRE, METRE_PER_SECOND, METRE_PER_SECOND_SQUARED, SECOND, decimal
from mathematics.vector import Vector, Vector2
from simulation.presets.preset import Preset


def _ship(scene, name, x, y, speed):
    return scene.add_object(
        name,
        x=Vector2(decimal(x, METRE), decimal(y, METRE)),
        v=Vector2(decimal(speed, METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        a=Vector.zero(2, METRE_PER_SECOND_SQUARED),
    )


def speeds_that_do_not_add(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.bend("A1.13", decimal("100", METRE_PER_SECOND))  # a limiting speed of 100 m/s (a preview of Tier 13a)
    _ship(scene, "Ship A, 60 m/s east", "0", "0", "60")
    _ship(scene, "Ship B, 60 m/s west", "500", "30", "-60")
    _ship(scene, "Ship C, 6 m/s east", "0", "100", "6")
    _ship(scene, "Ship D, 6 m/s west", "500", "130", "-6")
    scene.stop_at_time(decimal("4", SECOND))


TIER1_WORLDS_PRESETS = [
    Preset(
        "SPEEDS_THAT_DO_NOT_ADD",
        "Speeds that do not add: a limiting speed",
        "In a universe whose limiting speed is 100 m/s two ships passing at 60 m/s each read 88.24 m/s "
        "from one another, not 120; two at 6 m/s read 11.957, not 12. Galileo's subtraction is the "
        "slow-speed limit of the law, off by 0.36 % at 6 m/s.",
        speeds_that_do_not_add,
        focus="Ship A, 60 m/s east",
        view="plane",
        tier=1,
        no_evidence="an alternate universe: a switch of the scene bends the law, and no measured motion of our universe is modelled",
    ),
]
