"""Tier 1's alternate universe of the projectile, built at Stop 1: the axes that talk (A1.5 bent).

A_WORLD_WHERE_THE_AXES_TALK couples the horizontal acceleration to the vertical velocity, a_x = -k v_y, and
launches the 45-degree ball of LAUNCH_45 in it. Each build function calls the Scene's public methods and
nothing else. Derivation: docs/notes/tier_notes/tier1.md, entry 36.
"""

from mathematics.quantity import METRE_PER_SECOND, METRE_PER_SECOND_SQUARED, METRE, decimal
from mathematics.vector import Vector2
from physics.kinematics.rate_law import PER_SECOND
from simulation.presets.preset import Preset
from simulation.uniform_field import surface_pull


def a_world_where_the_axes_talk(scene):
    scene.set_axes(2)
    scene.bend("A1.5", decimal("0.1", PER_SECOND))  # a_x = -k v_y with k = 0.1 per second: small against 1 / T = 0.35
    speed = decimal("20", METRE_PER_SECOND) * 0.5 ** 0.5  # 20 m/s at 45 degrees: each component 14.142 m/s
    ball = scene.add_object(
        "Ball",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(speed, speed),
        a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, -surface_pull("earth")),
    )
    scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))


TIER1_BENDS_PRESETS = [
    Preset(
        "A_WORLD_WHERE_THE_AXES_TALK",
        "A world where the axes talk",
        "A 20 m/s ball at 45 degrees where the horizontal acceleration is -0.1 per second times the vertical "
        "velocity: the top stays at 10.183 m and the flight at 2.88 s, the range falls from 40.732 m to "
        "38.777 m, and the path is no longer a parabola.",
        a_world_where_the_axes_talk,
        focus="Ball",
        view="plane",
        tier=1,
        no_evidence="an alternate universe: a switch of the scene bends the law, and no measured motion of our universe is modelled",
    ),
]
