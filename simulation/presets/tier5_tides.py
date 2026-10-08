"""Tier 5's tide presets: the Moon's and the Sun's pull at a point of the Earth less their
pull at its centre, and Newton's equilibrium tide raised by it (A5.41, A5.42).

- TIDAL_FIELD_ROUND_THE_EARTH: four 1 kg drops on a ring of the Earth's radius, falling
  with the Earth's centre toward the Moon; the ring stretches along the line into two bulges.
- SPRING_AND_NEAP_TIDES: the Sun, the Earth and the Moon over a synodic month; the
  equilibrium range swings from the spring tide at new and full Moon to the neap at the
  quarters.
- NEWTONS_SUN_TO_MOON: Newton's 4.4815 to 1 from Sturmy's tides at Bristol beside the ratio
  modern masses give.
- TIDES_IN_AN_INVERSE_CUBE_UNIVERSE: the same Sun, Earth and Moon in a universe whose pull
  falls as 1 / r^3 (A5.3 bent): the Sun's tide all but vanishes.
- TIDES_WITH_THE_MOON_AT_HALF_THE_DISTANCE: our law, the Moon at 192200 km.

Each build function calls the Scene's public methods and nothing else, written out in full
so its explainer can show the very same code. Derivation: docs/tier_notes/tier5.md, "The tides".
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    decimal,
)
from engine.tier1_vectors.angles import PI, degrees, polar
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation import tides
from engine.tier5_gravitation.units import EARTH_GM, EARTH_RADIUS, MOON_GM, SUN_GM
from simulation.datasets.tides import LATITUDES, TIDES
from simulation.presets.preset import Preset
from simulation.tide_readings import tides_now

MOON_DISTANCE = decimal("384400000", METRE)  # the Moon's mean distance (DATA: TO_READ)
SUN_DISTANCE = decimal("149597870700", METRE)  # one astronomical unit, exact (IAU 2012 B2)
DAY = decimal("86400", SECOND)
SYNODIC_MONTH = decimal("29.530589", DIMENSIONLESS) * DAY  # new Moon to new Moon
# Mean orbital elements, each to its printed last digit, for the constituents M2 and S2:
# NASA NSSDCA Moon and Earth Fact Sheets (D. R. Williams), retrieved 2026-10-08.
MOON_ECCENTRICITY = decimal("0.0549", DIMENSIONLESS)
MOON_INCLINATION = decimal("5.145", DIMENSIONLESS)  # degrees, to the ecliptic
EARTH_ECCENTRICITY = decimal("0.0167", DIMENSIONLESS)
# The Sun's perturbation of the Moon's orbit, left out of M2's main line: its share of the
# S2 over M2 ratio taken as 1 %, an estimate (docs/tier_notes/tier5.md; Cartwright and Edden
# 1973 to read, docs/sources/TO_READ.md).
UNMODELLED_PERTURBATION = 0.01


def _zero_velocity():
    return Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)


def tidal_field_round_the_earth(scene):
    moon_at = Vector2(MOON_DISTANCE, 0.0 * METRE)
    centre = Vector2(0.0 * METRE, 0.0 * METRE)
    scene.set_axes(2)
    scene.set_step_size(decimal("600", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    # The frame of the Earth's centre falls toward the Moon; there its fall, reversed, is a
    # uniform field on every body the Moon pulls.
    scene.set_gravity(-tides.pull(MOON_GM, moon_at, centre))
    moon = scene.add_body("Moon", x=moon_at, v=_zero_velocity(), gm=MOON_GM)
    scene.unregister("uniform field", moon.id)
    scene.add_body("Earth's centre", x=centre, v=_zero_velocity(), mass=decimal("1", KILOGRAM))
    for k in range(4):
        angle = 2.0 * PI * k / 4.0
        place = polar(EARTH_RADIUS, angle)
        scene.add_body(f"Drop {k * 90} deg", x=place, v=_zero_velocity(),
                       mass=decimal("1", KILOGRAM))
    scene.stop_at_time(decimal("21600", SECOND))


def _sun_earth_moon(scene, moon_distance, step):
    """The Sun at rest at the origin; the Earth and the Moon's centre of mass on a circle
    about it; the Moon new, between them, on a circle about that centre of mass."""
    scene.set_axes(2)
    scene.set_step_size(step)
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    zero, still = 0.0 * METRE, 0.0 * METRE_PER_SECOND
    pair_gm = EARTH_GM + MOON_GM
    share = MOON_GM / pair_gm  # the Moon's share of the pair's mass
    centre = Vector2(SUN_DISTANCE, zero)
    centre_v = Vector2(still, tides.orbital_speed(SUN_GM + pair_gm, SUN_DISTANCE))
    apart = Vector2(-moon_distance, zero)  # the Moon from the Earth, toward the Sun
    apart_v = Vector2(still, -tides.orbital_speed(pair_gm, moon_distance))
    scene.add_body("Sun", x=Vector2(zero, zero), v=_zero_velocity(), gm=SUN_GM)
    scene.add_body("Earth", x=centre - share * apart, v=centre_v - share * apart_v, gm=EARTH_GM)
    scene.add_body(
        "Moon",
        x=centre + (1.0 - share) * apart,
        v=centre_v + (1.0 - share) * apart_v,
        gm=MOON_GM,
    )
    scene.stop_at_time(SYNODIC_MONTH)


def spring_and_neap_tides(scene):
    _sun_earth_moon(scene, MOON_DISTANCE, decimal("1800", SECOND))


def newtons_sun_to_moon(scene):
    _sun_earth_moon(scene, MOON_DISTANCE, decimal("3600", SECOND))
    scene.stop_at_time(decimal("3600", SECOND))


def tides_in_an_inverse_cube_universe(scene):
    scene.bend("A5.3", 3)
    _sun_earth_moon(scene, MOON_DISTANCE, decimal("3600", SECOND))
    scene.stop_at_time(decimal("3600", SECOND))


def tides_with_the_moon_at_half_the_distance(scene):
    _sun_earth_moon(scene, decimal("192200000", METRE), decimal("1800", SECOND))
    scene.stop_at_time(decimal("428400", SECOND))  # 4.96 days, half its synodic month of 9.9 days


# --- the evidence: each prediction a proven range, beside the measured figure (A0.40) ---


def _ranges(scene):
    found = tides_now(scene)
    return {name: height for name, _, height in found["sources"]}


def constituents_ratio():
    """S2 over M2 of the equilibrium tide: each source's range at its mean distance times its
    main line's share, the ratio of the two constituents' amplitudes (A5.42).

    The main lines leave out the Sun's perturbation of the Moon's orbit (the variation and
    the evection), unbounded here; its range carries 1 % of the ratio for it, an estimate and
    no bound (decision 8), so the ratio is no sharper than its model."""
    m2 = tides.equilibrium_range(MOON_GM, MOON_DISTANCE, EARTH_GM, EARTH_RADIUS)
    s2 = tides.equilibrium_range(SUN_GM, SUN_DISTANCE, EARTH_GM, EARTH_RADIUS)
    m2 = m2 * tides.main_line(MOON_ECCENTRICITY, degrees(MOON_INCLINATION))
    ratio = s2 * tides.main_line(EARTH_ECCENTRICITY) / m2
    omitted = UNMODELLED_PERTURBATION * ratio.value  # A5.42: an estimate and no bound
    return Quantity(ratio.value, ratio.dimension, ratio.radius + omitted)


def _spring_and_neap_evidence(scene):
    ranges = _ranges(scene)
    moon = ranges["Moon"]
    ratio = constituents_ratio()  # amplitudes of constituents beside amplitudes, like for like
    rows = []
    for station in LATITUDES:
        measured = TIDES[f"{station}: S2 over M2 amplitude"]
        rows.append(("equilibrium constituents, S2 over M2", ratio, measured))
    for station, latitude in LATITUDES.items():
        local = tides.local_range(moon, degrees(latitude))  # A5.42: H cos^2 phi
        theory = f"equilibrium tide, the Moon's range at {latitude.value} deg N"
        rows.append((theory, local, TIDES[f"{station}: mean range of tide"]))
    return rows


def _newton_evidence(scene):
    ranges = _ranges(scene)
    moon, sun = ranges["Moon"], ranges["Sun"]
    return [
        ("equilibrium tide, modern masses: Moon over Sun", moon / sun,
         TIDES["Newton: the Moon's force to the Sun's"]),
        ("equilibrium tide, modern masses: g over the Sun's force",
         1.0 / tides.newtons_force(SUN_GM, SUN_DISTANCE, EARTH_GM, EARTH_RADIUS),
         TIDES["Newton: gravity to the Sun's force"]),
        ("equilibrium tide, modern masses: g over the Moon's force",
         1.0 / tides.newtons_force(MOON_GM, MOON_DISTANCE, EARTH_GM, EARTH_RADIUS),
         TIDES["Newton: gravity to the Moon's force"]),
        ("equilibrium tide, spring over neap (modern masses)",
         (moon + sun) / (moon - sun), TIDES["Sturmy at the Avon: spring over neap"]),
    ]


_TIER = 5

TIER5_TIDE_PRESETS = [
    Preset(
        "TIDAL_FIELD_ROUND_THE_EARTH",
        "The two bulges",
        "Four drops on a ring of the Earth's radius fall with the Earth's centre toward the Moon; in the centre's frame each moves by the Moon's pull there less its pull at the centre, 1.13e-6 m/s² outward on the line, 5.50e-7 m/s² inward across it, and the ring stretches into two bulges.",
        tidal_field_round_the_earth,
        focus="Drop 0 deg",
        view="plane",
        tier=_TIER,
    ),
    Preset(
        "SPRING_AND_NEAP_TIDES",
        "Spring and neap tides",
        "The Sun, the Earth and the Moon over a synodic month: Newton's equilibrium range is 0.78 m at new and full Moon and 0.29 m at the quarters; beside the equilibrium range at each gauge's latitude, Honolulu reads 0.84 of it, Midway 0.63 and the Bay of Fundy's mouth 20.8 times.",
        spring_and_neap_tides,
        focus="Earth",
        view="plane",
        tier=_TIER,
        evidence=_spring_and_neap_evidence,
    ),
    Preset(
        "NEWTONS_SUN_TO_MOON",
        "Newton's Sun and Moon",
        "Newton weighed the Moon by the tides at Bristol: its force to move the sea 4.4815 times the Sun's. Modern masses give 2.18; his Sun is right to 1 %, his Moon twice too strong.",
        newtons_sun_to_moon,
        focus="Earth",
        view="plane",
        tier=_TIER,
        evidence=_newton_evidence,
    ),
    Preset(
        "TIDES_IN_AN_INVERSE_CUBE_UNIVERSE",
        "Tides under an inverse cube",
        "Gravitation bent to 1 / r³ (A5.3): the tide falls as 1 / d⁴, the Moon raises 1.2 cm and the Sun 14 µm, and spring and neap tides are the same.",
        tides_in_an_inverse_cube_universe,
        focus="Earth",
        view="plane",
        tier=_TIER,
    ),
    Preset(
        "TIDES_WITH_THE_MOON_AT_HALF_THE_DISTANCE",
        "The Moon at half the distance",
        "The Moon at 192200 km: its tide grows eightfold, to 4.3 m, and the Sun's share of a spring tide falls from 0.46 to 0.06 of the Moon's.",
        tides_with_the_moon_at_half_the_distance,
        focus="Earth",
        view="plane",
        tier=_TIER,
    ),
]
