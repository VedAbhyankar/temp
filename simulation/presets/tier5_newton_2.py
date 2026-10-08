"""Tier 5's historical presets, Newton's world continued (historical batch B3).

- NEWTONS_MOON_TEST: Book III, Proposition IV of the Principia. The Moon at 60 of Picard's
  semi-diameters, moving at the speed Newton's sidereal month gives it, beside a Moon at
  NASA's 384 400 km moving at the speed of today's month; each under the Earth's pull alone.
  The fall in a minute the Earth's pull gives is set beside the fall Newton printed, and the
  distance his own figures ask of the law beside the five astronomers' distances he lists.

Each build function calls the Scene's public methods and nothing else, written out in full
so its explainer can show the very same code. Derivations: docs/tier_notes/tier5.md,
"Newton's world, the rest (B3)".
"""

import math

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Dimension,
    Quantity,
    decimal,
)
from engine.tier1_vectors.angles import PI
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation.units import EARTH_GM, EARTH_RADIUS, MOON_GM, SUN_GM
from simulation.datasets.moon_test import (
    NEWTON_MOON,
    PROP_IV,
    newton_period,
    picard_radius,
    sun_augmentation,
)
from simulation.presets.evidence import named
from simulation.presets.preset import Preset

MINUTE = decimal("60", SECOND)
DAY = decimal("86400", SECOND)
SIXTY = decimal("60", DIMENSIONLESS)
TWO = decimal("2", DIMENSIONLESS)
TODAY_DISTANCE = decimal("384400000", METRE)  # NASA's semimajor axis, 0.3844 x 10^6 km
TODAY_MONTH = decimal("27.3217", DIMENSIONLESS) * DAY  # NASA's revolution period
ASTRONOMICAL_UNIT = decimal("149597870700", METRE)  # exact (IAU 2012 Resolution B2)
NEWTONS_MOON = "Moon at 60 of Picard's radii"
TODAYS_MOON = "Moon at 384 400 km"


def _cube_root(quantity, dimension):
    """The cube root of a positive quantity, in `dimension`: x -> x^(1/3) is increasing, so
    the roots of the range's two ends bound it; each end is widened by 4 ulps for the
    float's own rounding of the power."""
    low, high = quantity.value - quantity.radius, quantity.value + quantity.radius
    lower, upper = low ** (1.0 / 3.0), high ** (1.0 / 3.0)
    lower, upper = lower - 4 * math.ulp(lower), upper + 4 * math.ulp(upper)
    return Quantity((lower + upper) / 2.0, dimension, radius=(upper - lower) / 2.0)


def newtons_moon_test(scene):
    newton_r = SIXTY * picard_radius()  # Newton's 60 semi-diameters of Picard's Earth
    newton_v = TWO * PI * newton_r / newton_period()  # his sidereal month, 27 d 7 h 43 min
    today_v = TWO * PI * TODAY_DISTANCE / TODAY_MONTH
    scene.set_axes(2)
    scene.set_step_size(decimal("3600", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.add_body(
        "Earth",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        gm=EARTH_GM,
        radius=EARTH_RADIUS,
    )
    scene.add_body(
        NEWTONS_MOON,
        x=Vector2(newton_r, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, newton_v),
        mass=decimal("1", KILOGRAM),
    )
    scene.add_body(
        TODAYS_MOON,
        x=Vector2(-TODAY_DISTANCE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, -today_v),
        mass=decimal("1", KILOGRAM),
    )
    scene.stop_at_time(newton_period() / decimal("4", DIMENSIONLESS))  # a quarter turn


def fall_in_a_minute(scene, name):
    """How far the body falls from its tangent in the first minute: s = 1/2 a t^2 + j t^3 / 6
    + ..., a the Earth's pull G M / r^2 at the start. The pull turns at the body's rate v / r
    and grows at 2 v_r / r, so |j| <= 3 a v / r, and the third term is at most 1/2 a t^2 times
    v t / r (1.6 x 10^-4 at the Moon), the range given; the later terms are smaller by further
    powers of v t / r."""
    earth, moon = named(scene, "Earth"), named(scene, name)
    trace_earth, trace_moon = scene.trace(earth.id), scene.trace(moon.id)
    start = [Quantity(trace_moon.column("x", k)[0] - trace_earth.column("x", k)[0], METRE)
             for k in (0, 1)]  # fmt: skip
    gap = Vector2(*start).magnitude()
    speed = Vector2(*(Quantity(trace_moon.column("v", k)[0], METRE_PER_SECOND)
                      for k in (0, 1))).magnitude()  # fmt: skip
    fall = EARTH_GM / (gap * gap) * MINUTE * MINUTE / TWO
    return fall.widened_by(Quantity(fall.value * speed.value * 60.0 / gap.value, METRE))


def versed_sine_of_a_minute():
    """The versed sine of the arc the Moon describes in a minute at 60 of Picard's radii in
    Newton's month, r (1 - cos(2 pi t / T)): to the fourth order in the angle 2 pi^2 r t^2 / T^2,
    the next term below it by (2 pi t / T)^2 / 12, under 10^-9, added as the range; then
    augmented by Newton's 178 29/40 to 177 29/40 for the Sun (Prop. III, Cor.)."""
    r = SIXTY * picard_radius()
    angle = TWO * PI * MINUTE / newton_period()
    fall = r * angle * angle / TWO
    fall = fall.widened_by(Quantity(fall.value * angle.value**2 / 12.0, METRE))
    return fall * sun_augmentation()


def distance_his_figures_ask():
    """The Moon's distance in the Earth's semi-diameters at which Newton's law, with Newton's
    own figures, gives his sidereal month: g at the surface from Huygens's seconds pendulum,
    g = pi^2 L / s^2, pulls at r with g R^2 / r^2, and a circle in T needs 4 pi^2 r / T^2; so
    (r / R)^3 = g T^2 / (4 pi^2 R)."""
    pendulum = NEWTON_MOON["Newton's moon test, Huygens's seconds pendulum at Paris"].value
    one_second = decimal("1", SECOND)
    g = PI * PI * pendulum / (one_second * one_second)
    period = newton_period()
    cube = g * period * period / (decimal("4", DIMENSIONLESS) * PI * PI * picard_radius())
    return _cube_root(cube, DIMENSIONLESS)


def distance_today():
    """The Moon's mean distance at which Newton's law gives NASA's month, two bodies and the
    Sun's mean pull: the Earth and Moon pull with G (M + m) / r^2, and the Sun's tidal pull,
    G M_sun / d^3 (3 (r . s)s - r) to leading order, has along r the mean 1/2 n'^2 r over the
    Moon's turn about the Earth (the mean of 3 cos^2 - 1 is 1/2), n'^2 = G M_sun / d^3 at one
    astronomical unit. A circle then holds n^2 r = G (M + m) / r^2 - 1/2 n'^2 r, so
    r^3 = G (M + m) / (n^2 + n'^2 / 2). The terms left out, the next order in the Sun's
    period ratio m = n' / n = 0.0748 and the orbit's eccentricity, are taken as m^3 = 4 x 10^-4
    of r, an estimate of their size and no proven bound."""
    n = TWO * PI / TODAY_MONTH
    sun = SUN_GM / (ASTRONOMICAL_UNIT * ASTRONOMICAL_UNIT * ASTRONOMICAL_UNIT)
    cube = (EARTH_GM + MOON_GM) / (n * n + sun / TWO)
    r = _cube_root(cube, Dimension(length=1))
    ratio = math.sqrt(sun.value) / n.value
    return r.widened_by(Quantity(r.value * ratio**3, METRE))


def _moon_test_evidence(scene):
    """Newton's law beside Prop. IV's figures, and beside the Moon today."""
    printed = NEWTON_MOON["Newton's moon test, the Moon's fall in one minute"]
    asked = distance_his_figures_ask()
    return [
        ("Newton's law, his own g, R and month: the distance they ask", asked,
         PROP_IV["Prop. IV: the Moon's distance, five astronomers, Tycho's 56 1/2 as printed"]),
        ("Newton's law, his own g, R and month: the distance they ask", asked,
         PROP_IV["Prop. IV: the Moon's distance, five astronomers, Tycho's corrected to 60 1/2"]),
        ("Newton's law, today's G M at 60 of Picard's radii: the fall in a minute",
         fall_in_a_minute(scene, NEWTONS_MOON), printed),
        ("Newton's versed sine in a minute, with his Sun's 178 29/40 to 177 29/40",
         versed_sine_of_a_minute(), printed),
        ("Newton's law today: G (M + m), the Sun's mean pull, NASA's month",
         distance_today(), PROP_IV["NASA: the Moon's semimajor axis"]),
    ]  # fmt: skip


TIER5_NEWTON_2_PRESETS = [
    Preset(
        "NEWTONS_MOON_TEST",
        "Newton's moon test, Book III Prop. IV",
        "Newton's Moon at 60 of Picard's radii, in his month of 27 d 7 h 43 min: the Earth's "
        "pull makes it fall 4.9086 m from its tangent in a minute, where Newton printed 15 "
        "feet 1 inch 1 4/9 lines, 4.9029 m. His own figures ask the law for the Moon at "
        "60.12 radii; the five astronomers he lists give 59.25 ± 0.73.",
        newtons_moon_test,
        focus=NEWTONS_MOON,
        view="plane",
        tier=5,
        evidence=_moon_test_evidence,
        shows=("position", "velocity", "acceleration"),
    ),
]
