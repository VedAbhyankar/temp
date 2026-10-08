"""Tier 5's historical presets, Newton's world continued (historical batch B3).

- SCHIEHALLION: Maskelyne's two plumb bobs on the flanks of the hill, 1774, and Hutton's
  reduction of 1778 to the Earth's mean density.
- NEWTONS_MOUNTAIN: Newton's hemisphere three miles high, the plumb line at its foot tilted
  by G M a / 2R^3 over g: 78.2 seconds, against his "not two minutes".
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
from simulation.datasets.schiehallion import (
    COMMON_STONE,
    HUTTON_EQUAL_DENSITY,
    HUTTON_NORTH_SOUTH,
    HUTTON_PRECISION,
    SCHIEHALLION,
)
from simulation.datasets.moon_test import (
    NEWTON_MOON,
    PROP_IV,
    newton_period,
    picard_radius,
    sun_augmentation,
)
from simulation.presets.evidence import named
from simulation.presets.preset import Preset
from simulation.presets.tier5 import earth_density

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


SECONDS_PER_RADIAN = 180.0 * 3600.0 / math.pi
LONDON_FOOT = decimal("0.3048", METRE)  # exact, the international foot of 1959
STATIONS_APART = decimal("4364.4", DIMENSIONLESS) * LONDON_FOOT  # Maskelyne's parallels, p. 531
MILE = decimal("1609.344", METRE)  # the statute mile, exact
HEMISPHERE_RADIUS = decimal("3", DIMENSIONLESS) * MILE  # "three miles high, and six broad"


def _ground_pull():
    """The Earth's pull at its mean radius, G M / R^2 (A5.27)."""
    return EARTH_GM / (EARTH_RADIUS * EARTH_RADIUS)


def hutton_hill_pull():
    """The sum of the hill's horizontal pulls at the two stations, in m/s^2, by Hutton's
    reckoning: the Earth's pull over 9933 at one density, times the common stone's 2 1/2 over
    the Earth's mean density today (both over water's). Its range adds Hutton's fiftieth part
    as a bound on his computation (his statement, read as a maximum; DATA.md rule 1)."""
    share = decimal(COMMON_STONE, DIMENSIONLESS) / earth_density()
    pull = _ground_pull() * share / decimal(HUTTON_EQUAL_DENSITY, DIMENSIONLESS)
    return pull.widened_by(Quantity(abs(pull.value) * HUTTON_PRECISION, pull.dimension))


def deflection_hutton_and_today():
    """The sum of the two deflections, in seconds, that Hutton's hill of common stone gives
    with today's mean density: the pull over g, a tangent of under 10^-4 whose angle differs
    from it by a third of its cube, far below the range."""
    ratio = hutton_hill_pull() / _ground_pull()
    return ratio * decimal(repr(SECONDS_PER_RADIAN), DIMENSIONLESS)


def schiehallion(scene):
    """Two plumb bobs at Maskelyne's stations, 4364.4 London feet apart along the meridian,
    on the ground of the Earth (its real pull, A5.27); between them a lump standing in for the
    hill, at the distances that split its pull 70 to 89 north to south as Hutton found, its
    G M set so that the two pulls sum to Hutton's hill of common stone with today's Earth."""
    north, south = (decimal(text, DIMENSIONLESS) for text in HUTTON_NORTH_SOUTH)
    # pulls as 1 / d^2: d_south / d_north = sqrt(70 / 89); d_north + d_south = the distance
    ratio = decimal(repr(math.sqrt(north.value / south.value)), DIMENSIONLESS)
    d_north = STATIONS_APART / (decimal("1", DIMENSIONLESS) + ratio)
    d_south = STATIONS_APART - d_north
    hill_gm = hutton_hill_pull() / (1.0 / (d_north * d_north) + 1.0 / (d_south * d_south))
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_planet("earth")
    scene.set_gravitation(True)
    hill = scene.add_body(
        "Hill (a lump)",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        gm=hill_gm,
    )
    scene.unregister("planet", hill.id)  # the hill stands on the ground
    scene.add_body(
        "North bob",
        x=Vector2(d_north, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    scene.add_body(
        "South bob",
        x=Vector2(-d_south, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    scene.stop_at_time(decimal("0.1", SECOND))


def _schiehallion_evidence(scene):
    return [
        ("Newton's law, Hutton's hill of common stone, today's mean density",
         deflection_hutton_and_today(),
         SCHIEHALLION["Maskelyne 1774: the sum of the two deflections, seconds"]),
        ("Newton's law, CODATA's G and the Earth's G M", earth_density(),
         SCHIEHALLION["Hutton 1778: the Earth's mean density over water's"]),
    ]  # fmt: skip


def _vertical_integral(n):
    """The hemisphere's upward pull at a point of its rim, over G rho: in polar coordinates
    (s, phi) about the point on the base, the column above (s, phi) rises to
    z = sqrt(2 a s cos phi - s^2), and its upward pull per unit area is 1/s - 1/sqrt(s^2 + z^2);
    with the area s ds dphi the integrand 1 - s / sqrt(s^2 + z^2) is bounded. Midpoint sums in
    phi and in t, s = a cos phi (1 - cos t), n points each."""
    a = HEMISPHERE_RADIUS.value
    total = 0.0
    for i in range(n):
        phi = -math.pi / 2.0 + math.pi * (i + 0.5) / n
        c = math.cos(phi)
        for k in range(n):
            t = math.pi * (k + 0.5) / n
            s = a * c * (1.0 - math.cos(t))
            z = math.sqrt(max(2.0 * a * s * c - s * s, 0.0))
            total += (1.0 - s / math.sqrt(s * s + z * z)) * a * c * math.sin(t)
    return total * (math.pi / n) ** 2


def hemisphere_pulls():
    """The pull of Newton's hemisphere at a point on its rim, rock of the Earth's mean density,
    as (across, up) in m/s^2. Across: a whole sphere pulls a point on its surface with
    (4 pi / 3) G rho a toward its centre, and the plane of the base cuts it into two halves
    that are mirror images across that plane, so each gives half the across pull:
    (2 pi / 3) G rho a, exactly. With rho = 3 G M / (4 pi G R^3), that is G M a / (2 R^3),
    and G cancels. Up: the double integral above, by midpoint sums at 200 and 400 points a
    side, the difference of the two taken as its range (an estimate)."""
    across = EARTH_GM * HEMISPHERE_RADIUS / (TWO * EARTH_RADIUS * EARTH_RADIUS * EARTH_RADIUS)
    coarse, fine = _vertical_integral(200), _vertical_integral(400)
    density_g = decimal("3", DIMENSIONLESS) * EARTH_GM / (
        decimal("4", DIMENSIONLESS) * PI * EARTH_RADIUS * EARTH_RADIUS * EARTH_RADIUS)
    up = density_g * Quantity(fine, METRE, radius=abs(fine - coarse))
    return across, up


def hemisphere_deflection():
    """The plumb line's tilt at the rim, in seconds: atan(across / (g - up)), the tangent under
    4 x 10^-4, its angle below it by a third of its cube, 2 x 10^-11 of a radian, added."""
    across, up = hemisphere_pulls()
    tangent = across / (_ground_pull() - up)
    seconds = tangent * decimal(repr(SECONDS_PER_RADIAN), DIMENSIONLESS)
    return seconds.widened_by(Quantity(seconds.value * tangent.value**2 / 3.0, DIMENSIONLESS))


def newtons_mountain(scene):
    """A plumb bob at the foot of Newton's hemisphere, on the Earth's ground (A5.27), with the
    mountain's pull at that point given as a uniform field: the bob is one point, so the
    field there is the whole of it."""
    across, up = hemisphere_pulls()
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_planet("earth")
    scene.set_gravity(Vector2(-across, up))  # toward the mountain's centre, and up
    scene.add_body(
        "Bob at the foot",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    scene.stop_at_time(decimal("0.1", SECOND))


def _mountain_evidence(scene):
    theory = "Newton's law, a hemisphere of the Earth's mean density"
    return [
        (theory, hemisphere_deflection(),
         SCHIEHALLION["Newton: the hemisphere's deflection, seconds"]),
        (theory, hemisphere_deflection(),
         SCHIEHALLION["Maskelyne 1772: Newton's hemisphere, the deflection, seconds"]),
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
    Preset(
        "SCHIEHALLION",
        "Schiehallion weighs the Earth, 1774",
        "Maskelyne's twenty star results put the hill's two pulls on the plumb line at "
        "11.62 ± 0.29 seconds; Hutton's hill of common stone with today's Earth, "
        "5513 kg/m^3, gives 9.38 ± 0.23, at least 7.0σ short: his hill of common stone "
        "fails. His density of the Earth, 4 1/2 times water, rests on that stone, a figure "
        "with no uncertainty.",
        schiehallion,
        focus="South bob",
        view="plane",
        tier=5,
        evidence=_schiehallion_evidence,
        shows=("acceleration",),
    ),
    Preset(
        "NEWTONS_MOUNTAIN",
        "Newton's hemispherical mountain",
        "A hemisphere of rock three miles high, as dense as the Earth, pulls a plumb bob at "
        "its foot across by G M a / 2R^3 = 0.0037 m/s^2: the line tilts 78.2 seconds, "
        "Maskelyne's 1' 18\", inside Newton's 'not two minutes'.",
        newtons_mountain,
        focus="Bob at the foot",
        view="plane",
        tier=5,
        evidence=_mountain_evidence,
        shows=("acceleration", "forces"),
    ),
]
