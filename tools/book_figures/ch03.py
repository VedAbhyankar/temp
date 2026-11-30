"""Chapter 3's figures, "Space": two balls level at every moment, launches at complementary
angles, Galileo's horizontal projections on folio 116v, the stone from the mast seen from
the shore and the deck, and the length of one displacement under three metrics.

Each function returns one SVG element as text, for {{svg:ch03.NAME}}. Every motion is the
engine's Tier 1 calculator (physics/kinematics/vector_closed_form.py) and every length its
metric (mathematics/metric.py); folio 116v's figures are copied from the sources
named beside them.
"""

import math

from book_figures.ch0_marks import (
    Frame,
    arrow,
    dots,
    key,
    line,
    number,
    segment,
    shade,
    svg,
    text,
    ticks,
    title,
)
from mathematics.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)
from physics.kinematics import vector_closed_form as closed_form
from mathematics.angles import degrees, polar
from mathematics.metric import CHEBYSHEV, EUCLIDEAN, MANHATTAN
from mathematics.vector import Vector2
from simulation.data import Source, compare, scatter_estimated


def metres(x, y):
    return Vector2(decimal(str(x), METRE), decimal(str(y), METRE))


def speeds(x, y):
    return Vector2(decimal(str(x), METRE_PER_SECOND), decimal(str(y), METRE_PER_SECOND))


PULL = Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))


def _place(x0, v0, t):
    """The calculator's (x, y) at time t, in metres."""
    p = closed_form.position_at(x0, v0, PULL, decimal(repr(t), SECOND))
    return p[0].value, p[1].value


# --- rolled off a table, and dropped ----------------------------------------------------------


def rolled_and_dropped():
    """ROLLED_OFF_A_TABLE's two balls every 0.05 s from the calculator: one rolled off at
    3 m/s, one let go beside it; each pair of places at one moment joined by a level line."""
    top = metres(0, "1.225")
    rolled, dropped = speeds(3, 0), speeds(0, 0)
    frame = Frame(58, 26, 420, 210, (-0.1, 1.65), (0, 1.3))
    body = [frame.axes(ticks(0, 1.5, 0.5, digits=1), ticks(0, 1.2, 0.4, digits=1), "along, m", "up, m")]
    for k in range(11):
        t = k * 0.05
        (xr, yr), (xd, yd) = _place(top, rolled, t), _place(top, dropped, t)
        body.append(segment(frame.x(xd), frame.y(yd), frame.x(xr), frame.y(yr), "ink-3", 0.8, "2 3"))
        body.append(dots(frame, [(xd, yd)], "truth", 3.0))
        body.append(dots(frame, [(xr, yr)], "range", 3.4))
    x_end, _ = _place(top, rolled, 0.5)
    body.append(text(frame.x(x_end), frame.y(0) - 8, f"{number(x_end, 3)} m at 0.5 s", "end", "range", 10))
    body.append(key(300, 46, [("range", "rolled off at 3 m/s", "dot"), ("truth", "let go beside it", "dot")]))
    return svg(500, 280, "A ball rolled off a table and a ball dropped beside it, level at every moment", "".join(body))


# --- complementary angles ----------------------------------------------------------------------


def launch(speed, angle_degrees):
    """A launch velocity from a speed and an angle, the engine's polar with proven sines."""
    return polar(decimal(speed, METRE_PER_SECOND), degrees(decimal(angle_degrees, DIMENSIONLESS)))


def landing(speed, angle_degrees):
    """(the time of flight, the range) from the origin on level ground, each a quantity."""
    v0 = launch(speed, angle_degrees)
    origin = metres(0, 0)
    times = closed_form.times_at(origin, v0, PULL, 1, 0.0 * METRE)
    flight = max(times, key=lambda q: q.value)
    return flight, closed_form.position_at(origin, v0, PULL, flight)[0]


ANGLES = ("15", "30", "45", "60", "75")


def launch_angles():
    """Paths at 20 m/s and 15° to 75°: the calculator's parabolas, complementary angles
    landing at one place."""
    frame = Frame(58, 26, 440, 210, (0, 44), (0, 20))
    body = [frame.axes(ticks(0, 40, 10), ticks(0, 20, 5), "along, m", "up, m")]
    origin = metres(0, 0)
    for i, angle in enumerate(ANGLES):
        v0 = launch("20", angle)
        flight, reach = landing("20", angle)
        points = [_place(origin, v0, flight.value * k / 60) for k in range(61)]
        ink = ("#0d6577", "#c2185b", "#1d5fc8", "#c2185b", "#0d6577")[i]
        body.append(line(frame, points, ink, 1.8, None if angle in ("15", "45", "75") else "6 3"))
        peak = max(points, key=lambda p: p[1])
        body.append(text(frame.x(peak[0]), frame.y(peak[1]) - 6, f"{angle}°", "middle", "ink-2", 10))
    for angle in ("15", "30", "45"):
        _, reach = landing("20", angle)
        body.append(text(frame.x(reach.value), frame.y(0) - 6 - 12 * ANGLES.index(angle),
                         f"{number(reach.value, 5)} m", "end", "ink", 10))  # fmt: skip
    return svg(520, 280, "Launches at 20 m/s from 15 to 75 degrees", "".join(body))


# --- folio 116v ----------------------------------------------------------------------------------

FOLIO_116V = Source(
    "Galileo Galilei, Ms. Gal. 72, folio 116v: the measured distances as Drake read them "
    "(Galileo at Work, 1978), reprinted by Dickey and Arnold, Journal of Statistics "
    "Education 3, no. 1 (1995), Table 1b",
    where="Table 1b, 'Ramp + Shelf'",
    url="https://jse.amstat.org/v3n1/datasets.dickey.html",
)
# (release height above the table, distance travelled before landing), punti, as printed.
TABLE_116V = (("300", "800"), ("600", "1172"), ("800", "1328"), ("828", "1340"), ("1000", "1500"))
# Galileo's own predictions on the folio, 800 √(h/300), in text blocks C01, C06, C07, C08.
GALILEO_116V = (("600", "1131"), ("800", "1306"), ("828", "1329"), ("1000", "1460"))


def fit_116v():
    """The scale k of d = k √h fitted in logarithms, as the engine reads a table's scatter."""
    return math.exp(sum(math.log(float(d)) - 0.5 * math.log(float(h)) for h, d in TABLE_116V) / 5)


def measured_116v():
    """The distances as Measurements, sigma from the scatter about d = k √h (A0.40)."""
    k = fit_116v()
    predictions = [decimal(repr(k * math.sqrt(float(h))), DIMENSIONLESS) for h, _ in TABLE_116V]
    return scatter_estimated([h for h, _ in TABLE_116V], [d for _, d in TABLE_116V], DIMENSIONLESS,
                             "d = k sqrt h", predictions, 1, FOLIO_116V)  # fmt: skip


def verdicts_116v():
    """For each height: (h, d, k √h, its verdict, c h, its verdict and separation), the
    rival c h being a horizontal speed in proportion to the height."""
    k = fit_116v()
    c = math.exp(sum(math.log(float(d)) - math.log(float(h)) for h, d in TABLE_116V) / 5)
    rows = []
    for (h, _), m in zip(TABLE_116V, measured_116v()):
        root = compare("square root", decimal(repr(k * math.sqrt(float(h))), DIMENSIONLESS), m)
        prop = compare("in proportion", decimal(repr(c * float(h)), DIMENSIONLESS), m)
        rows.append((float(h), m.value.value, k * math.sqrt(float(h)), root.verdict,
                     c * float(h), prop.verdict, prop.separation))  # fmt: skip
    return rows


def folio_116v():
    """Distance against release height: Galileo's measurements, his own predictions from the
    first, the fitted square root, and a distance in proportion to the height."""
    k = fit_116v()
    c = math.exp(sum(math.log(float(d)) - math.log(float(h)) for h, d in TABLE_116V) / 5)
    frame = Frame(64, 26, 430, 220, (0, 1100), (0, 2000))
    body = [frame.axes(ticks(0, 1000, 200), ticks(0, 2000, 500), "release height h, punti", "distance, punti")]
    body.append(line(frame, [(h, k * math.sqrt(h)) for h in range(0, 1101, 20)], "truth", 1.8))
    body.append(line(frame, [(0, 0), (1100, c * 1100)], "ink-3", 1.4, "5 4"))
    body.append(dots(frame, [(float(h), float(d)) for h, d in GALILEO_116V], "refuse", 3.4, hollow=True))
    body.append(dots(frame, [(float(h), float(d)) for h, d in TABLE_116V], "range", 3.6))
    for (h, d), (_, p) in zip(TABLE_116V[1:], GALILEO_116V):
        body.append(text(frame.x(float(h)) + 7, frame.y(float(d)) + 16, f"+{int(d) - int(p)}", "start", "ink-2", 10))
    body.append(key(80, 46, [("range", "measured, folio 116v", "dot"),
                             ("refuse", "Galileo's prediction, 800 √(h/300)", "dot"),
                             ("truth", f"fitted, {k:.1f} √h"),
                             ("ink-3", "distance in proportion to h", "dash")]))  # fmt: skip
    return svg(520, 290, "Galileo's horizontal projections on folio 116v against the square root of the height", "".join(body))


# --- the stone from the mast ---------------------------------------------------------------------


def mast():
    """A stone let go from the top of a 20 m mast on a ship at 5 m/s: its path over the shore
    and over the deck, and where it would land had it lost the ship's velocity."""
    top, ship = metres(0, 20), speeds(5, 0)
    fall = closed_form.times_at(top, speeds(0, 0), PULL, 1, 0.0 * METRE)
    t_land = max(q.value for q in fall)
    left = Frame(52, 34, 250, 200, (-2, 14), (0, 22))
    body = [title(52, 18, "seen from the shore"),
            left.axes(ticks(0, 12, 4), ticks(0, 20, 5), "along the shore, m", "")]  # fmt: skip
    path = [_place(top, ship, t_land * k / 40) for k in range(41)]
    body.append(line(left, path, "range", 2.0))
    for t in (0.0, t_land):
        body.append(segment(left.x(5 * t), left.y(0), left.x(5 * t), left.y(20), "ink-3", 2.4))
    body.append(dots(left, [(0.0, 0.0)], "refuse", 3.6, hollow=True))
    body.append(text(left.x(5 * t_land), left.y(21), f"mast at {number(t_land, 4)} s", "middle", "ink-2", 10))
    body.append(text(left.x(0) + 6, left.y(0) - 8, f"{number(5 * t_land, 3)} m behind", "start", "refuse", 10))
    right = Frame(370, 34, 200, 200, (-12, 4), (0, 22))
    body += [title(370, 18, "seen from the deck"),
             right.axes(ticks(-12, 4, 4), ticks(0, 20, 5), "along the deck, m", "")]  # fmt: skip
    body.append(segment(right.x(0), right.y(0), right.x(0), right.y(20), "ink-3", 2.4))
    body.append(line(right, [(x - 5 * t_land * k / 40, y) for k, (x, y) in enumerate(path)], "range", 2.0))
    body.append(dots(right, [(-5 * t_land, 0.0)], "refuse", 3.6, hollow=True))
    body.append(key(380, 284, [("range", "the stone", "dot"), ("refuse", "where it would land without the ship's speed", "dot")], size=10))
    return svg(600, 310, "The stone from the mast seen from the shore and from the deck", "".join(body))


# --- three metrics -------------------------------------------------------------------------------

METRICS = ((EUCLIDEAN, "range", "Euclidean"), (MANHATTAN, "truth", "taxicab"), (CHEBYSHEV, "refuse", "largest component"))


def metrics():
    """Left: the places at length 1 m from the origin under each metric. Right: the length of
    a displacement of 5 m (Euclidean) turned through each angle, under each metric."""
    left = Frame(40, 34, 200, 200, (-1.3, 1.3), (-1.3, 1.3))
    body = [title(40, 18, "places 1 m from the origin"),
            left.axes(ticks(-1, 1, 1), ticks(-1, 1, 1), "x, m", "")]  # fmt: skip
    turns = [k * 2 * math.pi / 120 for k in range(121)]
    for metric, ink, _ in METRICS:
        ring = []
        for phi in turns:
            v = polar(1.0 * METRE, decimal(repr(phi), DIMENSIONLESS))
            size = metric.length(v).value
            ring.append((v[0].value / size, v[1].value / size))
        body.append(line(left, ring, ink, 1.8))
    right = Frame(320, 34, 270, 200, (0, 90), (3, 7.5))
    body += [title(320, 18, "length of a 5 m displacement, turned"),
             right.axes(ticks(0, 90, 30), ticks(4, 7, 1), "angle turned, degrees", "m")]  # fmt: skip
    for metric, ink, _ in METRICS:
        points = []
        for k in range(0, 91, 2):
            v = polar(decimal("5", METRE), degrees(decimal(str(k), DIMENSIONLESS)))
            points.append((k, metric.length(v).value))
        body.append(line(right, points, ink, 1.8))
    body.append(key(330, 286, [(ink, words) for _, ink, words in METRICS], size=10))
    return svg(620, 350, "Lengths under the Euclidean, taxicab and largest-component metrics", "".join(body))


# --- a position and a displacement, from two origins -------------------------------------------------


def origin_and_displacement():
    """Two places A and B seen from two origins O and O′: the position vectors change with the
    origin, the displacement from A to B does not."""
    from book_figures.ch0_marks import arrow

    frame = Frame(40, 20, 460, 230, (-1, 9), (-1, 5))
    body = [frame.axes(ticks(0, 8, 2), ticks(0, 4, 2), "x, m", "y, m")]
    o1, o2, a, b = (0, 0), (7, 0.5), (2, 3), (5, 4)

    def vec(p, q, ink, width=2.0, dash=None):
        x0, y0, x1, y1 = frame.x(p[0]), frame.y(p[1]), frame.x(q[0]), frame.y(q[1])
        if dash:
            return segment(x0, y0, x1, y1, ink, width, dash) + arrow(x1 - (x1 - x0) * 0.02, y1 - (y1 - y0) * 0.02, (x1 - x0) * 0.02, (y1 - y0) * 0.02, ink, width, 7)
        return arrow(x0, y0, x1 - x0, y1 - y0, ink, width, 8)

    body.append(vec(o1, a, "range"))
    body.append(vec(o1, b, "range"))
    body.append(vec(o2, a, "refuse", 1.6, "5 3"))
    body.append(vec(o2, b, "refuse", 1.6, "5 3"))
    body.append(vec(a, b, "truth", 2.6))
    for p, words, dx in ((o1, "O", -12), (o2, "O′", 8), (a, "A", -14), (b, "B", 8)):
        body.append(f'<circle cx="{frame.x(p[0]):.1f}" cy="{frame.y(p[1]):.1f}" r="3.5" style="fill:var(--ink)"/>')
        body.append(text(frame.x(p[0]) + dx, frame.y(p[1]) - 6, words, "start", "ink", 12))
    body.append(text(frame.x(4.6), frame.y(4.6), "A to B: (3, 1) m from either origin", "end", "truth", 10))
    body.append(key(50, 300, [("range", "positions from O: (2, 3) and (5, 4) m"),
                              ("refuse", "positions from O′: (−5, 2.5) and (−2, 3.5) m", "dash")]))  # fmt: skip
    return svg(520, 340, "Positions from two origins, and the displacement that needs none", "".join(body))


# --- a path and its clock: the x-y path against x-t and y-t ----------------------------------------


def path_and_clock():
    """The 45° launch at 20 m/s as an x-y path with its moments marked, beside x against t and
    y against t: the path hides the time that the graphs put on an axis."""
    origin, v0 = metres(0, 0), launch("20", "45")
    flight, _ = landing("20", "45")
    times = [flight.value * k / 48 for k in range(49)]
    places = [_place(origin, v0, t) for t in times]
    left = Frame(50, 44, 250, 170, (0, 44), (0, 12))
    body = [title(50, 14, "the path, y against x"), left.axes(ticks(0, 40, 10), ticks(0, 10, 5), "x, m", "y, m")]
    body.append(line(left, places, "range", 1.8))
    marks = [(t, p) for t, p in zip(times, places)][::8]
    body.append(dots(left, [p for _, p in marks], "range", 3.2))
    for t, p in marks[1:-1]:
        body.append(text(left.x(p[0]), left.y(p[1]) - 8, f"{t:.2f} s", "middle", "ink-2", 9))
    top = Frame(380, 44, 170, 70, (0, 3.0), (0, 44))
    body.append(title(380, 14, "x against t"))
    body.append(top.axes(ticks(0, 3, 1), ticks(0, 40, 20), "", "x, m"))
    body.append(line(top, [(t, p[0]) for t, p in zip(times, places)], "range", 1.8))
    low = Frame(380, 180, 170, 70, (0, 3.0), (0, 12))
    body.append(title(380, 160, "y against t"))
    body.append(low.axes(ticks(0, 3, 1), ticks(0, 10, 5), "t, s", "y, m"))
    body.append(line(low, [(t, p[1]) for t, p in zip(times, places)], "range", 1.8))
    return svg(580, 300, "A launch as a path in the plane and as two graphs against time", "".join(body))


# --- the tangent and the normal along a projectile's path ----------------------------------------------


def projectile_split(t_text):
    """The intrinsic split of the 45° launch at 20 m/s under the pull of PULL, at time t:
    physics.kinematics.curvilinear.intrinsic on its constant-acceleration path."""
    from physics.kinematics.curvilinear import constant_acceleration, intrinsic

    path = constant_acceleration(metres(0, 0), launch("20", "45"), PULL)
    return intrinsic(path.state(decimal(t_text, SECOND)))


def apex_time():
    """The moment of the 45° launch's apex, v_y = 0, as a decimal text to seven figures."""
    v0 = launch("20", "45")
    return f"{(v0[1] / -PULL[1]).value:.7f}"


def tangent_normal():
    """The 45° launch's path with the unit tangent T and unit normal N drawn at three moments,
    the acceleration split into its two parts, and the osculating circle at the apex."""
    from book_figures.ch0_marks import arrow

    origin, v0 = metres(0, 0), launch("20", "45")
    flight, _ = landing("20", "45")
    frame = Frame(40, 20, 500, 250, (-2, 44), (-6, 18))
    body = [frame.axes(ticks(0, 40, 10), ticks(0, 15, 5), "x, m", "y, m")]
    pts = [_place(origin, v0, flight.value * k / 80) for k in range(81)]
    body.append(line(frame, pts, "ink-3", 1.4))
    scale = 3.0  # metres drawn for a unit vector
    apex = apex_time()
    for t_text in ("0.3", apex, "2.5"):
        s = projectile_split(t_text)
        x, y = _place(origin, v0, float(t_text))
        px, py = frame.x(x), frame.y(y)
        tx, ty = s.tangent[0].value, s.tangent[1].value
        body.append(arrow(px, py, frame.x(x + scale * tx) - px, frame.y(y + scale * ty) - py, "range", 2.2, 7))
        if s.unit_normal is not None:
            nx, ny = s.unit_normal[0].value, s.unit_normal[1].value
            body.append(arrow(px, py, frame.x(x + scale * nx) - px, frame.y(y + scale * ny) - py, "truth", 2.2, 7))
        body.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.5" style="fill:var(--ink)"/>')
    s = projectile_split(apex)
    xa, ya = _place(origin, v0, float(apex))
    radius = s.radius.value
    cx, cy = frame.x(xa), frame.y(ya - radius)
    rx = frame.x(xa + radius) - frame.x(xa)
    ry = frame.y(ya - radius) - frame.y(ya)
    from book_figures.ch0_marks import clipped

    body.append(clipped(frame, "ch03-osculating", f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
                'style="fill:none;stroke:var(--refuse);stroke-width:1.2;stroke-dasharray:5 4"/>'))  # fmt: skip
    body.append(text(frame.x(xa) + 6, frame.y(ya) - 10, f"apex, ρ = {number(radius, 4)} m", "start", "refuse", 10))
    body.append(key(60, 316, [("range", "T, the unit tangent"), ("truth", "N, the unit normal"),
                               ("refuse", "the osculating circle at the apex", "dash")]))  # fmt: skip
    return svg(560, 380, "The unit tangent and normal along a projectile's path", "".join(body))


def surface_pull():
    """The Earth's pull at its mean radius, g_R = G M / R², from Chapter 2's figure module."""
    from book_figures.ch02 import G_R

    return G_R


def sine_of_degrees(text):
    """The sine of an angle given in degrees, as a quantity with its range (A1.8)."""
    from mathematics.angles import sin

    return sin(degrees(decimal(text, DIMENSIONLESS)))


# --- right- and left-handed axes ------------------------------------------------------------------


def handed_axes():
    """Two sets of axes drawn in an oblique view: x, y, z right-handed, and its mirror image in
    a plane upright between them, whose x is reversed and which is left-handed."""
    from book_figures.ch0_marks import arrow

    body = []
    for cx, flip, label in ((150, 1, "right-handed"), (410, -1, "left-handed: x reversed")):
        cy = 150
        ends = {"x": (flip * 90, 0), "y": (0, -90), "z": (-55, 45)}
        for name, (dx, dy) in ends.items():
            ink = {"x": "range", "y": "truth", "z": "refuse"}[name]
            body.append(arrow(cx, cy, dx, dy, ink, 2.4, 9))
            body.append(text(cx + dx * 1.18, cy + dy * 1.18 + 4, name, "middle", ink, 13))
        body.append(text(cx, cy + 92, label, "middle", "ink-2", 11))
    body.append(segment(280, 40, 280, 230, "ink-3", 1.0, "4 4"))
    body.append(text(280, 30, "mirror", "middle", "ink-3", 10))
    return svg(560, 260, "Right-handed axes and their mirror image", "".join(body))


def exponent_116v():
    """The power b of d = c h^b fitted to folio 116v in logarithms, and its standard uncertainty
    from the scatter about that line (three degrees of freedom)."""
    xs = [math.log(float(h)) for h, _ in TABLE_116V]
    ys = [math.log(float(d)) for _, d in TABLE_116V]
    mx, my = sum(xs) / 5, sum(ys) / 5
    sxx = sum((x - mx) ** 2 for x in xs)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    residual = sum((y - my - b * (x - mx)) ** 2 for x, y in zip(xs, ys))
    return b, math.sqrt(residual / 3 / sxx)


def scatter_116v():
    """The scatter of folio 116v about d = k √h, as a share of each distance, in per cent."""
    m = measured_116v()[0]
    return 100 * m.sigma.value / m.value.value


def proportion_separations():
    """The least and the greatest separation, in σ, of the rival d = c h from the readings it
    disagrees with."""
    seps = [r[6] for r in verdicts_116v() if r[5] == "disagrees"]
    return min(seps), max(seps)


# --- 3.1: Sagredo's levelled gun (Dialogo, 1632, p. 148) ------------------------------------------

# The Florentine braccio as a range: 0.5506 to 0.5836 m, the project's range for Galileo's cubit
# (GALILEOS_INCLINED_PLANE's explainer); the figure draws its midpoint, the text quotes the range.
BRACCIO_LOW, BRACCIO_HIGH = 0.5506, 0.5836
BRACCIO = 0.5 * (BRACCIO_LOW + BRACCIO_HIGH)
SAGREDO_SHOTS = (1000, 4000, 6000, 10000)  # braccia, as Sagredo lists them
MUZZLE = 50.0  # m, a label: Sagredo gives the muzzle's height only by way of example


def _pull_vector():
    return Vector2(0.0 * METRE_PER_SECOND_SQUARED, -surface_pull())


def gun_fall_time():
    """The time of a fall from rest through MUZZLE metres under the Earth's pull g_R, t = √(2H/g_R)."""
    from mathematics.quantity import sqrt

    return sqrt(decimal("2", DIMENSIONLESS) * decimal(repr(MUZZLE), METRE) / surface_pull())


def sagredo_numbers():
    """Sagredo's figures of p. 148 converted with the braccio's range: the ship's twenty braccia, its speed
    over two beats of a pulse of 60 to 120 a minute (a label), the mast that two beats of fall imply, and
    the four ranges of the levelled gun, each (low, high) in metres, seconds or m/s."""
    g = surface_pull().value
    twenty = (20 * BRACCIO_LOW, 20 * BRACCIO_HIGH)
    beats = (2 * 60 / 120, 2 * 60 / 60)  # s: two beats at 120 and at 60 a minute
    speed = (twenty[0] / beats[1], twenty[1] / beats[0])
    mast = (0.5 * g * beats[0] ** 2, 0.5 * g * beats[1] ** 2)
    shots = [(n * BRACCIO_LOW, n * BRACCIO_HIGH) for n in SAGREDO_SHOTS]
    return {"twenty": twenty, "beats": beats, "speed": speed, "mast": mast, "shots": shots}


def sagredo_gun():
    """Sagredo's claim drawn from the calculator: level shots of 1000, 4000, 6000 and 10 000 braccia from a
    muzzle 50 m up, beside a stone let fall from the muzzle; the five places at 1, 2 and 3 s joined by
    level lines. Heights are drawn on a larger scale than distances, and the figure says by how much."""
    from figlib._draw import Placer

    t_f = gun_fall_time().value
    pull = _pull_vector()
    top = Vector2(0.0 * METRE, decimal(repr(MUZZLE), METRE))
    frame = Frame(70, 30, 500, 190, (-250, 6200), (0, 60))
    xt, yt = ticks(0, 6000, 2000), ticks(0, 50, 25)
    body = [frame.axes(xt, yt, "along the ground, m", "height, m")]
    placer = Placer(620, 290)
    placer.avoid_axes(frame, xt, yt, "along the ground, m", "height, m")
    body.append(
        f'<rect x="{frame.x(-200):.1f}" y="{frame.y(MUZZLE):.1f}" width="{frame.x(0) - frame.x(-200):.1f}" '
        f'height="{frame.y(0) - frame.y(MUZZLE):.1f}" style="fill:var(--ink-3, #999);fill-opacity:0.25"/>'
    )
    speeds_ = [0.0] + [n * BRACCIO / t_f for n in SAGREDO_SHOTS]

    def place(s, t):
        v0 = Vector2(decimal(repr(s), METRE_PER_SECOND), 0.0 * METRE_PER_SECOND)
        p = closed_form.position_at(top, v0, pull, decimal(repr(t), SECOND))
        return p[0].value, p[1].value

    paths = []
    for s in speeds_:
        pts = [(x, max(y, 0.0)) for x, y in (place(s, t_f * k / 60) for k in range(61))]
        paths.append(pts)
        body.append(line(frame, pts, "range" if s else "truth", 1.8 if s else 2.2))
        placer.avoid_path([(frame.x(x), frame.y(y)) for x, y in pts], 6)
    for t in (1.0, 2.0, 3.0):
        here = [place(s, t) for s in speeds_]
        body.append(segment(frame.x(here[0][0]), frame.y(here[0][1]), frame.x(here[-1][0]), frame.y(here[-1][1]),
                            "ink-3", 0.8, "2 3"))  # fmt: skip
        body.append(dots(frame, here, "ink", 2.6))
        placer.avoid_points([(frame.x(x), frame.y(y)) for x, y in here])
        body.append(placer.put(frame.x(here[-1][0]) + 8, frame.y(here[-1][1]) + 4, f"{t:g} s", "start", "ink-2", 10))
    for n, pts in zip(SAGREDO_SHOTS, paths[1:]):
        body.append(placer.put(frame.x(pts[-1][0]), frame.y(0) - 10, f"{n} br.", "middle", "range", 10))
    body.append(placer.put(frame.x(0) + 8, frame.y(0) - 10, "let fall", "start", "truth", 10))
    ratio = (frame.height / 60) / (frame.width / 6450)
    body.append(text(70, 280, f"all five reach the ground at {number(t_f, 5)} s; heights drawn {ratio:.0f} times "
                     "the scale of distances", "start", "ink-2", 10))  # fmt: skip
    return svg(620, 290, "Sagredo's levelled gun: four level shots and a stone let fall, level at every moment",
               "".join(body))  # fmt: skip


# --- 3.2: a walk in two orders; Galileo's Fig. 114; a scaled vector with its ranges -------------------


def walk_both_orders():
    """3 m east then 4 m north (solid) and 4 m north then 3 m east (dashed): the two routes are the opposite
    sides of a rectangle and end at one place; the sum (3, 4) m drawn from the start."""
    from figlib._draw import Placer

    frame = Frame(70, 24, 250, 250, (-0.5, 4.5), (-0.5, 4.5))
    xt, yt = ticks(0, 4, 1), ticks(0, 4, 1)
    body = [frame.axes(xt, yt, "east, m", "north, m")]
    placer = Placer(420, 350)
    placer.avoid_axes(frame, xt, yt, "east, m", "north, m")
    o, e, n, s = (0, 0), (3, 0), (0, 4), (3, 4)

    def vec(p, q, ink, width=2.2, dash=None):
        x0, y0, x1, y1 = frame.x(p[0]), frame.y(p[1]), frame.x(q[0]), frame.y(q[1])
        placer.avoid_path([(x0, y0), (x1, y1)], 5)
        if dash:
            f = 0.08
            return segment(x0, y0, x1 - (x1 - x0) * f, y1 - (y1 - y0) * f, ink, width, dash) + arrow(
                x1 - (x1 - x0) * f, y1 - (y1 - y0) * f, (x1 - x0) * f, (y1 - y0) * f, ink, width, 8
            )
        return arrow(x0, y0, x1 - x0, y1 - y0, ink, width, 8)

    body += [vec(o, e, "range"), vec(e, s, "range"), vec(o, n, "refuse", 1.8, "5 3"), vec(n, s, "refuse", 1.8, "5 3"),
             vec(o, s, "truth", 2.8)]  # fmt: skip
    for p in (o, s):
        body.append(f'<circle cx="{frame.x(p[0]):.1f}" cy="{frame.y(p[1]):.1f}" r="3.5" style="fill:var(--ink)"/>')
        placer.avoid_points([(frame.x(p[0]), frame.y(p[1]))])
    body.append(placer.put(frame.x(1.5), frame.y(0) - 8, "3 m east", "middle", "range", 11))
    body.append(placer.put(frame.x(3) + 8, frame.y(2) + 4, "4 m north", "start", "range", 11))
    body.append(placer.put(frame.x(0) + 8, frame.y(2.6) + 4, "4 m north", "start", "refuse", 11))
    body.append(placer.put(frame.x(1.5), frame.y(4) - 8, "3 m east", "middle", "refuse", 11))
    body.append(placer.put(frame.x(1.5) + 10, frame.y(2.0) + 4, "sum (3, 4) m", "start", "truth", 11, weight="600"))
    body.append(key(70, 322, [("range", "east first, then north"), ("refuse", "north first, then east", "dash")]))
    return svg(420, 350, "A walk of 3 m east and 4 m north in either order, and its sum", "".join(body))


def galileo_fig114():
    """Galileo's Fig. 114 of the Fourth Day (Crew and de Salvio, p. 266), redrawn: a body moves down the
    vertical ab with a uniform impeto of 3 and along bc with one of 4; in the same time the body moved by
    both describes the diagonal ac, 5 cubits and not 7."""
    from figlib._draw import Placer

    frame = Frame(70, 20, 260, 200, (-0.6, 4.6), (-0.6, 3.6))
    placer = Placer(400, 250)
    a, b, c = (0, 3), (0, 0), (4, 0)
    body = []

    def side(p, q, ink, width):
        placer.avoid_path([(frame.x(p[0]), frame.y(p[1])), (frame.x(q[0]), frame.y(q[1]))], 5)
        return segment(frame.x(p[0]), frame.y(p[1]), frame.x(q[0]), frame.y(q[1]), ink, width)

    body += [side(a, b, "ink", 1.6), side(b, c, "ink", 1.6), side(a, c, "truth", 2.4)]
    k = 10  # the right angle's mark, in pixels
    body.append(
        f'<path d="M{frame.x(0) + k:.1f},{frame.y(0):.1f} v{-k} h{-k}" '
        'style="fill:none;stroke:var(--ink-3, #999);stroke-width:1"/>'
    )
    for p, words, dx, dy in ((a, "a", -16, 4), (b, "b", -16, 12), (c, "c", 6, 14)):
        x, y = frame.x(p[0]) + dx, frame.y(p[1]) + dy
        body.append(text(x, y, words, "start", "ink", 13, italic=True))
        placer.avoid_box((x - 2, y - 12, x + 10, y + 4))
    body.append(placer.put(frame.x(0) - 10, frame.y(1.5) + 4, "3 cubits", "end", "ink-2", 11))
    body.append(placer.put(frame.x(2), frame.y(0) + 18, "4 cubits", "middle", "ink-2", 11))
    body.append(placer.put(frame.x(2.2), frame.y(1.7), "5 cubits", "start", "truth", 11, weight="600"))
    return svg(400, 250, "Galileo's Fig. 114: two uniform motions at right angles and the diagonal they compose",
               "".join(body))  # fmt: skip


def scaled_velocity():
    """A walker's velocity (1.2, 0.5) m/s read to its last digit, a time of 4.0 s read the same way, and
    their product t v, each component by the corner rule (A0.10 for the readings)."""
    from mathematics.quantity import quoted

    v = Vector2(quoted("1.2", METRE_PER_SECOND), quoted("0.5", METRE_PER_SECOND))
    t = quoted("4.0", SECOND)
    return v, t, v * t


def scaled_velocity_figure():
    """The velocity and the displacement t v as arrows, each with its range drawn as a box at its tip."""
    from figlib._draw import Placer

    v, t, d = scaled_velocity()
    frame = Frame(70, 24, 440, 200, (-0.3, 5.5), (-0.3, 2.6))
    xt, yt = ticks(0, 5, 1), ticks(0, 2, 1)
    body = [frame.axes(xt, yt, "east", "north")]
    placer = Placer(560, 300)
    placer.avoid_axes(frame, xt, yt, "east", "north")
    for vec, ink in ((v, "range"), (d, "truth")):
        x, y = vec[0], vec[1]
        body.append(shade(frame, x.lower, x.upper, y.lower, y.upper, ink, 0.22))
        x0, y0, x1, y1 = frame.x(0), frame.y(0), frame.x(x.value), frame.y(y.value)
        body.append(arrow(x0, y0, x1 - x0, y1 - y0, ink, 2.4, 8))
        placer.avoid_path([(x0, y0), (x1, y1)], 5)
        placer.avoid_box((frame.x(x.lower), frame.y(y.upper), frame.x(x.upper), frame.y(y.lower)))
    body.append(placer.put(frame.x(v[0].upper) + 6, frame.y(v[1].upper) - 4, "v = (1.2, 0.5) m/s", "start", "range", 11))
    body.append(placer.put(frame.x(d[0].upper) - 4, frame.y(d[1].upper) - 8, "t v, t = 4.0 s", "end", "truth", 11))
    body.append(text(70, 290, f"t v lies in [{number(d[0].lower, 4)}, {number(d[0].upper, 4)}] m east and "
                     f"[{number(d[1].lower, 4)}, {number(d[1].upper, 4)}] m north", "start", "ink-2", 10))  # fmt: skip
    return svg(560, 300, "A velocity read to its last digit, scaled by a time read the same way", "".join(body))
