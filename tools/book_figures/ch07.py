"""Chapter 7's figures, "Universal gravitation": each drawn from the engine's own
arithmetic (physics/gravitation/) or from a source's printed figures, cited where
they are held.

Each function returns one SVG element as text, for {{svg:ch07.NAME}}.
"""

import functools
import math
from fractions import Fraction
from types import SimpleNamespace

from book_figures.ch0_marks import (
    SERIES,
    Frame,
    bar,
    clipped,
    decades,
    dots,
    key,
    line,
    number,
    segment,
    svg,
    text,
    ticks,
    title,
)
from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Dimension,
    decimal,
)
from mathematics.geometry.vector import Vector2
from mathematics.core.units_dynamics import KILOGRAM
from physics.gravitation import gravity, laws as integrators
from physics.gravitation.units import EARTH_GM, EARTH_RADIUS, G
from simulation.epistemic.data import Source, compare, measured, stated
from simulation import world as world_module

# --- Newton's Moon test (Principia, 3rd ed., Book III, Prop. IV) -----------------------------

PRINCIPIA = Source(
    "I. Newton, Philosophiae Naturalis Principia Mathematica, 3rd ed. (London, 1726), "
    "translated and annotated by Ian Bruce",
    where="Book III, Prop. III, Corollary, and Prop. IV",
    url="https://www.17centurymaths.com/contents/newton/book3s1.pdf",
)
# Newton's inputs, as Prop. IV prints them.
CIRCUMFERENCE_FT = Fraction(123249600)  # the Earth's circumference, Paris feet (Picard)
PERIOD_MIN = Fraction(27 * 24 * 60 + 7 * 60 + 43)  # 27 d 7 h 43 min, sidereal
SUN_FACTOR = Fraction(178 * 40 + 29, 177 * 40 + 29)  # Prop. III, Cor.: 178 29/40 to 177 29/40
# The distances of the Moon, in Earth radii, Prop. IV lists from each astronomer.
DISTANCES = (
    ("Tycho", Fraction(113, 2)),
    ("Ptolemy", Fraction(59)),
    ("Vendelin, Huygens", Fraction(60)),
    ("Copernicus", Fraction(181, 3)),
    ("Street", Fraction(302, 5)),
)
LINES_PER_FOOT = 144  # 12 inches of 12 lines
NEWTON_FALL_LINES = Fraction(15 * 144 + 12 + 1) + Fraction(4, 9)  # 15 ft 1 in 1 4/9 lines
HUYGENS_FALL_LINES = Fraction(15 * 144 + 12 + 1) + Fraction(7, 9)  # 15 ft 1 in 1 7/9 lines


def _engine_fraction(q):
    return Fraction(q.value)


def moon_fall_feet(radii, sun=False):
    """The fall in one second at the Earth's surface that the Moon's orbit implies, in Paris
    feet: the versed sine of a minute's arc at `radii` Earth radii, times 60², over 60²,
    worked by the engine's arithmetic. sun: Newton's correction for the Sun's pull."""
    radius = decimal(str(float(CIRCUMFERENCE_FT)), DIMENSIONLESS) / (2.0 * math.pi)
    r = radius * float(radii)
    turn = decimal(str(int(PERIOD_MIN)), DIMENSIONLESS)
    # versed sine of the arc 2 pi / T, to fourth order: r (theta^2/2 - theta^4/24)
    theta = (2.0 * math.pi) / turn
    fall = r * (theta * theta * 0.5 - theta * theta * theta * theta * (1.0 / 24.0))
    fall = fall * float(radii * radii / 3600)  # the inverse square, and a second for a minute
    if sun:
        fall = fall * float(SUN_FACTOR)
    return fall


def moon_test():
    """The fall in the first second at the Earth's surface, inferred from the Moon by
    the inverse square, for each distance Newton lists, beside Huygens's pendulum."""
    rows = [(name, moon_fall_feet(k)) for name, k in DISTANCES]
    newton = moon_fall_feet(60, sun=True)
    huygens = float(HUYGENS_FALL_LINES) / LINES_PER_FOOT
    frame = Frame(150, 34, 380, 230, (12.2, 15.6), (0, len(rows) + 2.6))
    body = [frame.axes(ticks(12.4, 15.6, 0.4, digits=1), [], "fall in the first second, Paris feet")]
    for k, (name, fall) in enumerate(rows):
        y = len(rows) + 1.8 - k
        body.append(text(frame.left - 8, frame.y(y) + 4, f"{name}, {float(DISTANCES[k][1]):.4g} R", "end", "ink-2", 10))
        body.append(dots(frame, [(fall.value, y)], "range", 3.4))
    y = 1.4
    body.append(text(frame.left - 8, frame.y(y) + 4, "60 R, Sun removed", "end", "ink", 10))
    body.append(dots(frame, [(newton.value, y)], "truth", 4.0))
    body.append(segment(frame.x(huygens), frame.top, frame.x(huygens), frame.top + frame.height, "pass", 1.6, "5 3"))
    body.append(text(frame.x(huygens) - 6, frame.top + 12, "Huygens's pendulum", "end", "pass", 10))
    body.append(text(frame.x(huygens) - 6, frame.top + 25, f"{huygens:.4f} ft", "end", "pass", 10))
    body.append(text(frame.x(newton.value) - 8, frame.y(y) + 4, f"{newton.value:.4f} ft", "end", "truth", 10))
    body.append(key(160, 322, [
        ("range", "inferred from the Moon at each distance Newton lists", "dot"),
        ("truth", "at 60 radii, with Newton's correction for the Sun", "dot"),
    ]))  # fmt: skip
    return svg(560, 362, "The Moon test: falls inferred from each listed distance of the Moon", "".join(body))


# --- Kepler's third law: Newton's table (Phenomenon IV) and NASA's -----------------------------

NEWTON_TABLE = (  # (planet, periodic time in days, Kepler's, Boulliau's, from the times)
    ("Mercury", "87.9692", 38806, 38585, 38710),
    ("Venus", "224.6176", 72400, 72398, 72333),
    ("Earth", "365.2565", 100000, 100000, 100000),
    ("Mars", "686.9785", 152350, 152350, 152369),
    ("Jupiter", "4332.514", 519650, 522520, 520096),
    ("Saturn", "10759.275", 951000, 954198, 954006),
)
NASA = Source(
    "D. R. Williams, Planetary Fact Sheets, NASA Space Science Data Coordinated Archive",
    where="each planet's sheet: semimajor axis (10^6 km) and sidereal orbit period (days); "
    "retrieved 2026-10-06",
    url="https://nssdc.gsfc.nasa.gov/planetary/factsheet/",
)
NASA_TABLE = (  # (planet, semimajor axis in 10^6 km, sidereal period in days)
    ("Mercury", "57.909", "87.969"),
    ("Venus", "108.210", "224.701"),
    ("Earth", "149.598", "365.256"),
    ("Mars", "227.956", "686.980"),
    ("Jupiter", "778.479", "4332.589"),
    ("Saturn", "1432.041", "10755.699"),
)


def _kepler_distance(period, earth_period):
    """The distance, Earth's = 1, that the third law gives a period: (T / T_E)^(2/3)."""
    return (period / earth_period) ** (2.0 / 3.0)


def kepler_rows():
    """Each planet's distances, as parts per thousand off the third law's distance from its
    period: (planet, Kepler's, Boulliau's, NASA's)."""
    earth_t = float(NEWTON_TABLE[2][1])
    nasa_earth_a, nasa_earth_t = float(NASA_TABLE[2][1]), float(NASA_TABLE[2][2])
    out = []
    for (name, t, kep, bou, _), (_, a, nt) in zip(NEWTON_TABLE, NASA_TABLE):
        law = _kepler_distance(float(t), earth_t) * 100000
        nasa_law = _kepler_distance(float(nt), nasa_earth_t)
        nasa = float(a) / nasa_earth_a
        out.append((name, 1000 * (kep / law - 1), 1000 * (bou / law - 1), 1000 * (nasa / nasa_law - 1)))
    return out


def kepler_third():
    """Kepler's and Boulliau's distances of the planets as parts per thousand off the
    distance the third law gives each planet's period, all from Newton's table."""
    rows = kepler_rows()
    frame = Frame(76, 34, 440, 220, (-0.5, len(rows) - 0.5), (-6, 6))
    xt = [(k, name) for k, (name, *_rest) in enumerate(rows)]
    body = [frame.axes(xt, ticks(-6, 6, 2), "", "off the third law, parts per thousand")]
    body.append(segment(frame.left, frame.y(0), frame.left + frame.width, frame.y(0), "truth", 1.6))
    for k, (_, kep, bou, nasa) in enumerate(rows):
        body.append(dots(frame, [(k - 0.12, kep)], SERIES[0], 3.8))
        body.append(dots(frame, [(k + 0.12, bou)], SERIES[2], 3.8))
        for x, v in ((k - 0.12, kep), (k + 0.12, bou)):
            if abs(v) > 0.2:
                body.append(text(frame.x(x), frame.y(v) + (15 if v < 0 else -8), f"{v:+.1f}".replace("-", "−"), "middle", "ink-2", 9))
    body.append(key(92, 300, [
        (SERIES[0], "Kepler's distances, as Newton tabulates them", "dot"),
        (SERIES[2], "Boulliau's", "dot"),
        ("truth", "the third law, a ∝ T^(2/3), the Earth's distance as the unit"),
    ]))  # fmt: skip
    return svg(560, 350, "Planetary distances against Kepler's third law", "".join(body))


# --- Cavendish's 29 determinations ----------------------------------------------------------

CAVENDISH = Source(
    "H. Cavendish, 'Experiments to determine the density of the earth', Philosophical "
    "Transactions 88 (1798), 469-526; the 29 values as tabulated by S. M. Stigler, 'Do robust "
    "estimators deal with real data?', Annals of Statistics 5 (1977), 1055-1098",
    where="the HistData package's Cavendish data frame, via Rdatasets, retrieved 2026-10-06",
    url="https://vincentarelbundock.github.io/Rdatasets/csv/HistData/Cavendish.csv",
)
CAVENDISH_VALUES = (
    "5.5", "5.61", "4.88", "5.07", "5.26", "5.55", "5.36", "5.29", "5.58", "5.65",
    "5.57", "5.53", "5.62", "5.29", "5.44", "5.34", "5.79", "5.10", "5.27", "5.39",
    "5.42", "5.47", "5.63", "5.34", "5.46", "5.30", "5.75", "5.68", "5.85",
)  # fmt: skip
WATER = Dimension(mass=1, length=-3)


def _mean_and_error(values):
    """The mean of repeated readings and its standard uncertainty, s / sqrt(n)."""
    n = len(values)
    mean = sum(values) / n
    s = math.sqrt(sum((v - mean) ** 2 for v in values) / (n - 1))
    return mean, s / math.sqrt(n)


@functools.lru_cache(maxsize=None)
def cavendish_numbers():
    """(as printed, as he averaged, modern density's quantity, comparison) for the Earth's
    mean density in units of water's: Cavendish's mean, with 4.88 read as he read it, and
    the engine's 3 GM / (4 pi G R^3) over 1000 kg/m^3."""
    values = [float(v) for v in CAVENDISH_VALUES]
    printed = _mean_and_error(values)
    read = list(values)
    read[2] = 5.88  # Cavendish averaged the third value as 5.88 (Stigler; Baily)
    averaged = _mean_and_error(read)
    water = decimal("1000", WATER)
    density = 3.0 * EARTH_GM / (4.0 * math.pi * G * EARTH_RADIUS**3) / water
    m = measured("the Earth's mean density, water = 1", f"{printed[0]:.4f}",
                 f"{printed[1]:.4f}", DIMENSIONLESS, CAVENDISH)  # fmt: skip
    verdict = compare("Newton with CODATA's G and IERS's GM", density, m)
    return printed, averaged, density, verdict


def cavendish_density():
    """Cavendish's 29 determinations in order, their mean with its standard uncertainty,
    and the density the engine computes from G, the Earth's GM and its radius."""
    values = [float(v) for v in CAVENDISH_VALUES]
    printed, averaged, density, _ = cavendish_numbers()
    frame = Frame(64, 30, 450, 220, (0, 30), (4.8, 6.0))
    body = [frame.axes(ticks(0, 30, 5), ticks(4.8, 6.0, 0.2, digits=1), "determination", "density, water = 1")]
    body.append(segment(frame.x(6.5), frame.top, frame.x(6.5), frame.top + frame.height, "ink-3", 1.0, "3 3"))
    body.append(text(frame.x(6.6) + 4, frame.top + 12, "stiffer wire from here", "start", "ink-3", 10))
    mean, err = printed
    marks = [
        f'<rect x="{frame.left:.1f}" y="{frame.y(mean + err):.1f}" width="{frame.width:.1f}" '
        f'height="{frame.y(mean - err) - frame.y(mean + err):.1f}" style="fill:var(--range, #1d5fc8);fill-opacity:0.16"/>',
        line(frame, [(0, mean), (30, mean)], "range", 1.6),
        line(frame, [(0, density.value), (30, density.value)], "truth", 2.0),
        line(frame, [(0, averaged[0]), (30, averaged[0])], "ink-3", 1.2, "5 3"),
        dots(frame, [(k + 1, v) for k, v in enumerate(values)], "ink", 3.0),
    ]
    body.append(clipped(frame, "ch07-cavendish", "".join(marks)))
    body.append(text(frame.x(3.3), frame.y(4.88) + 4, "4.88", "start", "ink-2", 10))
    body.append(key(80, 300, [
        ("range", f"the mean of the 29, {mean:.3f} ± {err:.3f} (one standard uncertainty)", "band"),
        ("ink-3", f"Cavendish's 5.48: the mean with 4.88 read as 5.88, {averaged[0]:.3f}", "dash"),
        ("truth", f"3 GM / (4π G R³) from CODATA and IERS, {density.value:.4f}"),
    ]))  # fmt: skip
    return svg(560, 360, "Cavendish's determinations of the Earth's density", "".join(body))


# --- the uniform field as Newton's limit -----------------------------------------------------

HEIGHTS = tuple(10.0 ** (k / 4) for k in range(0, 27))  # 1 m to 3.2 x 10^6 m


@functools.lru_cache(maxsize=None)
def uniform_rows():
    """(h, |what g h leaves out of the rise|, the bound g h^2 / R), per kilogram, J/kg,
    for the Earth, each by the engine (gravity.potential_rise, surface_gravity,
    surface_truncation)."""
    mass = EARTH_GM / G
    g = gravity.surface_gravity(mass, EARTH_RADIUS)
    rows = []
    for h in HEIGHTS:
        height = decimal(repr(h), METRE)
        rise = gravity.potential_rise(mass, EARTH_RADIUS, EARTH_RADIUS + height)
        missed = abs(g.value * h - rise.value)
        bound = gravity.surface_truncation(mass, EARTH_RADIUS, height).value
        rows.append((h, missed, bound, g.value * h))
    return rows


def uniform_limit():
    """What the uniform potential g h leaves out of Newton's rise, against the height, beside
    the bound g h² / R, on log scales."""
    rows = uniform_rows()
    frame = Frame(76, 30, 440, 230, (1, 1e7), (1e-7, 1e7), xlog=True, ylog=True)
    body = [frame.axes(decades(0, 7), decades(-7, 7, 2), "height above the ground, m", "J/kg")]
    marks = [
        line(frame, [(h, b) for h, _, b, _ in rows], "range", 2.2),
        line(frame, [(h, m) for h, m, _, _ in rows if m > 0], "truth", 2.0, "6 3"),
        line(frame, [(h, gh) for h, _, _, gh in rows], "ink-3", 1.4),
    ]
    body.append(clipped(frame, "ch07-uniform", "".join(marks)))
    body.append(dots(frame, [(490.0, uniform_rows_at(490.0))], "truth", 3.4))
    body.append(text(frame.x(490.0) + 6, frame.y(uniform_rows_at(490.0)) + 14, "0.370 J/kg at 490 m", "start", "truth", 10))
    body.append(key(92, 312, [
        ("ink-3", "g h, the uniform field's rise"),
        ("range", "g h² / R, the bound on what it leaves out"),
        ("truth", "g h minus Newton's rise G M h / (R (R + h)), worked by the engine", "dash"),
    ]))  # fmt: skip
    return svg(560, 370, "What the uniform field leaves out of Newton's potential", "".join(body))


def uniform_rows_at(h):
    """g h minus Newton's rise at the height h, for the Earth, J/kg."""
    mass = EARTH_GM / G
    g = gravity.surface_gravity(mass, EARTH_RADIUS)
    rise = gravity.potential_rise(mass, EARTH_RADIUS, EARTH_RADIUS + decimal(repr(h), METRE))
    return g.value * h - rise.value


# --- Mercury's ellipse and Kepler's second law -------------------------------------------------


def nominal_run(sources, start, speed, dt, steps, method="velocity verlet"):
    """A body's nominal places and velocities, stepped by the engine's integrator
    (world_module.World's step, on the nominal run) about fixed masses: [(t, x, v)]."""
    law = integrators.fixed_masses(sources)
    body = SimpleNamespace(x=start, v=speed, mass=decimal("1", KILOGRAM))
    world = world_module.World([body], law, method)
    x, v = [start.nominal()], [speed.nominal()]
    out = [(0.0, x[0], v[0])]
    for k in range(steps):
        x, v, _ = world._advance(x, v, dt)
        x, v = [x[0].nominal()], [v[0].nominal()]
        out.append(((k + 1) * dt.value, x[0], v[0]))
    return out


SUN_MASS = "1.989e30"


@functools.lru_cache(maxsize=None)
def mercury_run():
    """Mercury from perihelion, 46.0 million km at 58.98 km/s, stepped every 2 h by Verlet
    for 90 days, as the preset MERCURY_ELLIPSE starts it."""
    sun = [(decimal(SUN_MASS, KILOGRAM), Vector2(0.0 * METRE, 0.0 * METRE))]
    start = Vector2(decimal("4.6e10", METRE), 0.0 * METRE)
    speed = Vector2(0.0 * METRE_PER_SECOND, decimal("58980", METRE_PER_SECOND))
    return nominal_run(sun, start, speed, decimal("7200", SECOND), 1080)


def mercury_numbers():
    """(aphelion distance m, speed there m/s, time s, period s): the run's farthest point,
    and its return to the perihelion's axis."""
    run = mercury_run()
    far = max(run, key=lambda row: row[1].magnitude().value)
    period = None
    for (t0, x0, _), (t1, x1, _) in zip(run, run[1:]):
        if t0 > 3e6 and x0[1].value < 0.0 <= x1[1].value:
            period = t0 + (t1 - t0) * (-x0[1].value) / (x1[1].value - x0[1].value)
    return far[1].magnitude().value, far[2].magnitude().value, far[0], period


def mercury_ellipse():
    """Mercury's orbit from the engine's run, with the sectors it sweeps in equal times of
    8 days shaded: thin near the Sun, wide far from it, equal in area."""
    run = mercury_run()
    scale = 1e9
    frame = Frame(60, 20, 440, 440 * 124.0 / 127.0, (-75, 52), (-62, 62))
    body = []
    every = 96  # 96 steps of 2 h: 8 days
    for k in range(0, len(run) - every, every):
        if (k // every) % 2:
            continue
        arc = [(0.0, 0.0)] + [(r[1][0].value / scale, r[1][1].value / scale) for r in run[k : k + every + 1]]
        drawn = " ".join(f"{frame.x(a):.1f},{frame.y(b):.1f}" for a, b in arc)
        body.append(f'<polygon points="{drawn}" style="fill:var(--range, #1d5fc8);fill-opacity:0.18;stroke:none"/>')
    body.append(line(frame, [(r[1][0].value / scale, r[1][1].value / scale) for r in run], "range", 1.8))
    body.append(dots(frame, [(0.0, 0.0)], "refuse", 6.0))
    far, speed, when, period = mercury_numbers()
    body.append(text(frame.x(46.0) - 4, frame.y(0) - 8, "46.0 × 10⁹ m, 58.98 km/s", "end", "ink-2", 10))
    body.append(text(frame.x(-far / scale) + 4, frame.y(0) - 8, f"{far / scale:.3f} × 10⁹ m, {speed / 1000:.3f} km/s", "start", "ink-2", 10))
    body.append(text(frame.x(0) + 8, frame.y(0) + 16, "Sun", "start", "refuse", 10))
    body.append(title(60, frame.top + frame.height + 30, f"each shaded sector: 8 days; period {period / 86400:.2f} days"))
    return svg(560, round(frame.top + frame.height + 46), "Mercury's ellipse with sectors of equal time", "".join(body))


# --- Chapter 7 of the rewrite, "Collisions and the quantity of motion" (tools/book_figures/part1_motion.py) ---

from book_figures.part1_motion import (  # noqa: E402,F401
    boat,
    construction,
    descartes_rules,
    prop_viii,
    wallis_run,
)
