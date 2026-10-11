"""Tier 5's historical presets, Newton's world continued (historical batch B3).

- SCHIEHALLION: Maskelyne's two plumb bobs on the flanks of the hill, 1774, and Hutton's
  reduction of 1778 to the Earth's mean density.
- NEWTONS_MOUNTAIN: Newton's hemisphere three miles high, the plumb line at its foot tilted
  by G M a / 2R^3 over g: 78.2 seconds, against his "not two minutes".
- GALILEOS_MOONS_1610: Jupiter's four moons from the places JPL's Horizons gives them at the
  first hour of 7 January 1610, the Earth straight down the page; the run's offsets east of
  Jupiter set beside the minutes of arc Galileo printed in the Sidereus nuncius, and his
  periods of 1612 and the G M they weigh Jupiter at beside today's.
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
from simulation.datasets.galileo_moons import (
    GALILEOS_MOONS,
    NIGHTS,
    earth_jupiter_au,
    galileo_gm,
    galileo_period,
    gm_from_orbit,
    jpl_axis,
    jupiter_gm,
    sidereal_period,
    sunsets,
    synodic_period,
)
from simulation.datasets.moons import MOONS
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
    density_g = (
        decimal("3", DIMENSIONLESS)
        * EARTH_GM
        / (decimal("4", DIMENSIONLESS) * PI * EARTH_RADIUS * EARTH_RADIUS * EARTH_RADIUS)
    )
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


ARCMINUTES_PER_RADIAN = 180.0 * 60.0 / math.pi
AU_METRES = 149597870700.0  # exact (IAU 2012 Resolution B2)
FIRST_NIGHT = 7  # 7 January 1610
START_HOURS = 1.0  # the run starts at the first hour of the night, sunset + 1 h


def _start_ut():
    """The run's start, UT hours on 7 January 1610: the Sun's setting at Padua plus an hour."""
    return sunsets()[FIRST_NIGHT] + START_HOURS


def _horizons_offset(moon, day, ut):
    """Horizons's offset east of Jupiter, minutes of arc, at a UT hour, linear between the
    hourly rows; and its rate, minutes per hour."""
    from simulation.datasets.galileo_moons import _minutes_from_horizons

    offsets, _ = _minutes_from_horizons(moon)
    hour = int(ut)
    low, high = offsets[day, hour], offsets[day, hour + 1]
    return low + (high - low) * (ut - hour), high - low


def galileos_moons_1610(scene):
    """Jupiter with JPL's G M at the centre; each moon on a circle of JPL's radius a at the
    speed 2 pi a / T of NASA's sidereal period, prograde (anticlockwise seen from the north,
    the page). The Earth lies toward -y, so a moon at x is seen at x / Delta radians from
    Jupiter, and east on the sky is -x (the observer at -y faces +y with north up, and +x
    is on his right, where the sky's west is). Each moon's angle on its circle: cos theta =
    -E Delta / a from Horizons's offset E east of Jupiter at the first hour of 7 January,
    clamped to 1 (the orbits' tilt of under a degree and their eccentricities of under 0.01
    leave E Delta short of a by up to 1 %); on the near side (y < 0) a moon moves toward +x,
    west, so sin theta < 0 where Horizons's offset is falling. The step, an hour, turns Io by
    n dt = 0.148 rad; velocity Verlet's phase error over the run's 5.8 turns, 36 rad, is about
    theta (n dt)^2 / 24 = 0.033 rad, 0.08' at Io's 2.3', a fifteenth of Galileo's 1.15', and
    the engine widens every place by its declared error besides."""
    day, ut = FIRST_NIGHT, _start_ut()
    delta = earth_jupiter_au(day, ut) * AU_METRES
    scene.set_axes(2)
    scene.set_step_size(decimal("3600", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.add_body(
        "Jupiter",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        gm=jupiter_gm().value,
        radius=decimal("71492000", METRE),
    )
    for moon in MOONS:
        a = Quantity(jpl_axis(moon).value, METRE)  # the table's centre, the run's start
        east, rate = _horizons_offset(moon, day, ut)
        cosine = max(-1.0, min(1.0, -east / ARCMINUTES_PER_RADIAN * delta / a.value))
        sine = math.sqrt(1.0 - cosine * cosine) * (-1.0 if rate < 0.0 else 1.0)
        c, s = decimal(repr(cosine), DIMENSIONLESS), decimal(repr(sine), DIMENSIONLESS)
        speed = TWO * PI * a / Quantity(sidereal_period(moon).value, SECOND)
        scene.add_body(
            moon,
            x=Vector2(c * a, s * a),
            v=Vector2(-s * speed, c * speed),
            mass=decimal("1", KILOGRAM),
        )
    last_day, last_hours = NIGHTS[-1][0], float(NIGHTS[-1][1])
    end = (last_day - day) * 24.0 + sunsets()[last_day] + last_hours + 0.5 - ut
    scene.stop_at_time(decimal(repr(round(end + 1.0) * 3600), SECOND))


def run_minutes(scene, day, hours, moons):
    """The run's offset east of Jupiter, minutes of arc, of the moon (or the pair seen as one
    dot) over Galileo's hour read to half an hour either side: every sample from the last at
    or before the window's start to the first at or after its end, so that the samples
    bracket it, -x / Delta with Delta Horizons's range for that hour. None if the run has not
    reached it."""
    jupiter = named(scene, "Jupiter")
    start = ((day - FIRST_NIGHT) * 24.0 + sunsets()[day] + float(hours) - _start_ut()) * 3600.0
    window = (start - 1800.0, start + 1800.0)
    jupiter_trace = scene.trace(jupiter.id)
    times = jupiter_trace.time
    if not times or times[-1] < window[1]:
        return None
    centre_x = jupiter_trace.column("x", 0)
    delta = earth_jupiter_au(day, sunsets()[day] + float(hours)) * AU_METRES
    first = max(k for k, t in enumerate(times) if t <= window[0])
    last = min(k for k, t in enumerate(times) if t >= window[1])
    values = []
    for moon in moons:
        xs = scene.trace(named(scene, moon).id).column("x", 0)
        values += [-(xs[k] - centre_x[k]) / delta * ARCMINUTES_PER_RADIAN
                   for k in range(first, last + 1)]  # fmt: skip
    low, high = min(values), max(values)
    return Quantity((low + high) / 2.0, DIMENSIONLESS, radius=(high - low) / 2.0)


def _galileos_moons_evidence(scene):
    rows = []
    for moon in MOONS:
        rows.append(
            (
                "Today's synodic period: 1/T_sid - 1/T_Jupiter",
                synodic_period(moon),
                galileo_period(moon),
            )
        )
        rows.append(("Today's sidereal period (NASA)", sidereal_period(moon), galileo_period(moon)))
    for moon in MOONS:
        rows.append(("JPL (JUP365): Jupiter's G M", jupiter_gm().range, galileo_gm(moon)))
    for moon in MOONS:
        rows.append(
            (
                f"Kepler's third law today: {moon}'s period and radius, J2, the moons",
                gm_from_orbit(moon, sidereal_period(moon)),
                jupiter_gm(),
            )
        )
    callisto_days = synodic_period("Callisto") / decimal("86400", SECOND)
    rows.append(
        (
            "Today's synodic period of Callisto, days",
            callisto_days,
            GALILEOS_MOONS["Galileo 1610: the outermost moon's period, days"],
        )
    )
    for day, hours, _, dots in NIGHTS:
        for _, moons, _ in dots:
            seen = run_minutes(scene, day, hours, moons)
            if seen is None:
                continue
            label = f"Galileo, 1610 Jan. {day} +{hours} h: {' and '.join(moons)}"
            rows.append(
                (
                    "Newton's law in the scene, from Horizons's places on 7 January",
                    seen,
                    GALILEOS_MOONS[label],
                )
            )
    return rows  # fmt: skip


TIER5_NEWTON_2_PRESETS = [
    Preset(
        "GALILEOS_MOONS_1610",
        "Galileo's moons of Jupiter, January 1610",
        "Jupiter's four moons as Galileo saw them from Padua, the Earth straight down the page: "
        "the run's offsets east of Jupiter beside the minutes he printed, within his 'one or "
        "two minutes'. His periods of 1612 fit the synodic ones best, Callisto's 16 d 18 h "
        "0.15σ from today's 16 d 18.09 h and 2.7σ from the sidereal, which his grain does not "
        "exclude; each weighs Jupiter within 0.3σ of JPL's G M.",
        galileos_moons_1610,
        focus="Jupiter",
        view="plane",
        tier=5,
        evidence=_galileos_moons_evidence,
        shows=("position", "velocity"),
    ),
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
