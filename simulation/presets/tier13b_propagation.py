"""Tier 13b's presets of finite propagation (spec A5 relaxed): no force faster than light.

The Sun moved and the Earth hearing it 499 s later, beside Newton's Earth that hears it at
once; a kilometre of steel pushed at one end, its far end moving at the speed of sound beside
a rigid rod that moves at once. Each build function calls the Scene's public methods and
nothing else.
"""

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier5_gravitation.units import EARTH_GM, G
from simulation.datasets import find
from simulation.datasets.third_law import ASTRONOMICAL_UNIT, GM_SUN
from simulation.presets.preset import Preset
from simulation.presets.tier11c_look_back import gravity_evidence

ZERO = 0.0 * METRE
STILL = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
HAND = decimal("1e4", METRE_PER_SECOND_SQUARED)  # the Sun's push, a what if: 1020 g
ROD_MASSES = 20  # a kilometre of steel as twenty masses, 52.6 m apart


def _sun_and_earth(scene, relativistic):
    """The Sun at the origin and the Earth at rest one astronomical unit along x; the Sun
    pushed along y at 10^4 m/s^2 for 50 s and back for 50 s: it moves 2.5e7 m and stops."""
    scene.set_axes(2)
    scene.set_step_size(decimal("5", SECOND))
    if relativistic:
        scene.set_relativity(True)
        scene.set_gravity_at_light_speed(True)  # A13.30: the pull's change at c
    else:
        scene.set_gravitation(True)  # A5.1: the pull at once
    sun = scene.add_body("Sun", Vector2(ZERO, ZERO), STILL, GM_SUN / G)
    scene.add_body("Earth", Vector2(ASTRONOMICAL_UNIT, ZERO), STILL, EARTH_GM / G)
    push = Vector2(0.0 * NEWTON, sun.mass * HAND)
    scene.set_force(sun.id, "hand", push)
    scene.schedule_force(sun.id, decimal("50", SECOND), "hand", -1.0 * push)
    scene.schedule_force(sun.id, decimal("100", SECOND), "hand", None)
    scene.stop_at_time(decimal("1500", SECOND))


def suns_move_reaches_the_earth(scene):
    _sun_and_earth(scene, relativistic=True)


def suns_move_felt_at_once(scene):
    _sun_and_earth(scene, relativistic=False)


def pushed_steel_rod(scene):
    """A kilometre of mild steel as Tier 9's chain at its bar speed of sound (the SOUND
    dataset, 5200 m/s), its near end struck to 1 m/s, beside a rigid rod of the same mass
    given the same momentum: the one moves its far end after L / c_s, the other at once."""
    scene.set_axes(2)
    scene.set_step_size(decimal("1e-3", SECOND))  # a tenth of a link's 10.1 ms
    scene.set_integrator("velocity verlet")
    speed = find("SOUND")["mild steel, bar"].value  # c_s, A9.14
    length = decimal("1000", METRE)
    spacing = length * (1.0 / (ROD_MASSES - 1))
    piece = decimal("39.25", KILOGRAM)  # 785 kg (7850 kg/m^3, 1 cm^2, 1 km, chosen) / 20
    ids = scene.add_chain(
        "Steel rod",
        ROD_MASSES,
        Vector2(ZERO, decimal("5", METRE)),
        Vector2(length, decimal("5", METRE)),
        piece,
        piece * speed * speed / (spacing * spacing),  # k = m c_s^2 / a^2
        ends="free",
    )
    scene.set_velocity(ids[0], Vector2(decimal("1", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND))
    scene.add_body(  # the same momentum, 39.25 kg m/s, shared at once by 785 kg
        "Rigid rod",
        Vector2(decimal("500", METRE), decimal("-5", METRE)),
        Vector2(decimal("0.05", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        piece * float(ROD_MASSES),
    )
    scene.stop_at_time(decimal("0.3", SECOND))


def _preset(key, name, description, build, focus, evidence=None):
    return Preset(key, name, description, build, focus=focus, view="plane", tier="13b",
                  evidence=evidence)  # fmt: skip


PROPAGATION_PRESETS = [
    _preset(
        "SUNS_MOVE_REACHES_THE_EARTH",
        "The Sun moved: the Earth hears it 499 s later",
        "Gravity whose change travels at c: the Sun pushed 2.5e7 m sideways in 100 s, and "
        "the Earth's pull keeps pointing at its old place until 499.005 s, the light time of "
        "one astronomical unit.",
        suns_move_reaches_the_earth,
        "Earth",
        gravity_evidence,
    ),
    _preset(
        "SUNS_MOVE_FELT_AT_ONCE",
        "The Sun moved: Newton's Earth hears it at once",
        "The same Sun and Earth with Newton's pull at once: the Earth's pull turns in the "
        "step the Sun starts to move, a signal at infinite speed.",
        suns_move_felt_at_once,
        "Earth",
        gravity_evidence,
    ),
    _preset(
        "PUSHED_STEEL_ROD",
        "A kilometre of steel pushed at one end",
        "A 1 km mild steel rod as a chain of 20 masses: struck at one end, its far end moves "
        "0.192 s later, at the bar speed of sound, 5200 m/s; light would take 3.34 μs, and a "
        "rigid rod moves it at once.",
        pushed_steel_rod,
        "Rigid rod",
    ),
]
