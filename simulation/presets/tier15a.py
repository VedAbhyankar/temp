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
    Quantity,
    between,
    decimal,
    sqrt,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier13b_relativity.spacetime import C
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation.units import EARTH_GM, EARTH_RADIUS, SIDEREAL_RATES
from engine.tier15a_clocks_in_gravity import clocks, metric
from simulation.datasets.gravity_clocks import GRAVITY_CLOCKS
from simulation.datasets.relativity import RELATIVITY
from simulation.presets.evidence import named
from simulation.presets.preset import Preset

ZERO_HEIGHT = decimal("0", METRE)  # the ground clock stands on the surface
SATELLITE_MASS = decimal("1", KILOGRAM)  # a test body; the clock's rate does not depend on it

ZERO = 0.0 * METRE
ONE = decimal("1", DIMENSIONLESS)
STILL = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
NO_ACCELERATION = Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED)
DAY = decimal("86400", SECOND)
TOWER = decimal("22.5", METRE)  # the Harvard flight path's height, Pound and Rebka (1960)
ORBIT = RELATIVITY["GPS orbit's semi-major axis"].value  # Ashby (2003), section 9
EQUATOR = RELATIVITY["Earth's equatorial radius in WGS-84"].value  # Ashby (2003), a1, eq. (18)
SPIN = SIDEREAL_RATES["earth"]  # the Earth's rotation, rad/s
CONSTANT = Quantity(0.0, clocks.CURVATURE)  # A15a.4: a constant integrand's second derivative


def _held(scene, name, height):
    """A clock held at `height` above the Earth's surface (the scene's origin, the centre R below it, A5.27):
    a body with no mass, at rest, with no acceleration, so the planet's pull does not move it."""
    scene.add_object(name, Vector2(ZERO, height), STILL, NO_ACCELERATION)


def pound_rebka(scene):
    """Two clocks held 22.5 m apart in the Earth's field, one at the surface and one above."""
    scene.set_axes(2)
    scene.set_step_size(decimal("0.1", SECOND))
    scene.set_relativity(True)
    scene.set_planet("earth")
    _held(scene, "Bottom clock", ZERO_HEIGHT)  # at R from the centre
    _held(scene, "Top clock", TOWER)  # at R + h from the centre
    scene.stop_at_time(decimal("1", SECOND))


def _pound_rebka_evidence(scene):
    """The shift between the two heights, beside Pound and Rebka's measurement and the scene's
    clocks: Tier 13b's flat clocks give none, Tier 15a's weak field gives about g h/c^2 each way.

    The paper prints the difference of the two directions' shifts, twice the one-way shift, so the
    predictions are doubled to meet it. The weak field's range carries the first-order bound
    (A15a.3) beside the rounding."""
    bottom = named(scene, "Bottom clock")
    top = named(scene, "Top clock")
    flat_top = scene.relativistic_proper_time(top.id)  # Tier 13b's part alone, its own interval
    flat_bottom = scene.relativistic_proper_time(bottom.id)
    flat = flat_top / flat_bottom - 1.0  # Tier 13b: none
    run = (scene.gravity_proper_time(top.id) - scene.gravity_proper_time(bottom.id)) / scene.time  # A15a.5: the
    # Scene's clocks' gap over the run, as a fraction of its duration (1 s); Tier 13b's parts cancel for held clocks
    phi_bottom = metric.newtonian_potential(EARTH_GM, EARTH_RADIUS)
    phi_top = metric.newtonian_potential(EARTH_GM, EARTH_RADIUS + TOWER)
    shift = clocks.clock_rate_shift(phi_bottom, phi_top)  # Tier 15a: (Φ_top - Φ_bottom)/c^2
    bound = clocks.clock_rate_ratio_bound(phi_bottom, phi_top) * ONE  # A15a.3
    shift = between(shift - bound, shift + bound)
    two_way = GRAVITY_CLOCKS["Pound and Rebka's shift, source below minus source above"]
    ratio_1960 = GRAVITY_CLOCKS["Pound and Rebka's measured shift over the prediction"]
    ratio_1965 = GRAVITY_CLOCKS["Pound and Snider's measured shift over the prediction"]
    return [
        ("Tier 13b, the scene's clocks: no shift either way", 2.0 * flat, two_way),
        ("Tier 15a, the weak field both ways: 2 (Φ_top - Φ_bottom)/c^2", 2.0 * shift, two_way),
        ("Tier 15a, the scene's clocks both ways, read from their run", 2.0 * run, two_way),
        ("Tier 15a, Pound and Rebka's ratio to the prediction, expected 1", ONE, ratio_1960),
        ("Tier 15a, Pound and Snider's ratio to the prediction, expected 1", ONE, ratio_1965),
    ]  # fmt: skip


def gps_clocks(scene):
    """A GPS satellite's clock on its circular orbit, bound to the Earth, and a clock on the ground, over a day.

    The satellite is a body with a mass, so the planet's pull (G M from the record) turns it: it starts at GPS's
    semi-major axis from the Earth's centre, with the circular speed along its tangent, and it stays on the orbit
    (audit D7). The scene's origin is the surface, so the satellite starts at a − R above it. The clocks' rates are
    the path integrals along this orbit (A15a.4), with and without the potential."""
    scene.set_axes(2)
    scene.set_step_size(decimal("60", SECOND))
    scene.set_integrator("velocity verlet")  # an orbit: the integrator Tier 5 uses for its satellites
    scene.set_gravitation(True)  # the satellite is a body of the Newtonian world (Tier 5)
    scene.set_planet("earth")  # the origin is the surface: the centre lies R below it
    speed = sqrt(EARTH_GM / ORBIT)  # the circular speed about the centre, along the tangent
    scene.add_body("Satellite clock", Vector2(ZERO, ORBIT - EARTH_RADIUS),
                   Vector2(speed, 0.0 * METRE_PER_SECOND), mass=SATELLITE_MASS)  # fmt: skip
    _held(scene, "Ground clock", ZERO_HEIGHT)
    scene.stop_at_time(DAY)


ECCENTRICITY = RELATIVITY["GPS satellite's illustrative orbital eccentricity"].value  # Ashby (2003), section 5


def eccentricity_term_maximum(c=C):
    """The eccentricity term's largest size, 2 sqrt(G M a) e / c^2, in seconds, for the illustrative e (A15a.4).

    It is the periodic term of the satellite's proper time that the circular orbit leaves out. Ashby's section 5
    prints about 23 ns for e = 0.01; this is the calculator figure beside the circular orbit's daily gain."""
    return 2.0 * sqrt(EARTH_GM * ORBIT) * ECCENTRICITY / (c * c)


def _gps_evidence(scene):
    """A day's gain of the satellite clock over the ground's: the speed alone, and the height and the speed
    together, both from path integrals along the orbit and the equator (A15a.4), beside Ashby's rate offset
    (equation 35).

    Ashby's offset is set against a clock on the geoid, which turns with the Earth. The ground clock of the path
    integral stands on the equator at Ashby's a1 and moves at ω_E a1, 465 m/s. Each clock keeps its distance and its
    speed, and the integrand depends on nothing else, so it is constant: its second derivative is 0 and the range is
    proven (A15a.4). The remaining gap is the Earth's quadrupole in Ashby's geoid potential (equation 18), which A15a.2
    leaves out."""
    speed = sqrt(EARTH_GM / ORBIT)
    turning = SPIN * EQUATOR  # ω_E a1, in m/s
    orbit = lambda t: (Vector2(ORBIT, 0.0 * METRE), Vector2(0.0 * METRE_PER_SECOND, speed))
    equator = lambda t: (Vector2(EQUATOR, 0.0 * METRE), Vector2(0.0 * METRE_PER_SECOND, turning))
    no_potential = 0.0 * EARTH_GM  # the speed alone: the potential's term is switched off
    tau_speed_orbit = clocks.proper_time_along(no_potential, orbit, 0.0 * SECOND, DAY, panels=64,
                                               curvature=CONSTANT)  # fmt: skip
    tau_speed_ground = clocks.proper_time_along(no_potential, equator, 0.0 * SECOND, DAY, panels=64,
                                                curvature=CONSTANT)  # fmt: skip
    speed_only = (tau_speed_orbit - tau_speed_ground) / DAY  # the two speeds alone: the ground turns with the Earth
    tau_orbit = clocks.proper_time_along(EARTH_GM, orbit, 0.0 * SECOND, DAY, panels=64,
                                         curvature=CONSTANT)  # fmt: skip
    tau_ground = clocks.proper_time_along(EARTH_GM, equator, 0.0 * SECOND, DAY, panels=64,
                                          curvature=CONSTANT)  # fmt: skip
    gain = (tau_orbit - tau_ground) / DAY  # Tier 15a, height and speed together
    offset = RELATIVITY["GPS clock's fractional rate offset"]  # Ashby, as a frequency offset
    return [
        ("Tier 13b, the speed alone, from the path integrals", -speed_only, offset),
        ("Tier 15a, the height and the speed, from the path integrals", -gain, offset),
    ]


def _preset(key, name, description, build, focus, view="plane", evidence=None):
    return Preset(key, name, description, build, focus=focus, view=view, tier="15a",
                  evidence=evidence)  # fmt: skip


TIER15A_PRESETS = [
    _preset(
        "POUND_REBKA_1960",
        "Pound and Rebka's tower: 22.5 m, 2.46 parts in 10^15",
        "Two clocks held 22.5 m apart at Harvard's tower: Tier 13b's clocks tick alike; the weak "
        "field gives the top one 2.46 × 10^-15 more time; both ways together, Pound and Rebka "
        "measured (5.13 ± 0.51) × 10^-15 against the weak field's 4.92.",
        pound_rebka,
        "Top clock",
        evidence=_pound_rebka_evidence,
    ),
    _preset(
        "GPS_CLOCKS",
        "A GPS clock: the height gains and the speed loses over a day",
        "A satellite clock at 26 562 km runs faster than a clock on the ground by the height's "
        "share and slower by the speed's; the net, 38.54 μs a day, against Ashby's 38.575.",
        gps_clocks,
        "Satellite clock",
        evidence=_gps_evidence,
    ),
]
