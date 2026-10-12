"""Tier 15a's presets: a clock at each of two heights in the Earth's field, and GPS's clocks over a day.

Each build function calls the Scene's public methods and nothing else. The evidence functions read
the scene's clocks and the weak-field clock of engine/tier15a_clocks_in_gravity, and set the
figures beside the measurements (simulation/datasets/gravity_clocks.py, simulation/datasets/relativity.py).
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
    sqrt,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier5_gravitation.units import EARTH_GM, EARTH_RADIUS
from engine.tier15a_clocks_in_gravity import clocks, metric
from simulation.datasets.gravity_clocks import GRAVITY_CLOCKS
from simulation.datasets.relativity import RELATIVITY
from simulation.presets.evidence import named
from simulation.presets.preset import Preset

ZERO = 0.0 * METRE
STILL = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
NO_ACCELERATION = Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED)
DAY = decimal("86400", SECOND)
TOWER = decimal("22.5", METRE)  # the Harvard flight path's height, Pound and Rebka (1960)
ORBIT = RELATIVITY["GPS orbit's semi-major axis"].value  # Ashby (2003), section 9


def _held(scene, name, height):
    """A clock held at `height` above the Earth's centre: a body with no mass, at rest, with
    no acceleration, so the planet's pull does not move it."""
    scene.add_object(name, Vector2(ZERO, height), STILL, NO_ACCELERATION)


def pound_rebka(scene):
    """Two clocks held 22.5 m apart in the Earth's field, one at the surface and one above."""
    scene.set_axes(2)
    scene.set_step_size(decimal("0.1", SECOND))
    scene.set_relativity(True)
    scene.set_planet("earth")
    _held(scene, "Bottom clock", EARTH_RADIUS)
    _held(scene, "Top clock", EARTH_RADIUS + TOWER)
    scene.stop_at_time(decimal("1", SECOND))


def _pound_rebka_evidence(scene):
    """The fractional shift between the two heights, beside Pound and Rebka's measurement and the
    scene's clocks: Tier 13b's flat clocks give none, Tier 15a's weak field gives gh/c^2."""
    bottom = named(scene, "Bottom clock")
    top = named(scene, "Top clock")
    flat = scene.proper_time(top.id) / scene.proper_time(bottom.id) - 1.0  # Tier 13b: none
    phi_bottom = metric.newtonian_potential(EARTH_GM, EARTH_RADIUS)
    phi_top = metric.newtonian_potential(EARTH_GM, EARTH_RADIUS + TOWER)
    shift = clocks.clock_rate_shift(phi_bottom, phi_top)  # Tier 15a: (Φ_top - Φ_bottom)/c^2
    shift_data = GRAVITY_CLOCKS["fractional shift of gamma rays over 22.5 m at Harvard"]
    ratio_data = GRAVITY_CLOCKS["measured shift over the prediction, Pound and Snider"]
    return [
        ("Tier 13b, the scene's clocks: no shift", flat, shift_data),
        ("Tier 15a, the weak field: (Φ_top - Φ_bottom)/c^2", shift, shift_data),
        ("Tier 15a, the measured ratio to the prediction, expected 1", decimal("1", DIMENSIONLESS), ratio_data),
    ]  # fmt: skip


def gps_clocks(scene):
    """A GPS satellite's clock on its circular orbit and a clock on the ground, over a day."""
    scene.set_axes(2)
    scene.set_step_size(decimal("60", SECOND))
    scene.set_relativity(True)
    scene.set_planet("earth")
    speed = sqrt(EARTH_GM / ORBIT)
    scene.add_object("Satellite clock", Vector2(ZERO, ORBIT),
                     Vector2(0.0 * METRE_PER_SECOND, speed), NO_ACCELERATION)  # fmt: skip
    _held(scene, "Ground clock", EARTH_RADIUS)
    scene.stop_at_time(DAY)


def _gps_evidence(scene):
    """A day's gain of the satellite clock over the ground's: Tier 13b's speed alone, from the
    scene's run, and Tier 15a's height and speed together, from the path integral of the orbit,
    beside Ashby's rate offset (equation 35)."""
    satellite = named(scene, "Satellite clock")
    ground = named(scene, "Ground clock")
    speed_only = (scene.proper_time(satellite.id) - scene.proper_time(ground.id)) / DAY
    speed = sqrt(EARTH_GM / ORBIT)
    phi_orbit = metric.newtonian_potential(EARTH_GM, ORBIT)
    orbit = lambda t: (Vector2(ORBIT, 0.0 * METRE), Vector2(0.0 * METRE_PER_SECOND, speed))
    still = lambda t: (Vector2(EARTH_RADIUS, 0.0 * METRE), STILL)
    tau_orbit = clocks.proper_time_along(EARTH_GM, orbit, 0.0 * SECOND, DAY, panels=64)
    tau_ground = clocks.proper_time_along(EARTH_GM, still, 0.0 * SECOND, DAY, panels=64)
    gain = (tau_orbit - tau_ground) / DAY  # Tier 15a, height and speed together
    offset = RELATIVITY["GPS clock's fractional rate offset"]  # Ashby, as a frequency offset
    return [
        ("Tier 13b, the speed alone, from the run", -speed_only, offset),
        ("Tier 15a, the height and the speed, from the path integral", -gain, offset),
    ]


def _preset(key, name, description, build, focus, view="plane", evidence=None):
    return Preset(key, name, description, build, focus=focus, view=view, tier="15a",
                  evidence=evidence)  # fmt: skip


TIER15A_PRESETS = [
    _preset(
        "POUND_REBKA_1960",
        "Pound and Rebka's tower: 22.5 m, 2.46 parts in 10^15",
        "Two clocks held 22.5 m apart at Harvard's tower: Tier 13b's clocks tick alike; the weak "
        "field gives the top one 2.46 × 10^-15 more time, Pound and Rebka measured 2.57 ± 0.26.",
        pound_rebka,
        "Top clock",
        evidence=_pound_rebka_evidence,
    ),
    _preset(
        "GPS_CLOCKS",
        "A GPS clock: the height gains and the speed loses over a day",
        "A satellite clock at 26 562 km runs faster than a clock on the ground by the height's "
        "share and slower by the speed's; the net, 38.5 μs a day, against Ashby's 38.6.",
        gps_clocks,
        "Satellite clock",
        evidence=_gps_evidence,
    ),
]
