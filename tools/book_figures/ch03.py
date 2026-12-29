"""Chapter 3's figures, "Space": two balls level at every moment, launches at complementary
angles, Galileo's horizontal projections on folio 116v, the stone from the mast seen from
the shore and the deck, and the length of one displacement under three metrics.

Each function returns one SVG element as text, for {{svg:ch03.NAME}}. Every motion is the
engine's Tier 1 calculator (physics/kinematics/vector_closed_form.py) and every length its
metric (mathematics/geometry/metric.py); folio 116v's figures are copied from the sources
named beside them.
"""

import math
import re

from book_figures.ch0_marks import (
    Frame,
    arrow,
    colour,
    dots,
    key,
    line,
    number,
    segment,
    shade,
    svg as _drawing,
    text,
    ticks,
    title,
)
from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)
from physics.kinematics import vector_closed_form as closed_form
from mathematics.special.angles import degrees, polar
from mathematics.geometry.metric import CHEBYSHEV, EUCLIDEAN, MANHATTAN
from mathematics.geometry.vector import Vector2
from simulation.epistemic.data import Source, compare, scatter_estimated


def svg(width, height, label, body):
    """One drawing with its words laid last, over the lines and the shading, so that the halo
    book.css draws round each word keeps it legible where a curve or a grid line crosses it."""
    words = re.compile(r"<text\b.*?</text>", flags=re.S)
    return _drawing(width, height, label, words.sub("", body) + "".join(words.findall(body)))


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


def rolled_landing():
    """ROLLED_OFF_A_TABLE under the Earth's pull g_R: (the time of the fall from 1.225 m, the rolled ball's distance
    out at that time), each a quantity from the calculator."""
    top, rolled = metres(0, "1.225"), speeds(3, 0)
    pull = _pull_vector()
    times = closed_form.times_at(top, rolled, pull, 1, 0.0 * METRE)
    flight = max(times, key=lambda q: q.value)
    return flight, closed_form.position_at(top, rolled, pull, flight)[0]


def rolled_and_dropped():
    """ROLLED_OFF_A_TABLE's two balls every 0.05 s from the calculator under g_R: one rolled off at 3 m/s, one let
    go beside it; each pair of places at one moment joined by a level line, and the landing marked."""
    top = metres(0, "1.225")
    rolled, dropped = speeds(3, 0), speeds(0, 0)
    pull = _pull_vector()

    def place(v0, t):
        p = closed_form.position_at(top, v0, pull, decimal(repr(t), SECOND))
        return p[0].value, p[1].value

    flight, out = rolled_landing()
    frame = Frame(58, 26, 420, 210, (-0.1, 1.65), (0, 1.3))
    body = [frame.axes(ticks(0, 1.5, 0.5, digits=1), ticks(0, 1.2, 0.4, digits=1), "along, m", "up, m")]
    for t in [k * 0.05 for k in range(10)] + [flight.value]:
        (xr, yr), (xd, yd) = place(rolled, t), place(dropped, t)
        body.append(segment(frame.x(xd), frame.y(yd), frame.x(xr), frame.y(yr), "ink-3", 0.8, "2 3"))
        body.append(dots(frame, [(xd, yd)], "truth", 3.0))
        body.append(dots(frame, [(xr, yr)], "range", 3.4))
    body.append(text(frame.x(out.value), frame.y(0) - 8, f"{number(out.value, 5)} m at {number(flight.value, 5)} s",
                     "end", "range", 10))  # fmt: skip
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
        drop = -10 if h == "828" else 16  # 828 sits beside 800: its excess above its dot, 800's below
        body.append(text(frame.x(float(h)) + 7, frame.y(float(d)) + drop, f"+{int(d) - int(p)}", "start", "ink-2", 10))
    body.append(key(80, 46, [("range", "measured, folio 116v", "dot"),
                             ("refuse", "Galileo's prediction, 800 √(h/300)", "dot"),
                             ("truth", f"fitted, {k:.1f} √h"),
                             ("ink-3", "distance in proportion to h", "dash")]))  # fmt: skip
    return svg(520, 290, "Galileo's horizontal projections on folio 116v against the square root of the height", "".join(body))


# --- the stone from the mast ---------------------------------------------------------------------


def mast_numbers():
    """The stone let go from a 20 m masthead on a ship at 5 m/s, under the Earth's pull g_R: (the time of the
    fall, the distance the ship goes in it), each a quantity from the calculator. The stone keeps the ship's
    velocity and lands at the mast's foot; a stone that lost it would land that distance astern."""
    pull = _pull_vector()
    fall = closed_form.times_at(metres(0, 20), speeds(0, 0), pull, 1, 0.0 * METRE)
    t_land = max(fall, key=lambda q: q.value)
    return t_land, decimal("5", METRE_PER_SECOND) * t_land


def mast():
    """A stone let go from the top of a 20 m mast on a ship at 5 m/s, under g_R: its path over the shore
    and over the deck, and where it would land had it lost the ship's velocity."""
    top, ship = metres(0, 20), speeds(5, 0)
    pull = _pull_vector()
    t_land = mast_numbers()[0].value

    def _place(x0, v0, t):
        p = closed_form.position_at(x0, v0, pull, decimal(repr(t), SECOND))
        return p[0].value, p[1].value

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
    body.append(key(380, 284, [("range", "the stone", "dot"), ("refuse", "had it lost the ship's speed", "dot")], size=10))
    return svg(600, 310, "The stone from the mast seen from the shore and from the deck", "".join(body))


# --- 3.8: one motion from two frames (the lob on a train), the cabin's drops ---------------------------

TRAIN = "30"  # m/s, the train of CATCH_ON_A_TRAIN
LOB = ("4", "4.91")  # m/s, the throw measured on the train


def lob(train_text=TRAIN):
    """The lob (4, 4.91) m/s thrown from the origin on a train moving at train_text m/s along the track, under
    the Earth's pull g_R: (the time back at hand height, the ball's place along the track then, its place
    along the train then), each a quantity from the calculator; x′ = x − u t is worked in quantities."""
    u = decimal(train_text, METRE_PER_SECOND)
    v0 = Vector2(decimal(LOB[0], METRE_PER_SECOND) + u, decimal(LOB[1], METRE_PER_SECOND))
    origin = metres(0, 0)
    times = closed_form.times_at(origin, v0, _pull_vector(), 1, 0.0 * METRE)
    t = max(times, key=lambda q: q.value)
    x = closed_form.position_at(origin, v0, _pull_vector(), t)[0]
    return t, x, x - u * t


def light_speed_correction():
    """The correction (u + v) − (u + v)/(1 + uv/c²) for the lob's 4 m/s on the train's 30 m/s, in m/s, and the
    ratio uv/c²; c = 299 792 458 m/s exactly (SI, 2019). Computed in exact rationals, since the correction is a
    few units of the last place of 34 in binary64."""
    from fractions import Fraction

    u, v, c = Fraction(30), Fraction(4), Fraction(299792458)
    ratio = u * v / c**2
    return float((u + v) - (u + v) / (1 + ratio)), float(ratio)


def galilean_frames():
    """One event in two frames: the lob on a train at 30 m/s, 0.6 s after the throw. From the platform's origin O
    the ball is at x; the train's origin O′ (the thrower's hand) has moved u t; from O′ the ball is at x′, and
    x = u t + x′ tip to tail. Below, the same flight drawn in each frame. Under g_R, from the calculator."""
    pull = _pull_vector()
    u = float(TRAIN)
    v_ground = Vector2(decimal(LOB[0], METRE_PER_SECOND) + decimal(TRAIN, METRE_PER_SECOND),
                       decimal(LOB[1], METRE_PER_SECOND))  # fmt: skip
    t_end = lob()[0].value

    def place(t):
        p = closed_form.position_at(metres(0, 0), v_ground, pull, decimal(repr(t), SECOND))
        return p[0].value, p[1].value

    path = [place(t_end * k / 60) for k in range(61)]
    t0 = 0.6
    bx, by = place(t0)
    top = Frame(60, 50, 520, 150, (-1, 36), (-0.2, 1.6))
    body = [title(110, 22, "seen from the platform, 0.6 s after the throw"),
            top.axes(ticks(0, 35, 5), ticks(0, 1.5, 0.5, digits=1), "along the track, m", "up, m")]  # fmt: skip
    body.append(line(top, path, "ink-3", 1.2, "3 3"))
    body.append(arrow(top.x(0), top.y(0), top.x(u * t0) - top.x(0), 0, "truth", 2.0, 8))
    body.append(arrow(top.x(u * t0), top.y(0), top.x(bx) - top.x(u * t0), top.y(by) - top.y(0), "range", 2.0, 8))
    body.append(arrow(top.x(0), top.y(0), top.x(bx) - top.x(0), top.y(by) - top.y(0), "ink", 1.4, 7))
    body.append(text(top.x(0) - 4, top.y(0) + 16, "O", "middle", "ink", 12, weight="600"))
    body.append(text(top.x(u * t0), top.y(0) + 16, "O′", "middle", "ink", 12, weight="600"))
    body.append(text(top.x(u * t0 / 2), top.y(0) - 6, f"u t = {number(u * t0, 3)} m", "middle", "truth", 10))
    body.append(text(top.x(bx) + 8, top.y(by) - 4, f"x′ = ({number(bx - u * t0, 3)}, {number(by, 4)}) m",
                     "start", "range", 10))  # fmt: skip
    body.append(text(top.x(bx * 0.55), top.y(by * 0.55) + 14, f"x = ({number(bx, 3)}, {number(by, 4)}) m",
                     "start", "ink", 10))  # fmt: skip
    body.append(dots(top, [(bx, by)], "ink", 3.2))
    low = Frame(60, 290, 520, 110, (-1, 36), (-0.2, 1.6))
    body += [title(110, 262, "the whole flight: over the track (dashed) and over the train (solid)"),
             low.axes(ticks(0, 35, 5), ticks(0, 1.5, 0.5, digits=1), "along, m", "up, m")]  # fmt: skip
    body.append(line(low, path, "ink-3", 1.4, "5 3"))
    body.append(line(low, [(x - u * t_end * k / 60, y) for k, (x, y) in enumerate(path)], "range", 2.0))
    body.append(text(low.x(path[-1][0]), low.y(0) - 8, f"{number(path[-1][0], 4)} m", "middle", "ink-2", 10))
    body.append(text(low.x(4.0) + 4, low.y(0) - 8, "4 m", "start", "range", 10))
    body.append(text(60, 456, f"heights drawn {(150 / 1.8) / (520 / 37):.1f} times the scale of distances; back at hand "
                     f"height at {number(t_end, 6)} s", "start", "ink-2", 10))  # fmt: skip
    return svg(620, 466, "One lob seen from the platform and from the train: x = u t + x′", "".join(body))


def bent_reading(of_text, seen_from_text, limit_text="100"):
    """SPEEDS_THAT_DO_NOT_ADD's reading: the velocity along x of a ship at of_text m/s seen from one at
    seen_from_text m/s, in a world bent to the limiting speed limit_text m/s (A1.13 bent), by the composition
    `readings.relative` uses there (physics/relativity/special/lorentz.py); a quantity in m/s."""
    from physics.relativity.special import lorentz

    def along(text_):
        return Vector2(decimal(text_, METRE_PER_SECOND), 0.0 * METRE_PER_SECOND)

    return lorentz.relative_velocity(along(of_text), along(seen_from_text), decimal(limit_text, METRE_PER_SECOND))[0]


CABIN_DROP = "1.5"  # m, bottle to vessel: a chosen height (Salviati gives none)
CABIN_SHIP = "3"  # m/s, a chosen speed (Salviati: "con quanta si voglia velocità")


def cabin_drop():
    """A drop let fall from rest on the deck through CABIN_DROP metres, the ship at CABIN_SHIP m/s, under g_R:
    (the time of the fall, the distance the ship runs in it), each a quantity."""
    fall = closed_form.times_at(metres(0, CABIN_DROP), speeds(0, 0), _pull_vector(), 1, 0.0 * METRE)
    t = max(fall, key=lambda q: q.value)
    return t, decimal(CABIN_SHIP, METRE_PER_SECOND) * t


def cabin():
    """Salviati's cabin, drawn from his list: a bottle dripping into a narrow-mouthed vessel, a bowl of fish, flies,
    and a friend to throw to. The drop's path is drawn twice: straight down over the deck, and as the shore would
    see it, a semi-parabola over the distance the ship runs in the fall. The height and speed are chosen."""
    t, run = cabin_drop()
    h, s = float(CABIN_DROP), float(CABIN_SHIP)
    left = Frame(40, 40, 300, 220, (-0.6, 3.0), (-0.1, 2.4))
    body = [title(40, 22, "over the deck"), title(380, 22, "over the water")]
    floor = (f'<rect x="{left.x(-0.6):.1f}" y="{left.y(0):.1f}" width="{left.x(3.0) - left.x(-0.6):.1f}" '
             f'height="6" style="fill:var(--ink-3, #999);fill-opacity:0.5"/>')  # fmt: skip
    body.append(floor)
    body.append(f'<rect x="{left.x(-0.12):.1f}" y="{left.y(h + 0.35):.1f}" width="{left.x(0.12) - left.x(-0.12):.1f}" '
                f'height="{left.y(h) - left.y(h + 0.35):.1f}" style="fill:none;stroke:var(--ink, #222);stroke-width:1.4"/>')  # fmt: skip
    body.append(segment(left.x(-0.1), left.y(0), left.x(-0.04), left.y(0.25), "ink", 1.4))
    body.append(segment(left.x(0.1), left.y(0), left.x(0.04), left.y(0.25), "ink", 1.4))
    body.append(line(left, [(0.0, h - 0.02 * k * h) for k in range(51)], "range", 2.0, "2 3"))
    body.append(text(left.x(0.18), left.y(h + 0.2), "bottle", "start", "ink-2", 10))
    body.append(text(left.x(0.18), left.y(0.12), "the vessel", "start", "ink-2", 10))
    body.append(f'<path d="M{left.x(1.9):.1f},{left.y(0.0):.1f} L{left.x(1.8):.1f},{left.y(0.45):.1f} '
                f'L{left.x(2.9):.1f},{left.y(0.45):.1f} L{left.x(2.8):.1f},{left.y(0.0):.1f} Z" '
                'style="fill:var(--range, #36c);fill-opacity:0.15;stroke:var(--ink, #222);stroke-width:1.2"/>')  # fmt: skip
    body.append(text(left.x(2.35), left.y(0.2), "fish", "middle", "ink-2", 10))
    for fx, fy in ((1.2, 1.9), (2.2, 1.5), (2.6, 2.1), (1.7, 1.2)):
        body.append(dots(left, [(fx, fy)], "ink", 2.0))
    body.append(text(left.x(2.0), left.y(2.25), "flies", "middle", "ink-2", 10))
    body.append(text(left.x(0.0), left.y(-0.1) + 20, f"the drop falls {CABIN_DROP} m into it",
                     "start", "range", 10))  # fmt: skip
    right = Frame(380, 40, 220, 220, (-0.3, 2.2), (-0.1, 2.4))
    right_path = [(s * t.value * k / 40, h - 0.5 * surface_pull().value * (t.value * k / 40) ** 2) for k in range(41)]
    body.append(right.axes(ticks(0, 2, 1), ticks(0, 2, 1), "along the shore, m", ""))
    body.append(line(right, right_path, "range", 2.0))
    for x0, ink in ((0.0, "ink-3"), (run.value, "ink")):
        body.append(segment(right.x(x0), right.y(0), right.x(x0), right.y(h + 0.35), ink, 1.2, "4 3" if x0 == 0 else None))
    body.append(text(right.x(run.value), right.y(h + 0.45), f"the bottle at {number(t.value, 4)} s", "middle", "ink-2", 10))
    body.append(text(right.x(run.value / 2), right.y(0) - 8, f"the ship runs {number(run.value, 4)} m", "middle", "ink-2", 10))
    return svg(640, 320, "Salviati's cabin: the drop falls into the vessel over the deck and along a slant over the water",
               "".join(body))  # fmt: skip


# --- three metrics -------------------------------------------------------------------------------

METRICS = ((EUCLIDEAN, "range", "Euclidean"), (MANHATTAN, "truth", "taxicab"), (CHEBYSHEV, "refuse", "largest component"))


def metrics():
    """Left: the places at length 1 m from the origin under each metric. Right: the length of
    a displacement of 5 m (Euclidean) turned through each angle, under each metric."""
    left = Frame(40, 46, 200, 200, (-1.3, 1.3), (-1.3, 1.3))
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
    right = Frame(320, 46, 270, 200, (0, 90), (3, 7.5))
    body += [title(320, 18, "length of a 5 m displacement, turned"),
             right.axes(ticks(0, 90, 30), ticks(4, 7, 1), "angle turned, degrees", "m")]  # fmt: skip
    for metric, ink, _ in METRICS:
        points = []
        for k in range(0, 91, 2):
            v = polar(decimal("5", METRE), degrees(decimal(str(k), DIMENSIONLESS)))
            points.append((k, metric.length(v).value))
        body.append(line(right, points, ink, 1.8))
    body.append(key(330, 300, [(ink, words) for _, ink, words in METRICS], size=10))
    return svg(620, 364, "Lengths under the Euclidean, taxicab and largest-component metrics", "".join(body))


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
    from mathematics.special.angles import sin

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
    from mathematics.core.quantity import sqrt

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
    body.append(text(frame.left - 6, frame.y(12), "let fall", "end", "truth", 10))  # left of the tower, clear of the ticks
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
    from mathematics.core.quantity import quoted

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


# --- 3.3: the length, Pythagoras by rearrangement, the length's range, Galileo's rule -------------------


def _polygon(frame, points, ink, opacity):
    d = " ".join(f"{frame.x(x):.1f},{frame.y(y):.1f}" for x, y in points)
    return (f'<polygon points="{d}" style="fill:var(--{ink});fill-opacity:{opacity};'
            'stroke:var(--ink);stroke-width:1.2"/>')  # fmt: skip


def pythagoras_rearranged():
    """The square of side a + b cut two ways, a = 3 and b = 4: four right triangles with legs a and b leave the
    square on the hypotenuse c (left) or the squares on a and on b (right), so c^2 = a^2 + b^2."""
    a, b = 3.0, 4.0
    s = a + b
    left = Frame(30, 40, 210, 210, (0, s), (0, s))
    right = Frame(300, 40, 210, 210, (0, s), (0, s))
    triangles_left = [((0, 0), (a, 0), (0, b)), ((a, 0), (s, 0), (s, a)), ((s, a), (s, s), (b, s)),
                      ((b, s), (0, s), (0, b))]  # fmt: skip
    triangles_right = [((a, 0), (s, 0), (s, a)), ((a, 0), (s, a), (a, a)), ((0, a), (a, a), (0, s)),
                       ((a, a), (a, s), (0, s))]  # fmt: skip
    body = [title(30, 16, "four triangles and the square on c"),
            title(300, 16, "four triangles and the squares on a and b")]  # fmt: skip
    body.append(_polygon(left, ((a, 0), (s, a), (b, s), (0, b)), "truth", 0.22))
    body += [_polygon(left, t, "range", 0.35) for t in triangles_left]
    body.append(_polygon(right, ((0, 0), (a, 0), (a, a), (0, a)), "refuse", 0.25))
    body.append(_polygon(right, ((a, a), (s, a), (s, s), (a, s)), "refuse", 0.25))
    body += [_polygon(right, t, "range", 0.35) for t in triangles_right]
    body.append(text(left.x(s / 2), left.y(s / 2) + 4, "c²", "middle", "truth", 14, weight="600"))
    body.append(text(left.x(a / 2), left.y(0) + 16, "a", "middle", "ink", 12, italic=True))
    body.append(text(left.x(a + b / 2), left.y(0) + 16, "b", "middle", "ink", 12, italic=True))
    body.append(text(left.x(0) - 6, left.y(b / 2) + 4, "b", "end", "ink", 12, italic=True))
    body.append(text(left.x(0) - 6, left.y(b + a / 2) + 4, "a", "end", "ink", 12, italic=True))
    body.append(text(left.x(a / 2) + 10, left.y(b / 2) + 4, "c", "start", "truth", 12, italic=True))
    body.append(text(right.x(a / 2), right.y(a / 2) + 5, "a²", "middle", "refuse", 14, weight="600"))
    body.append(text(right.x(a + b / 2), right.y(a + b / 2) + 5, "b²", "middle", "refuse", 14, weight="600"))
    body.append(text(right.x(a / 2), right.y(0) + 16, "a", "middle", "ink", 12, italic=True))
    body.append(text(right.x(a + b / 2), right.y(0) + 16, "b", "middle", "ink", 12, italic=True))
    body.append(text(30, 284, "(a + b)² = c² + 4 × ½ a b", "start", "ink-2", 11))
    body.append(text(300, 284, "(a + b)² = a² + b² + 4 × ½ a b", "start", "ink-2", 11))
    return svg(540, 300, "The square of side a + b cut two ways, proving c² = a² + b²", "".join(body))


def box_diagonal():
    """The step (3, 4, 12) m in three axes: 3 m east and 4 m north make 5 m along the ground, and 5 m along with
    12 m up make 13 m, Pythagoras applied twice. Drawn in an oblique view, north receding at 35° at half scale."""
    k, slant = 0.5, math.radians(35)

    def screen(east, north, up):
        return east + k * north * math.cos(slant), up + k * north * math.sin(slant)

    frame = Frame(60, 20, 130, 300, (-0.5, 5.0), (-0.5, 13.5))
    body = []

    def edge(p, q, ink="ink-3", width=1.0, dash=None):
        (x0, y0), (x1, y1) = screen(*p), screen(*q)
        return segment(frame.x(x0), frame.y(y0), frame.x(x1), frame.y(y1), ink, width, dash)

    corners = [(e, n, u) for e in (0, 3) for n in (0, 4) for u in (0, 12)]
    for p in corners:
        for q in corners:
            if p < q and sum(1 for i in range(3) if p[i] != q[i]) == 1:
                body.append(edge(p, q, "ink-3", 0.9, "3 3"))
    body.append(edge((0, 0, 0), (3, 0, 0), "range", 2.0))
    body.append(edge((3, 0, 0), (3, 4, 0), "range", 2.0))
    body.append(edge((0, 0, 0), (3, 4, 0), "refuse", 2.0))
    body.append(edge((3, 4, 0), (3, 4, 12), "range", 2.0))
    body.append(edge((0, 0, 0), (3, 4, 12), "truth", 2.6))
    labels = (("3 m east", (1.5, 0, 0), 0, 16, "range"), ("4 m north", (3, 2, 0), 10, 12, "range"),
              ("5 m", (1.5, 2, 0), 0, -6, "refuse"), ("12 m up", (3, 4, 6), 8, 0, "range"),
              ("13 m", (1.5, 2, 6), -8, 0, "truth"))  # fmt: skip
    for words, p, dx, dy, ink in labels:
        x, y = screen(*p)
        anchor = "end" if dx < 0 else ("middle" if dx == 0 else "start")
        body.append(text(frame.x(x) + dx, frame.y(y) + dy, words, anchor, ink, 11,
                         weight="600" if ink == "truth" else None))  # fmt: skip
    return svg(300, 360, "A step of 3 m east, 4 m north and 12 m up, whose length is 13 m", "".join(body))


def walk_length():
    """The walk's two legs, 3.00 m and 4.00 m, each read to the centimetre (A0.10), and its length by Pythagoras
    with its range (A1.3); and two marks read as coincident to the centimetre, whose distance's range is cut at
    zero."""
    from mathematics.core.quantity import quoted

    walk = Vector2(quoted("3.00", METRE), quoted("4.00", METRE))
    marks = Vector2(quoted("0.00", METRE), quoted("0.00", METRE))
    return walk, walk.magnitude(), marks, marks.magnitude()


def _circle_in(frame, r, x_low, x_high, y_low, y_high):
    points = []
    for i in range(161):
        x = x_low + (x_high - x_low) * i / 160
        if r * r - x * x > 0.0:
            y = math.sqrt(r * r - x * x)
            if y_low <= y <= y_high:
                points.append((x, y))
    return points


def length_range():
    """The walk's sum (3.00, 4.00) m read to the centimetre: its tip lies in a box 1 cm on a side, and its length
    between the circles through the box's nearest and farthest corners."""
    walk, length, _, _ = walk_length()
    left = Frame(50, 40, 190, 230, (-0.3, 4.0), (-0.3, 5.0))
    xt, yt = ticks(0, 3, 1), ticks(0, 4, 1)
    body = [title(50, 16, "the sum, 5 m"), left.axes(xt, yt, "east, m", "north, m")]
    body.append(arrow(left.x(0), left.y(0), left.x(3) - left.x(0), left.y(4) - left.y(0), "truth", 2.4, 8))
    body.append(line(left, _circle_in(left, 5.0, 2.4, 3.9, 3.0, 4.6), "ink-3", 1.0, "3 3"))
    body.append(f'<rect x="{left.x(2.85):.1f}" y="{left.y(4.15):.1f}" width="{left.x(3.15) - left.x(2.85):.1f}" '
                f'height="{left.y(3.85) - left.y(4.15):.1f}" style="fill:none;stroke:var(--ink-2);stroke-width:1"/>')  # fmt: skip
    body.append(text(left.x(2.85) - 4, left.y(4.15) - 4, "enlarged at right", "end", "ink-2", 9))
    right = Frame(350, 40, 210, 210, (2.993, 3.007), (3.993, 4.007))
    xr = [(2.995, "2.995"), (3.0, "3.000"), (3.005, "3.005")]
    yr = [(3.995, "3.995"), (4.0, "4.000"), (4.005, "4.005")]
    body += [title(350, 16, "its tip, the box 1 cm on a side"), right.axes(xr, yr, "east, m", "north, m")]
    w = walk
    body.append(shade(right, w[0].lower, w[0].upper, w[1].lower, w[1].upper, "range", 0.22))
    for r, ink, dash in ((length.lower, "range", None), (5.0, "ink-3", "3 3"), (length.upper, "range", None)):
        body.append(line(right, _circle_in(right, r, 2.993, 3.007, 3.993, 4.007), ink, 1.4, dash))
    body.append(dots(right, [(w[0].lower, w[1].lower), (w[0].upper, w[1].upper)], "truth", 3.5))
    body.append(text(right.x(w[0].lower) + 6, right.y(w[1].lower) + 14, f"{number(length.lower, 6)} m", "start",
                     "truth", 10))  # fmt: skip
    body.append(text(right.x(w[0].upper) - 6, right.y(w[1].upper) - 8, f"{number(length.upper, 6)} m", "end",
                     "truth", 10))  # fmt: skip
    return svg(590, 310, "The walk's length as a range, from legs read to the centimetre", "".join(body))


def resultant(first, second, angle_degrees):
    """The length of the sum of two vectors of lengths `first` and `second` at `angle_degrees` to each other:
    the first along x, the second turned by the angle (A1.8 for the sine and cosine)."""
    a = polar(decimal(first, METRE), degrees(decimal("0", DIMENSIONLESS)))
    b = polar(decimal(second, METRE), degrees(decimal(angle_degrees, DIMENSIONLESS)))
    return (a + b).magnitude()


def galileo_rule():
    """Galileo's 3 and 4 composed at a right angle (5) and at 60° (√37); right, the length of the sum against
    the angle between the two, between the bounds 1 and 7 of the triangle inequality."""
    left = Frame(30, 40, 230, 160, (-0.3, 6.0), (-0.3, 4.2))
    body = [title(30, 16, "3 and 4 at 90° and at 60°")]
    body.append(arrow(left.x(0), left.y(0), left.x(3) - left.x(0), 0, "ink", 2.0, 8))
    for angle, ink, dash in ((90, "range", None), (60, "refuse", "5 3")):
        bx, by = 4 * math.cos(math.radians(angle)), 4 * math.sin(math.radians(angle))
        body.append(segment(left.x(3), left.y(0), left.x(3 + bx), left.y(by), ink, 1.8, dash))
        body.append(arrow(left.x(0), left.y(0), left.x(3 + bx) - left.x(0), left.y(by) - left.y(0), ink, 2.4, 8))
    body.append(text(left.x(1.5), left.y(0) + 16, "3", "middle", "ink", 11))
    body.append(text(left.x(3) - 6, left.y(3.3), "4", "end", "range", 11))
    body.append(text(left.x(1.3), left.y(2.3), "5", "end", "range", 11, weight="600"))
    body.append(text(left.x(4.0) + 8, left.y(1.7), "4", "start", "refuse", 11))
    body.append(text(left.x(3.9), left.y(3.15), "√37", "end", "refuse", 11, weight="600"))
    right = Frame(350, 40, 220, 160, (0, 180), (0, 7.5))
    body += [title(350, 16, "the sum's length against the angle"),
             right.axes(ticks(0, 180, 60), ticks(0, 7, 1), "angle between them, °", "length")]  # fmt: skip
    curve = [(d, math.sqrt(25 + 24 * math.cos(math.radians(d)))) for d in range(0, 181, 3)]
    body.append(line(right, curve, "truth", 1.8))
    body.append(line(right, [(0, 7), (180, 7)], "ink-3", 1.0, "3 3"))
    body.append(line(right, [(0, 1), (180, 1)], "ink-3", 1.0, "3 3"))
    pts = [(90, resultant("3", "4", "90").value), (60, resultant("3", "4", "60").value)]
    body.append(dots(right, pts, "range", 3.5))
    body.append(text(right.x(94), right.y(pts[0][1]) - 6, "90°: 5", "start", "range", 10))
    body.append(text(right.x(64), right.y(pts[1][1]) - 6, f"60°: {number(pts[1][1], 4)}", "start", "refuse", 10))
    body.append(text(right.x(178), right.y(7) - 4, "3 + 4", "end", "ink-2", 9))
    body.append(text(right.x(120), right.y(1) - 4, "4 − 3", "middle", "ink-2", 9))
    return svg(600, 240, "Two speeds of 3 and 4 composed at a right angle and at 60 degrees", "".join(body))


# --- 3.4: chords of a path and their quotients; the state at four moments ---------------------------------

CHORD_STEPS = ("0.8", "0.4", "0.2", "0.1", "0.01")  # s


def chords(t_text="0.5"):
    """The 45° throw at 20 m/s: for each h of CHORD_STEPS, the chord r(t + h) − r(t) and its quotient by h, and
    the calculator's velocity at t, each a vector of quantities (A1.8 for the launch's sine and cosine)."""
    origin, v0 = metres(0, 0), launch("20", "45")
    t = decimal(t_text, SECOND)
    here = closed_form.position_at(origin, v0, PULL, t)
    rows = []
    for h_text in CHORD_STEPS:
        h = decimal(h_text, SECOND)
        step = closed_form.position_at(origin, v0, PULL, t + h) - here
        rows.append((h_text, step, step * (1.0 / h)))
    return here, rows, closed_form.velocity_at(v0, PULL, t)


def vector_chords():
    """Left: the path of the 45° throw with chords from its place at 0.5 s to its places 0.8, 0.4 and 0.2 s
    later, each turning toward the tangent. Right: each chord divided by its h, drawn from one point, their tips
    closing on the velocity (14.142, 9.242) m/s along a line, since the quotient is v + ½ a h."""
    here, rows, velocity = chords()
    origin, v0 = metres(0, 0), launch("20", "45")
    flight, _ = landing("20", "45")
    left = Frame(50, 40, 250, 170, (0, 44), (0, 12))
    body = [title(50, 16, "chords from the place at 0.5 s"), left.axes(ticks(0, 40, 10), ticks(0, 10, 5), "x, m", "y, m")]
    path = [_place(origin, v0, flight.value * k / 60) for k in range(61)]
    body.append(line(left, path, "ink-3", 1.4))
    x0, y0 = here[0].value, here[1].value
    inks = ("refuse", "range", "truth")
    for (h_text, step, _), ink in zip(rows[:3], inks):
        x1, y1 = x0 + step[0].value, y0 + step[1].value
        body.append(segment(left.x(x0), left.y(y0), left.x(x1), left.y(y1), ink, 1.8))
        body.append(dots(left, [(x1, y1)], ink, 3.0))
        if h_text == "0.2":  # the nearest end: its label below and right of it, clear of the y axis
            body.append(text(left.x(x1) + 6, left.y(y1) + 12, f"h = {h_text} s", "start", ink, 9))
        else:
            body.append(text(left.x(x1) - 6, left.y(y1) - 4, f"h = {h_text} s", "end", ink, 9))
    body.append(dots(left, [(x0, y0)], "ink", 3.5))
    right = Frame(380, 40, 190, 170, (0, 16), (0, 11))
    body += [title(380, 16, "chord ÷ h, in m/s"), right.axes(ticks(0, 15, 5), ticks(0, 10, 5), "x part", "y part")]
    for (h_text, _, q), ink in zip(rows[:3], inks):
        body.append(arrow(right.x(0), right.y(0), right.x(q[0].value) - right.x(0), right.y(q[1].value) - right.y(0),
                          ink, 1.6, 7))  # fmt: skip
        body.append(text(right.x(q[0].value) + 5, right.y(q[1].value) + 4, f"{number(q[1].value, 4)}", "start", ink, 9))
    vx, vy = velocity[0].value, velocity[1].value
    body.append(arrow(right.x(0), right.y(0), right.x(vx) - right.x(0), right.y(vy) - right.y(0), "ink", 2.2, 8))
    body.append(text(right.x(vx) + 5, right.y(vy) - 5, f"v: {number(vy, 4)}", "start", "ink", 9, weight="600"))
    return svg(600, 250, "Chords of a path from one place, and their quotients closing on the velocity", "".join(body))


STATE_TIMES = ("0", "0.5", "1.5", "2.5")  # s


def states():
    """The 45° throw's state, (x, y, v_x, v_y), at the moments of STATE_TIMES, each a quantity."""
    origin, v0 = metres(0, 0), launch("20", "45")
    out = []
    for t_text in STATE_TIMES:
        t = decimal(t_text, SECOND)
        out.append((t_text, closed_form.position_at(origin, v0, PULL, t), closed_form.velocity_at(v0, PULL, t)))
    return out


def state_four_moments():
    """The throw's state at four moments: on the path, each place with its velocity drawn as an arrow (1 m/s to
    0.25 m of drawing) and its time; beside it, x and y against t with the same four moments marked."""
    origin, v0 = metres(0, 0), launch("20", "45")
    flight, _ = landing("20", "45")
    left = Frame(50, 40, 280, 190, (-1, 46), (-1, 14))
    body = [title(50, 16, "the path, each place with its velocity"),
            left.axes(ticks(0, 40, 10), ticks(0, 10, 5), "x, m", "y, m")]  # fmt: skip
    times = [flight.value * k / 60 for k in range(61)]
    body.append(line(left, [_place(origin, v0, t) for t in times], "ink-3", 1.4))
    scale = 0.25  # metres of drawing per m/s, a drawing scale
    for t_text, p, v in states():
        x, y = p[0].value, p[1].value
        dx, dy = scale * v[0].value, scale * v[1].value
        body.append(arrow(left.x(x), left.y(y), left.x(x + dx) - left.x(x), left.y(y + dy) - left.y(y), "range", 1.8, 7))
        body.append(dots(left, [(x, y)], "truth", 3.2))
        body.append(text(left.x(x) + (6 if t_text == "0" else -6), left.y(y) + (-6 if t_text == "0" else 4), f"{t_text} s",
                         "start" if t_text == "0" else "end", "truth", 9))  # fmt: skip
    top = Frame(400, 40, 170, 70, (0, 3.0), (0, 44))
    low = Frame(400, 172, 170, 70, (0, 3.0), (0, 12))
    body += [title(400, 16, "x against t"), top.axes(ticks(0, 3, 1), ticks(0, 40, 20), "", "x, m"),
             title(400, 150, "y against t"), low.axes(ticks(0, 3, 1), ticks(0, 10, 5), "t, s", "y, m")]  # fmt: skip
    body.append(line(top, [(t, _place(origin, v0, t)[0]) for t in times], "ink-3", 1.4))
    body.append(line(low, [(t, _place(origin, v0, t)[1]) for t in times], "ink-3", 1.4))
    for t_text, p, _ in states():
        body.append(dots(top, [(float(t_text), p[0].value)], "truth", 3.0))
        body.append(dots(low, [(float(t_text), p[1].value)], "truth", 3.0))
    return svg(600, 280, "One throw's state at four moments, on the path and on two graphs", "".join(body))


def radius_up(q, digits=2):
    """A quantity's radius written to `digits` significant figures, rounded up so that the written radius holds
    the computed one (A0.8)."""
    r = q.radius
    if r == 0.0:
        return "0"
    place = 10.0 ** (math.floor(math.log10(r)) - digits + 1)
    return number(math.ceil(r / place) * place, digits)


# --- 3.5: the turning of the pull; Galileo's two tests of the air; the world where the axes talk ----------------

GALILEO_MILES = (4, 4000)  # the artillery's greatest range, and the miles to the Earth's centre, p. 252


def earth_radius():
    """The Earth's mean radius from the planet record, a quantity in metres (A5.27)."""
    from physics.gravitation.units import PLANETS

    return PLANETS["earth"][1]


def turning_numbers():
    """The pull's turning over a range d on a sphere of radius R: the angle φ = d/R between the pulls at the two
    ends, the exact miss 2 g_R sin(φ/2) of the uniform field and its bound g_R φ, for Galileo's ratio of four miles
    to four thousand; the mile that ratio implies with the record's R; and the range at which the bound is a tenth
    of g_R. Each a quantity."""
    from mathematics.special.angles import sin

    g = surface_pull()
    phi = decimal(str(GALILEO_MILES[0]), DIMENSIONLESS) * (1.0 / decimal(str(GALILEO_MILES[1]), DIMENSIONLESS))
    exact = 2.0 * g * sin(phi * 0.5)
    return {"phi": phi, "exact": exact, "bound": g * phi, "mile": earth_radius() * (1.0 / GALILEO_MILES[1]),
            "tenth": 0.1 * earth_radius()}  # fmt: skip


def turning_pull():
    """The pull at the two ends A and B of a range d on the Earth, each pointing to the centre, against the uniform
    field's one direction; the angle d/R at the centre. The angle is drawn enlarged, and the figure says by how
    much."""
    cx, cy, r = 280.0, 560.0, 470.0
    phi = 0.42  # rad as drawn; Galileo's ratio is 0.001
    arc = [(cx + r * math.sin(a), cy - r * math.cos(a)) for a in [-0.36 + 0.72 * k / 80 for k in range(81)]]
    body = ['<path d="M' + " L".join(f"{x:.1f},{y:.1f}" for x, y in arc)
            + '" style="fill:none;stroke:var(--ink-3, #999);stroke-width:1.6"/>']  # fmt: skip
    for a, name in ((-phi / 2, "A"), (phi / 2, "B")):
        x, y = cx + r * math.sin(a), cy - r * math.cos(a)
        body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" style="fill:var(--ink, #222)"/>')
        body.append(text(x + (-10 if a < 0 else 10), y - 8, name, "end" if a < 0 else "start", "ink", 12, weight="600"))
        body.append(segment(x, y, cx + 0.68 * r * math.sin(a), cy - 0.68 * r * math.cos(a), "ink-3", 0.8, "3 3"))
        body.append(arrow(x, y, -90.0 * math.sin(a), 90.0 * math.cos(a), "truth", 2.2, 8))
        body.append(arrow(x + 5, y, 0, 90.0, "range", 1.6, 7))
    body.append(text(cx, cy - 0.68 * r + 20, "d/R", "middle", "ink", 12))
    body.append(text(cx, arc[40][1] - 14, "the range d along the ground", "middle", "ink-2", 10))
    body.append(key(20, 20, [("truth", "the pull, toward the Earth's centre", "line"),
                             ("range", "the uniform field, one direction", "line")]))  # fmt: skip
    body.append(text(20, 290, f"angle drawn {phi / 0.001:.0f} times Galileo's 4 miles in 4000; the two pulls differ by "
                     "2 g sin(d/2R), at most g d/R", "start", "ink-2", 10))  # fmt: skip
    return svg(560, 300, "The pull at the two ends of a range turns by the angle d over R", "".join(body))


def air_test_numbers():
    """Galileo's lead and oak balls (pp. 253-254) and his two pendulums (p. 254) reduced: the 200 braccia in metres,
    the vacuum fall's time and speed under g_R, the hundredth part of the fall, each (low, high) from the braccio's
    ends; and a pendulum's period at 80°, 60° and 4° over its small-swing period, each a quantity (A9.23)."""
    from mathematics.special.angles import cos
    from mathematics.special.elliptic_period import period_ratio

    g = surface_pull().value
    h = (200 * BRACCIO_LOW, 200 * BRACCIO_HIGH)
    t = (math.sqrt(2 * h[0] / g), math.sqrt(2 * h[1] / g))
    v = (math.sqrt(2 * g * h[0]), math.sqrt(2 * g * h[1]))

    def ratio(amplitude):
        return period_ratio(cos(degrees(decimal(str(amplitude / 2), DIMENSIONLESS))))

    return {"h": h, "t": t, "v": v, "hundredth": (h[0] / 100, h[1] / 100), "ratios": {a: ratio(a) for a in (80, 60, 4)}}


def galileo_air_tests():
    """Left: the lead and oak balls let fall together from 200 braccia, the lead ahead at the foot by less than a
    hundredth of the fall, Galileo's bound. Right: two equal lead balls on equal threads, drawn aside 80° and 4°."""
    n = air_test_numbers()
    body = [title(20, 18, "lead and oak, from 200 braccia"), title(330, 18, "two pendulums, 80° and 4°")]
    left = Frame(60, 40, 170, 220, (0, 3), (0, 210))
    body.append(left.axes([], ticks(0, 200, 50), "", "height, braccia"))
    body.append(shade(left, 0.2, 0.7, 0, 200, "ink-3", 0.25))
    for x, y, ink, hollow in ((1.3, 200, "truth", False), (2.1, 200, "range", True), (1.3, 0, "truth", False),
                              (2.1, 2, "range", True)):  # fmt: skip
        body.append(dots(left, [(x, y)], ink, 5.0, hollow=hollow))
    body.append(text(left.x(1.3), left.y(200) - 10, "lead", "middle", "truth", 10))
    body.append(text(left.x(2.1), left.y(200) - 10, "oak", "middle", "range", 10))
    body.append(text(left.x(2.6), left.y(40), "at the foot, the lead", "start", "ink-2", 10))
    body.append(text(left.x(2.6), left.y(40) + 13, "ahead by under 2 braccia,", "start", "ink-2", 10))
    body.append(text(left.x(2.6), left.y(40) + 26,
                     f"{number(n['hundredth'][0], 3)} to {number(n['hundredth'][1], 3)} m", "start", "ink-2", 10))  # fmt: skip
    px, py, length = 500.0, 50.0, 190.0
    body.append(segment(px - 140, py, px + 50, py, "ink", 2.0))
    body.append(segment(px, py, px, py + length + 10, "ink-3", 0.8, "3 3"))
    for amplitude, ink in ((80, "truth"), (4, "range")):
        a = math.radians(amplitude)
        bx, by = px - length * math.sin(a), py + length * math.cos(a)
        body.append(segment(px, py, bx, by, ink, 1.4))
        body.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="6" style="fill:{colour(ink)}"/>')
        body.append(text(bx - 9, by + 4, f"{amplitude}°", "end", ink, 10))
    ratio = n["ratios"][80] * (1.0 / n["ratios"][4])
    body.append(text(330, 290, f"the period at 80° over the period at 4°: {number(ratio.value, 4)}", "start", "ink-2", 10))
    return svg(620, 300, "Galileo's two tests of the air: lead and oak let fall together, and two pendulums",
               "".join(body))  # fmt: skip


TALK_KS = ("0", "0.1", "0.2")  # per second


def axes_talk(k_text):
    """A_WORLD_WHERE_THE_AXES_TALK's range for a coupling a_x = −k v_y, 20 m/s at 45° under g_R:
    x(T) = v_x0 T − k (v_y0 T²/2 − g T³/6) at T = 2 v_y0 / g, a quantity in metres."""
    v0 = launch("20", "45")
    g = surface_pull()
    k = decimal(k_text, DIMENSIONLESS) * (1.0 / decimal("1", SECOND))
    flight = 2.0 * v0[1] * (1.0 / g)
    return v0[0] * flight - k * (v0[1] * flight * flight * 0.5 - g * flight * flight * flight * (1.0 / 6.0))


def axes_talk_figure():
    """The 45° throw at 20 m/s under g_R in our world (k = 0) and in worlds where a_x = −k v_y, k = 0.1 and 0.2 per
    second: one height at every moment, the ranges shortened."""
    v0 = launch("20", "45")
    g = surface_pull().value
    vx, vy = v0[0].value, v0[1].value
    flight = 2 * vy / g
    frame = Frame(58, 26, 440, 200, (0, 44), (0, 12))
    body = [frame.axes(ticks(0, 40, 10), ticks(0, 10, 5), "along, m", "up, m")]
    entries = []
    for k_text, ink, dash in zip(TALK_KS, ("truth", "range", "refuse"), (None, "6 3", "2 3")):
        k = float(k_text)
        pts = [(vx * t - k * (vy * t * t / 2 - g * t**3 / 6), vy * t - g * t * t / 2)
               for t in (flight * j / 80 for j in range(81))]  # fmt: skip
        body.append(line(frame, pts, ink, 1.8, dash))
        entries.append((ink, f"k = {k_text} per s: {number(axes_talk(k_text).value, 5)} m", "line"))
    body.append(key(200, 150, entries))
    return svg(520, 270, "A throw in worlds where the motion along follows the motion up", "".join(body))


# --- 3.6: the sublimity, the altitude and the amplitude; Galileo's range at 50° -----------------------------------

GALILEO_50 = {"tangent": 11918, "half": 5959, "third": 4195, "bo": 10154, "amplitude": 9848}  # pp. 282-283, as printed


def galileo_50():
    """Galileo's construction of the semi-amplitude at an elevation of 50° (pp. 282-283), each step from the proven
    sine and cosine (A1.8), the sum of sublimity and altitude taken as 10 000: the tangent 10 000 tan 50°, its half,
    the third proportional 5000²/half, bo = half + third, the semi-amplitude 10 000 × 10 000 / bo, and the modern
    10 000 sin 100°. Each a quantity, to set beside GALILEO_50's printed figures (least count 1)."""
    from mathematics.special.angles import cos, sin

    ten = decimal("10000", DIMENSIONLESS)
    theta = degrees(decimal("50", DIMENSIONLESS))
    tangent = ten * sin(theta) * (1.0 / cos(theta))
    half = tangent * 0.5
    third = decimal("5000", DIMENSIONLESS) * decimal("5000", DIMENSIONLESS) * (1.0 / half)
    bo = half + third
    amplitude = ten * ten * (1.0 / bo)
    modern = ten * sin(degrees(decimal("100", DIMENSIONLESS)))
    return {"tangent": tangent, "half": half, "third": third, "bo": bo, "amplitude": amplitude, "modern": modern}


def sublimity():
    """One semi-parabola in Galileo's terms, elevation 50° at its end, the sum of sublimity and altitude 10 000: the
    axis ec with the altitude ca and the sublimity ae, the amplitude cb, and the tangent at b meeting the axis at d,
    with da = ca. Every length from the law: H = D sin² θ, S = D cos² θ, amplitude 2√(SH) = D sin 2θ."""
    d_total = 10000.0
    th = math.radians(50)
    h, s = d_total * math.sin(th) ** 2, d_total * math.cos(th) ** 2
    amp = 2 * math.sqrt(s * h)
    frame = Frame(70, 24, 420, 250, (-1500, 11000), (-200, 12200))
    body = []
    pts = [(amp * u, h * (1 - u * u)) for u in (k / 60 for k in range(61))]
    body.append(line(frame, pts, "range", 2.2))
    body.append(segment(frame.x(0), frame.y(0), frame.x(0), frame.y(max(h + s, 2 * h)), "ink-3", 1.0))
    body.append(segment(frame.x(-800), frame.y(0), frame.x(amp + 800), frame.y(0), "ink-3", 1.0))
    body.append(segment(frame.x(amp), frame.y(0), frame.x(0), frame.y(2 * h), "truth", 1.4, "6 3"))
    for x, y, name, dx in ((0, h + s, "e", -10), (0, h, "a", -10), (0, 0, "c", -10), (amp, 0, "b", 8), (0, 2 * h, "d", -10)):
        body.append(dots(frame, [(x, y)], "ink", 3.0))
        body.append(text(frame.x(x) + dx, frame.y(y) + 4, name, "end" if dx < 0 else "start", "ink", 12, weight="600"))
    body.append(text(frame.x(0) + 8, frame.y(h + s / 2) + 4, f"sublimity S = {number(s, 5)}", "start", "ink-2", 10))
    body.append(text(frame.x(0) + 8, frame.y(h / 2) + 4, f"altitude H = {number(h, 5)}", "start", "ink-2", 10))
    body.append(text(frame.x(amp / 2), frame.y(0) + 16, f"amplitude cb = 2√(SH) = {number(amp, 5)}", "middle", "range", 10))
    body.append(text(frame.x(amp) - 30, frame.y(0) - 8, "50°", "end", "truth", 10))
    body.append(text(frame.x(0) + 8, frame.y(2 * h) + 4, "da = ca: the tangent at b", "start", "truth", 10))
    return svg(520, 300, "A semi-parabola with its sublimity, altitude and amplitude in Galileo's terms", "".join(body))


# --- 3.7: Galileo's tables of amplitudes and altitudes (Props. XII and XIII) ------------------------------------

_TABLE_CACHE = {}


def range_table():
    """Every printed entry of Galileo's two tables (simulation/datasets/galileo_ranges.py) against the law, each as
    (printed, exact quantity, printed less exact): amplitudes against 10 000 sin 2θ, altitudes against 10 000 sin² θ,
    the sines proven (A1.8). Returns {"amplitudes": {θ: row}, "altitudes": {θ: row}}."""
    if _TABLE_CACHE:
        return _TABLE_CACHE
    from mathematics.special.angles import sin
    from simulation.datasets.galileo_ranges import ALTITUDES, AMPLITUDES, SCALE

    ten = decimal(str(SCALE), DIMENSIONLESS)
    amplitudes = {}
    for theta, printed in AMPLITUDES.items():
        exact = ten * sin(degrees(decimal(str(2 * theta), DIMENSIONLESS)))
        amplitudes[theta] = (printed, exact, printed - exact.value)
    altitudes = {}
    for theta, printed in ALTITUDES.items():
        s = sin(degrees(decimal(str(theta), DIMENSIONLESS)))
        exact = ten * s * s
        altitudes[theta] = (printed, exact, printed - exact.value)
    _TABLE_CACHE.update({"amplitudes": amplitudes, "altitudes": altitudes})
    return _TABLE_CACHE


def table_verdicts(kind):
    """The entries of one table ("amplitudes" or "altitudes") sorted by how far each misses the law, in units of the
    least count (1): "rounded" (within ½, a correct rounding), "one" (within one unit), "beyond", and "edge" for a row
    whose exact value's range straddles a miss of ½ or 1, whose verdict the arithmetic cannot prove (at 30° the
    altitude is 2500 exactly, sin 30° being ½, and the printed 2499 misses by one unit exactly)."""
    out = {"rounded": [], "one": [], "beyond": [], "edge": []}
    for theta, (_, exact, miss) in range_table()[kind].items():
        if any(abs(abs(miss) - edge) <= exact.radius for edge in (0.5, 1.0)):
            out["edge"].append(theta)
            continue
        out["rounded" if abs(miss) <= 0.5 else "one" if abs(miss) <= 1.0 else "beyond"].append(theta)
    return out


def galileo_arithmetic():
    """Galileo's own procedure, replayed in whole units. Amplitudes (Prop. XII, p. 283): the tangent t = 10 000 tan θ
    rounded to a unit, its half h = t/2, the third proportional 5000²/h rounded, the amplitude 10⁸/(h + third)
    rounded. Altitudes (Prop. XIII, p. 285): from a printed amplitude A, the altitude and the sublimity are the two
    parts of 10 000 whose product is (A/2)², 5000 ∓ √(5000² − (A/2)²), the root rounded. Returns
    {"amplitudes": {θ: value}, "altitudes": {θ: value}, "near_half": [...]}: the last lists every rounding whose
    argument lies within 10⁻⁶ of a half-unit, where binary64 could round the other way (none, for these tables)."""
    from simulation.datasets.galileo_ranges import AMPLITUDES

    near = []

    def unit(x, where):
        if abs(x - math.floor(x) - 0.5) < 1e-6:
            near.append(where)
        return math.floor(x + 0.5)

    amplitudes = {}
    for theta in AMPLITUDES:
        if theta == 45:
            amplitudes[theta] = 10000
            continue
        t = unit(10000 * math.tan(math.radians(theta)), (theta, "tangent"))
        h = t / 2
        third = unit(5000 * 5000 / h, (theta, "third"))
        amplitudes[theta] = unit(1e8 / (h + third), (theta, "amplitude"))
    altitudes = {}
    for theta, a in AMPLITUDES.items():
        root = unit(math.sqrt(5000 * 5000 - (a / 2) ** 2), (theta, "root"))
        altitudes[theta], altitudes[90 - theta] = 5000 + root, 5000 - root
    altitudes[90] = 10000
    return {"amplitudes": amplitudes, "altitudes": altitudes, "near_half": near}


def replay_counts():
    """How far the replay of galileo_arithmetic agrees with the printed tables: for the amplitudes (entries
    reproduced, entries one unit off), for the altitudes (entries reproduced, —), and the number of the 44 pairs of
    printed altitudes at θ and 90° − θ that sum to 10 000, as two parts of one line must."""
    from simulation.datasets.galileo_ranges import ALTITUDES, AMPLITUDES

    g = galileo_arithmetic()
    out = {}
    for kind, printed in (("amplitudes", AMPLITUDES), ("altitudes", ALTITUDES)):
        same = sum(1 for t in printed if printed[t] == g[kind][t])
        by_one = sum(1 for t in printed if abs(printed[t] - g[kind][t]) == 1)
        out[kind] = (same, by_one)
    out["pairs"] = sum(1 for t in range(1, 45) if ALTITUDES[t] + ALTITUDES[90 - t] == 10000)
    return out


def table_unit_mm():
    """One unit of Galileo's tables for a ball fired at 20 m/s under g_R: v²/(2g) / 10 000, in millimetres."""
    return 400.0 / (2.0 * surface_pull().value) / 10000.0 * 1000.0


def table_radius():
    """The largest radius among the exact values of both tables, in units of the tables."""
    return max(row[1].radius for kind in ("amplitudes", "altitudes") for row in range_table()[kind].values())


def altitude_sensitivity(theta):
    """dH/dA = ½ |tan 2θ|, the change in an altitude for a unit's change in the amplitude it is computed from."""
    return 0.5 * abs(math.tan(math.radians(2 * theta)))


def table_row(kind, theta):
    """One row of a table as (printed, exact value, printed less exact), the exact value a float read from its
    range (radius below 10⁻⁹)."""
    printed, exact, miss = range_table()[kind][theta]
    return printed, exact.value, miss


def range_table_figure():
    """Each printed entry less the law, in units of the least count, against the elevation: the amplitudes (45° to
    89°) and the altitudes (1° to 90°), with the band of correct rounding, ±½. An entry beyond the frame is drawn at
    its edge with its miss written beside it."""
    rows = range_table()
    edge = 3.1
    frame = Frame(64, 30, 470, 230, (0, 91), (-3.3, 3.3))
    body = [frame.axes(ticks(0, 90, 15), ticks(-3, 3, 1), "elevation, degrees", "printed less exact, units")]
    body.append(shade(frame, 0, 91, -0.5, 0.5, "ink-3", 0.22))
    for kind, ink, hollow in (("altitudes", "range", True), ("amplitudes", "truth", False)):
        pts = [(t, max(-edge, min(edge, m))) for t, (_, _, m) in rows[kind].items()]
        body.append(dots(frame, pts, ink, 3.2, hollow=hollow))
        for t, (_, _, m) in rows[kind].items():
            if abs(m) > edge:
                y = frame.y(edge if m > 0 else -edge)
                body.append(text(frame.x(t) + 7, y + 4, f"{t}°: {m:+.1f}", "start", "refuse", 10))
    body.append(key(64, 318, [("truth", "amplitudes, against 10 000 sin 2θ", "dot"),
                              ("range", "altitudes, against 10 000 sin² θ (hollow)", "dot")], step=15, size=10))  # fmt: skip
    body.append(text(frame.x(2), frame.y(0.5) - 5, "correct rounding, within ±½", "start", "ink-2", 10))
    return svg(560, 350, "Galileo's tables of ranges less the law, in units of their last place", "".join(body))


# --- 3.9: an accelerating frame (the toss beside two trains, the drop in a braking cabin) -----------------

TRAINS = "10"  # m/s, the trains of ONE_BALL_TWO_TRAINS
TOSS = "4.91"  # m/s, the toss straight up, measured beside the trains
SPEEDING = "2"  # m/s², the speeding train's acceleration


def _accel(x_text):
    return Vector2(decimal(x_text, METRE_PER_SECOND_SQUARED), 0.0 * METRE_PER_SECOND_SQUARED)


def two_trains_numbers(accel_text=SPEEDING):
    """The ball tossed straight up at TOSS m/s from the hands of two throwers moving at TRAINS m/s, one steady and
    one speeding up at accel_text m/s², under the Earth's pull g_R. A dict of quantities from the calculator: the
    time back at hand height "T"; the ball's place along the track "ball"; the steady and speeding throwers'
    places "steady" and "speeding"; the ball from the speeding thrower, x − X, "gap"; and ½ A T², "half_A_T2"."""
    u = decimal(TRAINS, METRE_PER_SECOND)
    origin = metres(0, 0)
    ball_v = Vector2(u, decimal(TOSS, METRE_PER_SECOND))
    times = closed_form.times_at(origin, ball_v, _pull_vector(), 1, 0.0 * METRE)
    t = max(times, key=lambda q: q.value)
    ball = closed_form.position_at(origin, ball_v, _pull_vector(), t)[0]
    train_v = Vector2(u, 0.0 * METRE_PER_SECOND)
    steady = closed_form.position_at(origin, train_v, _accel("0"), t)[0]
    speeding = closed_form.position_at(origin, train_v, _accel(accel_text), t)[0]
    half = decimal("0.5", DIMENSIONLESS) * decimal(accel_text, METRE_PER_SECOND_SQUARED) * t * t
    return {"T": t, "ball": ball, "steady": steady, "speeding": speeding, "gap": ball - speeding, "half_A_T2": half}


def two_trains():
    """One toss seen from the platform, from the steady train and from the speeding one. The ball, x(t), from the
    calculator under g_R; each train's origin X(t) = u t + ½ A t²; the ball in each train's frame is x − X."""
    pull = _pull_vector()
    u, big_a = float(TRAINS), float(SPEEDING)
    n = two_trains_numbers()
    t_end = n["T"].value
    ball_v = Vector2(decimal(TRAINS, METRE_PER_SECOND), decimal(TOSS, METRE_PER_SECOND))

    def place(t):
        p = closed_form.position_at(metres(0, 0), ball_v, pull, decimal(repr(t), SECOND))
        return p[0].value, p[1].value

    times = [t_end * k / 60 for k in range(61)]
    path = [place(t) for t in times]
    top = Frame(60, 44, 520, 140, (-0.5, 12.5), (-0.15, 1.45))
    body = [title(60, 22, "seen from the platform"),
            top.axes(ticks(0, 12, 2), ticks(0, 1.2, 0.4, digits=1), "along the track, m", "up, m")]  # fmt: skip
    body.append(line(top, path, "ink", 1.8))
    marks = [k / 10 for k in range(0, 10)] + [t_end]
    body.append(dots(top, [(u * t, -0.06) for t in marks], "truth", 2.4))
    body.append(dots(top, [(u * t + 0.5 * big_a * t * t, 0.06) for t in marks], "refuse", 2.4))
    body.append(text(top.x(n["steady"].value) - 4, top.y(-0.06) + 14,
                     f"steady thrower, {number(n['steady'].value, 4)} m", "end", "truth", 10))  # fmt: skip
    body.append(text(top.x(n["speeding"].value), top.y(0.3),
                     f"speeding thrower, {number(n['speeding'].value, 4)} m", "end", "refuse", 10))  # fmt: skip
    panels = (("from the steady train: up and down", 0.0, "truth", 60),
              (f"from the speeding train: a′ = (−{number(big_a, 2)}, −g_R)", big_a, "refuse", 340))
    for words, accel, ink, left in panels:
        panel = Frame(left + 20, 262, 220, 140, (-1.3, 0.3), (-0.15, 1.45))
        body += [title(left, 238, words, size=11),
                 panel.axes(ticks(-1.2, 0, 0.4, digits=1), ticks(0, 1.2, 0.4, digits=1), "along the train, m", "")]  # fmt: skip
        body.append(line(panel, [(x - u * t - 0.5 * accel * t * t, y) for t, (x, y) in zip(times, path)], ink, 2.0))
        end = n["gap"].value if accel else n["ball"].value - n["steady"].value
        body.append(dots(panel, [(0.0, 0.0)], "ink", 3.0))
        body.append(dots(panel, [(end, 0.0)], ink, 3.4, hollow=True))
        body.append(text(panel.x(0.0) + 6, panel.y(0) - 6, "hand", "start", "ink-2", 10))
    body.append(text(60, 452, f"back at hand height at {number(t_end, 6)} s; the speeding hand is then "
                     f"{number(-n['gap'].value, 5)} m ahead of the ball;", "start", "ink-2", 10))  # fmt: skip
    body.append(text(60, 467, "throwers marked every 0.1 s", "start", "ink-2", 10))
    return svg(620, 480, "One toss seen from the platform, from a steady train and from a speeding one",
               "".join(body))  # fmt: skip


def apparent_tilt(accel_text=SPEEDING):
    """The angle from the vertical, in degrees, of the acceleration (−A, −g_R) every free body has in a frame
    speeding up at accel_text m/s²: arctan(A / g_R), on the central value of g_R (its radius moves the angle in
    the eighth figure)."""
    return math.degrees(math.atan(float(accel_text) / surface_pull().value))


BRAKING = "0.5"  # m/s², a chosen braking of the ship; Galileo's barge gives no figure


def braking_drop(accel_text=BRAKING):
    """The cabin's drop of CABIN_DROP metres on a ship at CABIN_SHIP m/s that brakes at accel_text m/s², under g_R:
    (the time of the fall; the drop's place along the deck at landing, from the deck frame's calculator with
    a′ = a − A; the same from the shore's calculator as x − X; A h / g_R). Each a quantity."""
    big_a = _accel("-" + accel_text)
    a_deck = _pull_vector() - big_a
    top = metres(0, CABIN_DROP)
    fall = closed_form.times_at(top, speeds(0, 0), a_deck, 1, 0.0 * METRE)
    t = max(fall, key=lambda q: q.value)
    on_deck = closed_form.position_at(top, speeds(0, 0), a_deck, t)[0]
    ship_v = speeds(CABIN_SHIP, 0)
    shore_drop = closed_form.position_at(top, ship_v, _pull_vector(), t)[0]
    shore_vessel = closed_form.position_at(metres(0, 0), ship_v, big_a, t)[0]
    rule = decimal(accel_text, METRE_PER_SECOND_SQUARED) * decimal(CABIN_DROP, METRE) / surface_pull()
    return t, on_deck, shore_drop - shore_vessel, rule


def braking_drop_figure():
    """Left: the cabin's drop on a ship braking at BRAKING m/s², falling forward of the vessel by A h / g_R. Right:
    that shift against A for the 1.5 m drop, a straight line through the steady ship's 0."""
    t, on_deck, _, shift = braking_drop()
    h, big_a, g = float(CABIN_DROP), float(BRAKING), surface_pull().value
    left = Frame(70, 44, 220, 220, (-0.1, 0.25), (-0.2, 1.85))
    body = [title(40, 22, f"over the deck of a ship braking at {BRAKING} m/s²"),
            left.axes(ticks(0, 0.2, 0.1, digits=1), ticks(0, 1.5, 0.5, digits=1), "forward, m", "up, m")]  # fmt: skip
    steps = [t.value * k / 40 for k in range(41)]
    body.append(line(left, [(0.0, h - 0.5 * g * s * s) for s in steps], "ink-3", 1.2, "4 3"))
    body.append(line(left, [(0.5 * big_a * s * s, h - 0.5 * g * s * s) for s in steps], "refuse", 2.0))
    body.append(dots(left, [(0.0, h)], "ink", 3.0))
    body.append(segment(left.x(-0.03), left.y(0), left.x(0.03), left.y(0), "ink", 3.0))
    body.append(text(left.x(0.0) + 6, left.y(h) - 6, "bottle", "start", "ink-2", 10))
    body.append(text(left.x(0.0), left.y(0) + 16, "vessel", "middle", "ink-2", 10))
    body.append(text(left.x(on_deck.value), left.y(0.12), f"{number(on_deck.value * 100, 3)} cm", "middle", "refuse", 10))
    right = Frame(390, 44, 220, 220, (0, 3.2), (0, 0.55))
    body += [title(370, 22, "the shift b h / g_R for h = 1.5 m"),
             right.axes(ticks(0, 3, 1), ticks(0, 0.5, 0.1, digits=1), "braking b, m/s²", "m")]  # fmt: skip
    body.append(line(right, [(k * 0.1, k * 0.1 * h / g) for k in range(31)], "refuse", 2.0))
    body.append(dots(right, [(big_a, shift.value), (0.0, 0.0)], "ink", 3.0))
    body.append(text(right.x(big_a) + 6, right.y(shift.value) - 6, f"{BRAKING} m/s²: {number(shift.value * 100, 3)} cm",
                     "start", "ink-2", 10))  # fmt: skip
    body.append(text(right.x(0.0) + 6, right.y(0.0) - 8, "steady: 0", "start", "ink-2", 10))
    return svg(660, 320, "The cabin's drop on a braking ship lands forward of the vessel by b h / g", "".join(body))


# --- 3.10: YBC 7289 and the measure of length ---------------------------------------------------

from fractions import Fraction  # noqa: E402  (the tablet's arithmetic is exact)

TABLET_RATIO = (1, 24, 51, 10)  # the digits along the diagonal, as CDLI transliterates them
TABLET_DIAGONAL = (42, 25, 35)  # the digits below it
TABLET_SIDE = 30


def sexagesimal_value(places):
    """A sexagesimal number read place by place, the first place the units, as an exact fraction."""
    return sum(Fraction(d, 60**k) for k, d in enumerate(places))


def sexagesimal_digits(x, places):
    """The first `places` sexagesimal digits of a positive fraction, truncated, units first."""
    x = Fraction(x)
    digits = []
    for _ in range(places):
        whole = int(x)
        digits.append(whole)
        x = (x - whole) * 60
    return tuple(digits)


def root_two_digits(places):
    """The sexagesimal digits of √2, truncated, from the integer square root of 2 × 60^(2k): exact."""
    k = places - 1
    n = math.isqrt(2 * 60 ** (2 * k))
    digits = []
    for _ in range(places):
        digits.append(n % 60)
        n //= 60
    return tuple(reversed(digits))


def written_sexagesimal(places):
    """1;24,51,10 for (1, 24, 51, 10)."""
    head, *rest = places
    return f"{head};" + ",".join(str(d) for d in rest) if rest else str(head)


def ybc_numbers():
    """The tablet's arithmetic, exact: its ratio as a fraction and a decimal, the half unit of its last place, √2 minus
    it, the shortfall of its square from 2, 30 times it in sexagesimal, and √2's own digits."""
    ratio = sexagesimal_value(TABLET_RATIO)
    diagonal = sexagesimal_value(TABLET_DIAGONAL)
    product = TABLET_SIDE * ratio
    half_unit = Fraction(1, 2 * 60**3)
    return {
        "ratio": ratio,
        "ratio_float": float(ratio),
        "numerator": ratio.numerator,
        "denominator": ratio.denominator,
        "half_unit": float(half_unit),
        "root_minus_ratio": math.sqrt(2) - float(ratio),
        "share_of_half_unit": (math.sqrt(2) - float(ratio)) / float(half_unit),
        "square_short": 2 - ratio * ratio,
        "product_digits": sexagesimal_digits(product, 3),
        "product_exact": product == diagonal,
        "diagonal_float": float(diagonal),
        "diagonal_error": 30 * math.sqrt(2) - float(diagonal),
        "diagonal_half_unit": float(Fraction(1, 2 * 60**2)),
        "root_digits": root_two_digits(7),
        "half_reading": sexagesimal_digits(ratio / 2, 4),
    }


def ybc_verdicts():
    """The two records of simulation/datasets/ybc_7289.py against Euclid's s√2, as the preset reads them:
    (separation in σ, verdict) for the ratio and for the diagonal of side 30."""
    from mathematics.core.quantity import sqrt as qsqrt
    from simulation.datasets.ybc_7289 import YBC_7289

    root = qsqrt(decimal("2", DIMENSIONLESS))
    ratio, diagonal = YBC_7289.measurements.values()
    one = compare("Euclid: √2", root, ratio)
    thirty = compare("Euclid: 30 √2", decimal("30", DIMENSIONLESS) * root, diagonal)
    return (one.separation, one.verdict), (thirty.separation, thirty.verdict)


def heron_steps(count=4):
    """The averaging step x → (x + 2/x)/2 from 3/2, exact: each iterate, its square's excess over 2, and its first five
    sexagesimal digits (truncated)."""
    x = Fraction(3, 2)
    rows = []
    for _ in range(count):
        rows.append((x, x * x - 2, sexagesimal_digits(x, 5)))
        x = (x + 2 / x) / 2
    return rows


def ybc_tablet():
    """Left: the tablet's face as a schematic, the square with its two diagonals and its three numbers in modern
    notation where the dataset places them. Right: the number line near √2 magnified, the tablet's 1;24,51,10 with the
    half unit of its last place either side, √2, and the averaging rule's 577/408."""
    n = ybc_numbers()
    body = [title(30, 22, "YBC 7289, redrawn (schematic)")]
    cx, cy, rad = 150, 170, 118
    body.append(f'<circle cx="{cx}" cy="{cy}" r="{rad}" style="fill:none;stroke:var(--ink-3);stroke-width:1.4"/>')
    s = 70
    corners = [(cx - s, cy - s), (cx + s, cy - s), (cx + s, cy + s), (cx - s, cy + s)]
    for (x1, y1), (x2, y2) in zip(corners, corners[1:] + corners[:1]):
        body.append(segment(x1, y1, x2, y2, "ink", 1.6))
    body.append(segment(cx - s, cy - s, cx + s, cy + s, "ink", 1.2))
    body.append(segment(cx - s, cy + s, cx + s, cy - s, "ink", 1.2))
    body.append(text(cx - s + 18, cy - s - 8, "30", "middle", "truth", 13))
    body.append(text(cx, cy - 6, written_sexagesimal(TABLET_RATIO), "middle", "range", 13))
    body.append(text(cx, cy + 22, written_sexagesimal(TABLET_DIAGONAL), "middle", "range", 13))
    body.append(text(cx, cy + rad + 22, "side 30; along the diagonal 1;24,51,10; below it 42;25,35", "middle",
                     "ink-2", 10))  # fmt: skip
    root = math.sqrt(2)
    frame = Frame(340, 90, 270, 140, (-3.2e-6, 3.2e-6), (0, 1))
    body.append(title(330, 22, "near √2, magnified: x − √2"))
    marks = [(k * 1e-6, f"{k}×10⁻⁶".replace("-", "−") if k else "0") for k in (-3, -1, 0, 1, 3)]
    body.append(frame.axes(marks, [], "", ""))
    centre = n["ratio_float"] - root
    half = n["half_unit"]
    body.append(shade(frame, centre - half, centre + half, 0.35, 0.65, "range", 0.25))
    body.append(segment(frame.x(centre), frame.y(0.25), frame.x(centre), frame.y(0.75), "range", 2.2))
    body.append(text(frame.x(centre), frame.y(0.84), "1;24,51,10", "middle", "range", 10))
    body.append(segment(frame.x(0), frame.y(0.1), frame.x(0), frame.y(0.92), "truth", 2.2))
    body.append(text(frame.x(0) + 4, frame.y(0.97), "√2", "start", "truth", 11))
    nxt = float(heron_steps(3)[2][0]) - root
    body.append(segment(frame.x(nxt), frame.y(0.15), frame.x(nxt), frame.y(0.5), "refuse", 2.0, "4 3"))
    body.append(text(frame.x(nxt), frame.y(0.04), "577/408", "middle", "refuse", 10))
    return svg(640, 320, "YBC 7289's square and its numbers, and the tablet's ratio beside the square root of two",
               "".join(body))  # fmt: skip


def turned_lengths(angles=("0", "30", "45")):
    """A displacement of 5 m, Euclidean, turned through each angle: its length under the three metrics, quantities."""
    rows = []
    for a in angles:
        v = polar(decimal("5", METRE), degrees(decimal(a, DIMENSIONLESS)))
        rows.append((a, EUCLIDEAN.length(v), MANHATTAN.length(v), CHEBYSHEV.length(v)))
    return rows


def best_range_by_norm(speed="20", g="9.8"):
    """The greatest range at a launch speed S read by each norm, all at 45°: S²/g, S²/(2g), 2S²/g, floats in metres."""
    s, gg = float(speed), float(g)
    return {"euclidean": s * s / gg, "taxicab": s * s / (2 * gg), "largest": 2 * s * s / gg}


def parallelogram_check():
    """|a + b|² + |a − b|² against 2|a|² + 2|b|² for a = (1, 0) m and b = (0, 1) m, under each metric: floats."""
    a, b = metres(1, 0), metres(0, 1)
    out = {}
    for metric, _, name in METRICS:
        left = metric.length(a + b).value ** 2 + metric.length(a - b).value ** 2
        right = 2 * metric.length(a).value ** 2 + 2 * metric.length(b).value ** 2
        out[name] = (left, right)
    return out


DOT_PAIR = ((4, 1), (1, 3))  # m: the two steps of Figure dot-parallelogram


def dot_numbers():
    """The pair a = (4, 1) m, b = (1, 3) m: a · b, |a|, |b|, the angle between them in degrees, the component of b
    along a, and the two sides of the parallelogram law, from the engine's vectors: floats."""
    a, b = metres(*DOT_PAIR[0]), metres(*DOT_PAIR[1])
    dot = a.dot(b).value
    la, lb = a.magnitude().value, b.magnitude().value
    return {
        "dot": dot,
        "a": la,
        "b": lb,
        "angle": math.degrees(math.acos(dot / (la * lb))),
        "along": dot / la,
        "sum_sq": (a + b).magnitude().value ** 2,
        "diff_sq": (a - b).magnitude().value ** 2,
        "right": 2 * la * la + 2 * lb * lb,
    }


def dot_parallelogram():
    """Left: two steps a and b from one tail, the angle θ between them, and the component of b along a. Right: the
    parallelogram on a and b, its diagonals a + b and a − b."""
    n = dot_numbers()
    (ax, ay), (bx, by) = DOT_PAIR
    left = Frame(50, 40, 240, 200, (-0.5, 5.0), (-0.5, 4.0))
    body = [title(30, 22, "a · b = |a| |b| cos θ"), left.axes(ticks(0, 4, 1), ticks(0, 3, 1), "m", "")]
    o = (left.x(0), left.y(0))
    for (px, py), ink, name in (((ax, ay), "range", "a"), ((bx, by), "refuse", "b")):
        body.append(arrow(o[0], o[1], left.x(px) - o[0], left.y(py) - o[1], ink, 2.2, 7))
        body.append(text(left.x(px) + 6, left.y(py) - 4, name, "start", ink, 12))
    along = n["along"] / n["a"]
    foot = (ax * along, ay * along)
    body.append(segment(left.x(bx), left.y(by), left.x(foot[0]), left.y(foot[1]), "ink-3", 1.2, "3 3"))
    body.append(segment(o[0], o[1], left.x(foot[0]), left.y(foot[1]), "truth", 4.0, opacity=0.45))
    t0, t1 = math.atan2(ay, ax), math.atan2(by, bx)
    arc = [(0.8 * math.cos(t0 + k * (t1 - t0) / 20), 0.8 * math.sin(t0 + k * (t1 - t0) / 20)) for k in range(21)]
    body.append(line(left, arc, "ink-2", 1.2))
    mid = (t0 + t1) / 2
    body.append(text(left.x(0.5 * math.cos(mid)), left.y(0.5 * math.sin(mid)) + 4, "θ", "middle", "ink-2", 11))
    right = Frame(370, 40, 240, 200, (-0.5, 5.5), (-0.5, 4.5))
    body += [title(350, 22, "|a + b|² + |a − b|² = 2|a|² + 2|b|²"),
             right.axes(ticks(0, 5, 1), ticks(0, 4, 1), "m", "")]  # fmt: skip
    o = (right.x(0), right.y(0))
    corners = [(0, 0), (ax, ay), (ax + bx, ay + by), (bx, by), (0, 0)]
    body.append(line(right, corners, "ink-3", 1.2))
    body.append(arrow(o[0], o[1], right.x(ax) - o[0], right.y(ay) - o[1], "range", 2.2, 7))
    body.append(arrow(o[0], o[1], right.x(bx) - o[0], right.y(by) - o[1], "refuse", 2.2, 7))
    body.append(arrow(o[0], o[1], right.x(ax + bx) - o[0], right.y(ay + by) - o[1], "truth", 2.0, 7))
    body.append(arrow(right.x(bx), right.y(by), right.x(ax) - right.x(bx), right.y(ay) - right.y(by), "ink-2", 1.6, 6))
    body.append(key(50, 290, [("range", f"a = (4, 1) m, |a|² = {number(n['a'] ** 2, 3)} m²"),
                              ("refuse", f"b = (1, 3) m, |b|² = {number(n['b'] ** 2, 3)} m²")], size=10))  # fmt: skip
    body.append(text(50, 324, f"θ = {number(n['angle'], 4)}°; the thick segment is b · â = {number(n['along'], 4)} m",
                     "start", "ink-2", 10))  # fmt: skip
    body.append(key(370, 290, [("truth", f"a + b, |a + b|² = {number(n['sum_sq'], 3)} m²"),
                               ("ink-2", f"a − b, from b to a, |a − b|² = {number(n['diff_sq'], 3)} m²")],
                    size=10))  # fmt: skip
    return svg(640, 340, "The dot product read as a length times a component, and the parallelogram law",
               "".join(body))  # fmt: skip


# --- 3.11: handedness ---------------------------------------------------------------------------


def orientation(a, b, c):
    """D(a, b, c) = a₁(b₂c₃ − b₃c₂) + a₂(b₃c₁ − b₁c₃) + a₃(b₁c₂ − b₂c₁), with ranges: the signed volume of the box
    the three vectors span, computed as a · (b × c)."""
    return a.dot(b.cross(c))


def sine_quotients(steps=("0.5", "0.1", "0.01", "0.001")):
    """sin x / x with its bounds 1 − x²/2 < cos x < sin x / x < 1 at shrinking x, from the proven sines of
    mathematics.angles: rows (x, 1 − x²/2, cos x, sin x / x) as quantities."""
    from mathematics.special.angles import cos, sin

    rows = []
    for x_text in steps:
        x = decimal(x_text, DIMENSIONLESS)
        rows.append((x, 1.0 * ONE_Q - x * x * decimal("0.5", DIMENSIONLESS), cos(x), sin(x) / x))
    return rows


ONE_Q = decimal("1", DIMENSIONLESS)


def sine_bounds():
    """Left: the angle x at the centre of a unit circle, the triangle OAP inside the sector OAP inside the triangle OAQ,
    so sin x < x < tan x. Right: sin x / x squeezed between cos x and 1, with 1 − x²/2 below cos x, as x shrinks."""
    x0 = 0.7
    c, s, t = math.cos(x0), math.sin(x0), math.tan(x0)
    left = Frame(50, 40, 230, 230, (-0.1, 1.25), (-0.1, 1.25))
    body = [title(30, 22, f"the angle x = {x0} rad on a circle of radius 1")]

    def poly(points, opacity):
        drawn = " ".join(f"{left.x(a):.1f},{left.y(b):.1f}" for a, b in points)
        return (f'<polygon points="{drawn}" style="fill:{colour("range")};fill-opacity:{opacity};'
                f'stroke:{colour("ink-2")};stroke-width:1.2"/>')  # fmt: skip

    body.append(poly([(0, 0), (1, 0), (1, t)], 0.08))
    sector = [(0, 0)] + [(math.cos(k * x0 / 30), math.sin(k * x0 / 30)) for k in range(31)]
    body.append(poly(sector, 0.14))
    body.append(poly([(0, 0), (1, 0), (c, s)], 0.22))
    quarter = [(math.cos(k * math.pi / 80), math.sin(k * math.pi / 80)) for k in range(41)]
    body.append(line(left, quarter, "ink-3", 1.0, "3 3"))
    body.append(segment(left.x(c), left.y(s), left.x(c), left.y(0), "truth", 2.4))
    body.append(segment(left.x(1), left.y(0), left.x(1), left.y(t), "refuse", 2.4))
    for (px, py), name, dx, dy in (((0, 0), "O", -8, 14), ((1, 0), "A", 6, 14), ((c, s), "P", -6, -8),
                                   ((1, t), "Q", 6, 0)):  # fmt: skip
        body.append(dots(left, [(px, py)], "ink", 2.8))
        body.append(text(left.x(px) + dx, left.y(py) + dy, name, "middle", "ink", 11))
    body.append(text(left.x(c) - 4, left.y(s / 2), "sin x", "end", "truth", 10))
    body.append(text(left.x(1) + 6, left.y(t / 2), "tan x", "start", "refuse", 10))
    body.append(text(left.x(0.32), left.y(0.11), "x", "middle", "ink-2", 11))
    right = Frame(380, 40, 230, 230, (0, 1.5), (-0.15, 1.1))
    body += [title(360, 22, "sin x / x between cos x and 1"),
             right.axes(ticks(0, 1.5, 0.5), ticks(0, 1, 0.5), "x, rad", "")]  # fmt: skip
    xs = [0.005 + k * 1.495 / 120 for k in range(121)]
    body.append(line(right, [(x, 1.0) for x in xs], "ink-3", 1.4))
    body.append(line(right, [(x, math.sin(x) / x) for x in xs], "range", 2.2))
    body.append(line(right, [(x, math.cos(x)) for x in xs], "truth", 1.8, "5 3"))
    body.append(line(right, [(x, 1 - x * x / 2) for x in xs], "refuse", 1.6, "2 3"))
    body.append(key(380, 318, [("range", "sin x / x", "line"), ("truth", "cos x", "dash"),
                               ("refuse", "1 − x²/2", "dotted")], size=10))  # fmt: skip
    body.append(text(50, 305, "The three areas: ½ sin x < ½ x < ½ tan x.", "start", "ink-2", 10))
    body.append(text(50, 322, "OAP darkest, the sector OAP, then OAQ.", "start", "ink-2", 10))
    return svg(640, 380, "The triangle, the sector and the larger triangle on one angle, and sin x over x squeezed to one",
               "".join(body))  # fmt: skip


HELIX = ("0.5", "2", "0.6")  # m, rad/s, m/s: MIRROR_HELIX's radius, rate and climb


def helix_triad(climb=HELIX[2]):
    """The helix (R cos ωt, R sin ωt, c t) at t = 0: its velocity, acceleration and rate of change of acceleration as
    vectors, and the orientation number of the three, c R² ω⁵."""
    from mathematics.geometry.vector import Vector3

    r, w, c = (float(x) for x in (HELIX[0], HELIX[1], climb))
    mps, mps2 = METRE_PER_SECOND, METRE_PER_SECOND_SQUARED
    jerk_unit = mps2 / SECOND
    v = Vector3(0.0 * mps, decimal(repr(r * w), mps), decimal(repr(c), mps))
    acc = Vector3(decimal(repr(-r * w * w), mps2), 0.0 * mps2, 0.0 * mps2)
    jerk = Vector3(0.0 * jerk_unit, decimal(repr(-r * w**3), jerk_unit), 0.0 * jerk_unit)
    return v, acc, jerk, orientation(v, acc, jerk)


def axes_orientation():
    """D of the right-handed axes, of their mirror image across the x-y plane (z reversed), and of the axes turned by
    30° about z and then 40° about x: quantities."""
    from mathematics.geometry.vector import Vector3

    def vec(p):
        return Vector3(*(decimal(repr(q), DIMENSIONLESS) for q in p))

    def turn_z(p, ang):
        c, s = math.cos(ang), math.sin(ang)
        return (c * p[0] - s * p[1], s * p[0] + c * p[1], p[2])

    def turn_x(p, ang):
        c, s = math.cos(ang), math.sin(ang)
        return (p[0], c * p[1] - s * p[2], s * p[1] + c * p[2])

    axes = [(1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)]
    mirror = [(p[0], p[1], -p[2]) for p in axes]
    turned = [turn_x(turn_z(p, math.radians(30)), math.radians(40)) for p in axes]
    return [orientation(*(vec(p) for p in s)) for s in (axes, mirror, turned)]


def mirror_helix():
    """The right-handed helix of MIRROR_HELIX and its image in the plane z = 0, in an oblique view."""
    r, w, c = (float(x) for x in HELIX)

    def project(x, y, z):
        return x + 0.45 * y, z + 0.32 * y

    body = []
    for left, sign, label in ((40, 1, ("right-handed:", "up as it turns counterclockwise")),
                              (340, -1, ("its image in a mirror at z = 0:", "left-handed"))):  # fmt: skip
        ys = (-0.4, 2.2) if sign > 0 else (-2.2, 0.4)
        frame = Frame(left + 20, 40, 240, 240, (-1.0, 1.0), ys)
        times = [k * 3.0 / 240 for k in range(241)]
        pts = [project(r * math.cos(w * t), r * math.sin(w * t), sign * c * t) for t in times]
        body.append(line(frame, pts, "range" if sign > 0 else "refuse", 1.8))
        base, top = project(0, 0, 0), project(0, 0, sign * 2.0)
        body.append(segment(frame.x(base[0]), frame.y(base[1]), frame.x(top[0]), frame.y(top[1]), "ink-3", 1.0, "3 3"))
        body.append(dots(frame, [project(r, 0, 0)], "ink", 3.0))
        body.append(text(left + 140, 300, label[0], "middle", "ink-2", 10))
        body.append(text(left + 140, 314, label[1], "middle", "ink-2", 10))
        body.append(text(frame.x(top[0]) + 4, frame.y(top[1]) + 4, "+z" if sign > 0 else "−z", "start", "ink-3", 10))
    body.append(segment(320, 40, 320, 280, "ink-3", 1.0, "4 4"))
    return svg(640, 326, "A right-handed helix and its mirror image", "".join(body))


# --- 3.12: motion along a curve -----------------------------------------------------------------

STONE = ("2", "3")  # m, rad/s: the whirled stone of UNIFORM_CIRCLE


def stone_state(t_text):
    """The whirled stone's state at t, from physics.kinematics.curvilinear.circle: (r, v, a) as vectors."""
    from physics.kinematics.curvilinear import circle

    path = circle(metres(0, 0), decimal(STONE[0], METRE), decimal("0", DIMENSIONLESS),
                  decimal(STONE[1], DIMENSIONLESS) / SECOND)  # fmt: skip
    s = path.state(decimal(t_text, SECOND))
    return s.r, s.v, s.a


def stone_chords():
    """|Δv|/Δt for the whirled stone over shrinking times from the start: rows (Δt, |Δv|, |Δv|/Δt) as floats, the first
    a quarter turn (π/6 s); the limit is v²/R = 18 m/s²."""
    rows = []
    _, v0, _ = stone_state("0")
    for k in (1, 2, 4, 8, 64):
        dt = math.pi / 6 / k
        _, v1, _ = stone_state(repr(dt))
        dv = (v1 - v0).magnitude().value
        rows.append((dt, dv, dv / dt))
    return rows


def product_rule():
    """The product f g as the area of a rectangle, and its growth when f grows by Δf and g by Δg: the strips g Δf and
    f Δg, and the corner Δf Δg, which shrinks faster than either."""
    f, g, df, dg = 3.0, 2.0, 0.9, 0.6
    frame = Frame(60, 40, 330, 250, (0, 4.4), (0, 3.0))
    body = [title(40, 22, "f g grows by g Δf + f Δg + Δf Δg")]

    def rect(x0, x1, y0, y1, opacity):
        return (f'<rect x="{frame.x(x0):.1f}" y="{frame.y(y1):.1f}" width="{frame.x(x1) - frame.x(x0):.1f}" '
                f'height="{frame.y(y0) - frame.y(y1):.1f}" style="fill:{colour("range")};fill-opacity:{opacity};'
                f'stroke:{colour("ink-2")};stroke-width:1.2"/>')  # fmt: skip

    body.append(rect(0, f, 0, g, 0.10))
    body.append(rect(f, f + df, 0, g, 0.30))
    body.append(rect(0, f, g, g + dg, 0.30))
    body.append(rect(f, f + df, g, g + dg, 0.55))
    body.append(text(frame.x(f / 2), frame.y(g / 2), "f g", "middle", "ink", 13))
    body.append(text(frame.x(f + df / 2), frame.y(g / 2), "g Δf", "middle", "ink", 11))
    body.append(text(frame.x(f / 2), frame.y(g + dg / 2) + 4, "f Δg", "middle", "ink", 11))
    body.append(text(frame.x(f + df / 2), frame.y(g + dg / 2) + 4, "ΔfΔg", "middle", "ink", 9))
    body.append(text(frame.x(f / 2), frame.y(0) + 16, "f", "middle", "ink-2", 11))
    body.append(text(frame.x(f + df / 2), frame.y(0) + 16, "Δf", "middle", "ink-2", 11))
    body.append(text(frame.x(0) - 8, frame.y(g / 2), "g", "end", "ink-2", 11))
    body.append(text(frame.x(0) - 8, frame.y(g + dg / 2) + 4, "Δg", "end", "ink-2", 11))
    notes = ["Divided by the step h of time:", "the strips give g Δf/h → g f′", "and f Δg/h → f g′;",
             "the corner, Δf × (Δg/h),", "shrinks to 0 × g′ = 0."]  # fmt: skip
    for k, words in enumerate(notes):
        body.append(text(420, 80 + 18 * k, words, "start", "ink-2", 10))
    return svg(640, 320, "The product of two quantities as a rectangle, and the strips by which it grows", "".join(body))


def circle_velocity():
    """Left: the whirled stone at the start and a quarter turn later, with its two velocities. Right: the two velocities
    drawn from one tail, and their difference."""
    from book_figures.ch0_marks import arrow

    left = Frame(60, 52, 220, 220, (-2.8, 2.8), (-2.8, 2.8))
    body = [title(40, 22, "the stone, 2 m at 3 rad/s"),
            left.axes(ticks(-2, 2, 2), ticks(-2, 2, 2), "x, m", "y, m")]  # fmt: skip
    ring = [(2 * math.cos(k * math.pi / 60), 2 * math.sin(k * math.pi / 60)) for k in range(121)]
    body.append(line(left, ring, "ink-3", 1.2))
    scale = 0.12  # m drawn per m/s
    for t, ink in (("0", "range"), (repr(math.pi / 6), "refuse")):
        r, v, _ = stone_state(t)
        x, y = r[0].value, r[1].value
        body.append(dots(left, [(x, y)], "ink", 3.2))
        body.append(arrow(left.x(x), left.y(y), left.x(x + scale * v[0].value) - left.x(x),
                          left.y(y + scale * v[1].value) - left.y(y), ink, 2.2, 7))  # fmt: skip
    right = Frame(380, 52, 220, 220, (-7.5, 7.5), (-7.5, 7.5))
    body += [title(360, 22, "the two velocities from one tail"),
             right.axes(ticks(-6, 6, 6), ticks(-6, 6, 6), "vₓ, m/s", "m/s")]  # fmt: skip
    _, v0, _ = stone_state("0")
    _, v1, _ = stone_state(repr(math.pi / 6))
    ox, oy = right.x(0), right.y(0)
    for v, ink in ((v0, "range"), (v1, "refuse")):
        body.append(arrow(ox, oy, right.x(v[0].value) - ox, right.y(v[1].value) - oy, ink, 2.2, 7))
    body.append(arrow(right.x(v0[0].value), right.y(v0[1].value), right.x(v1[0].value) - right.x(v0[0].value),
                      right.y(v1[1].value) - right.y(v0[1].value), "truth", 2.0, 7))  # fmt: skip
    dv = (v1 - v0).magnitude().value
    body.append(text(right.x(-3.4), right.y(3.6), f"Δv, {number(dv, 3)} m/s", "end", "truth", 10))
    hodo = [(6 * math.cos(k * math.pi / 60), 6 * math.sin(k * math.pi / 60)) for k in range(121)]
    body.append(line(right, hodo, "ink-3", 1.0, "3 3"))
    body.append(key(60, 330, [("range", "v at 0 s, (0, 6) m/s"), ("refuse", "v a quarter turn later, (−6, 0) m/s"),
                              ("truth", "their difference Δv")], size=10))  # fmt: skip
    return svg(640, 390, "The whirled stone's velocity changes over a quarter turn though its speed does not",
               "".join(body))  # fmt: skip


def polar_components():
    """A body at two places on a spiral, with the unit vectors e_r and e_θ at each: they turn with the angle."""
    from book_figures.ch0_marks import arrow

    frame = Frame(60, 30, 300, 260, (-0.5, 4.2), (-0.5, 3.6))
    body = [frame.axes(ticks(0, 4, 1), ticks(0, 3, 1), "x", "y")]
    spiral = [((1 + 0.5 * th) * math.cos(th), (1 + 0.5 * th) * math.sin(th)) for th in [k * 1.4 / 80 for k in range(81)]]
    body.append(line(frame, spiral, "ink-3", 1.4))
    scale = 0.7
    for th, tag in ((0.35, "θ₁"), (1.2, "θ₂")):
        rr = 1 + 0.5 * th
        x, y = rr * math.cos(th), rr * math.sin(th)
        body.append(segment(frame.x(0), frame.y(0), frame.x(x), frame.y(y), "ink-3", 1.0, "3 3"))
        er = (math.cos(th), math.sin(th))
        et = (-math.sin(th), math.cos(th))
        for (ux, uy), ink in ((er, "range"), (et, "refuse")):
            body.append(arrow(frame.x(x), frame.y(y), frame.x(x + scale * ux) - frame.x(x),
                              frame.y(y + scale * uy) - frame.y(y), ink, 2.2, 7))  # fmt: skip
        body.append(dots(frame, [(x, y)], "ink", 3.0))
        body.append(text(frame.x(0.6 * math.cos(th / 2)) + 4, frame.y(0.6 * math.sin(th / 2)), tag, "start", "ink-2",
                         10))  # fmt: skip
    body.append(dots(frame, [(0, 0)], "ink", 3.0))
    body.append(text(frame.x(0) - 4, frame.y(0) + 14, "pole", "end", "ink-2", 10))
    body.append(key(400, 60, [("range", "e_r, away from the pole"), ("refuse", "e_θ, a quarter turn on")], size=10))
    body.append(text(400, 130, "Between the two places both turn", "start", "ink-2", 10))
    body.append(text(400, 146, "through θ₂ − θ₁; each keeps length one.", "start", "ink-2", 10))
    return svg(640, 330, "The polar unit vectors turn with the angle", "".join(body))


def cycloid_cusp():
    """A point on a wheel of radius 1 m rolling at 1 rad/s: its cycloid, with the unit tangent drawn before and after the
    cusp at 2π s, where the speed is zero and the tangent has no value."""
    from book_figures.ch0_marks import arrow

    frame = Frame(50, 30, 540, 190, (3.0, 9.6), (-0.2, 2.3))
    body = [frame.axes(ticks(4, 9, 1), ticks(0, 2, 1), "x, m", "y, m")]
    pts = [(p - math.sin(p), 1 - math.cos(p)) for p in [3.0 + k * 7.0 / 200 for k in range(201)]]
    body.append(line(frame, [q for q in pts if 3.0 <= q[0] <= 9.6], "ink-3", 1.6))
    for p in (4.6, 5.6, 6.0, 6.56, 6.96, 7.96):
        x, y = p - math.sin(p), 1 - math.cos(p)
        vx, vy = 1 - math.cos(p), math.sin(p)
        speed = math.hypot(vx, vy)
        body.append(arrow(frame.x(x), frame.y(y), 40 * vx / speed, -40 * vy / speed, "range", 2.0, 6))
        body.append(dots(frame, [(x, y)], "ink", 2.6))
    body.append(dots(frame, [(2 * math.pi, 0)], "refuse", 4.0, hollow=True))
    body.append(text(frame.x(2 * math.pi) + 40, frame.y(0.3), "the cusp at 2π s: speed 0, no unit tangent", "start",
                     "refuse", 10))  # fmt: skip
    return svg(640, 270, "At a cycloid's cusp the speed is zero and the unit tangent has no value", "".join(body))


def apex_radius_check(g="9.8"):
    """ρ at the 20 m/s 45° throw's apex, v_x²/g, and at its launch, v²/(g cos 45°): floats in metres."""
    vx = 20 * math.cos(math.pi / 4)
    gg = float(g)
    return vx * vx / gg, 400 / (gg * math.cos(math.pi / 4))


# --- 3.13: Huygens's theorems and evolutes -----------------------------------------------------


def theorem_v(radius="1"):
    """Huygens's Theorem V on numbers under g_R: the speed gained in a fall through a quarter of the diameter,
    √(2 g_R R/2), and the ratio of v²/R to g_R, each a quantity."""
    from mathematics.core.quantity import sqrt as qsqrt

    g = surface_pull()
    r = decimal(radius, METRE)
    v = qsqrt(2.0 * g * r * decimal("0.5", DIMENSIONLESS))
    return v, (v * v / r) / g


def theorem_v_figure():
    """Huygens's Theorem V: a fall from rest through a quarter of the diameter, beside the circle of radius 1 m taken
    round at the speed the fall gives, its normal acceleration drawn beside the pull g_R, equal."""
    v, _ = theorem_v()
    speed = v.value.value if hasattr(v.value, "value") else v.value
    g = surface_pull().value
    frame = Frame(60, 40, 520, 230, (-0.6, 4.6), (-1.25, 1.05))
    body = [title(40, 22, "a fall through R/2, and the circle of radius R at the speed it gives")]
    body.append(segment(frame.x(0), frame.y(0.5), frame.x(0), frame.y(0), "ink-3", 1.0, "3 3"))
    body.append(dots(frame, [(0, 0.5)], "ink", 3.2, hollow=True))
    body.append(dots(frame, [(0, 0)], "ink", 3.4))
    body.append(segment(frame.x(-0.35), frame.y(0.5), frame.x(-0.35), frame.y(0), "ink-2", 1.2))
    body.append(text(frame.x(-0.42), frame.y(0.25) + 4, "R/2 = 0.5 m", "end", "ink-2", 10))
    scale = 0.12  # m drawn per m/s
    body.append(arrow(frame.x(0), frame.y(0), 0, frame.y(-scale * speed) - frame.y(0), "range", 2.2, 7))
    body.append(text(frame.x(0.08), frame.y(-0.25), "v", "start", "range", 10))
    cx = 2.8
    ring = [(cx + math.cos(k * math.pi / 60), math.sin(k * math.pi / 60) - 0.1) for k in range(121)]
    body.append(line(frame, ring, "ink-3", 1.4))
    body.append(dots(frame, [(cx, -0.1)], "ink", 2.6))
    bx, by = cx + 1, -0.1
    body.append(dots(frame, [(bx, by)], "ink", 3.4))
    body.append(arrow(frame.x(bx), frame.y(by), 0, frame.y(by + scale * speed) - frame.y(by), "range", 2.2, 7))
    ascale = 0.06  # m drawn per m/s²
    body.append(arrow(frame.x(bx), frame.y(by), frame.x(bx - ascale * speed ** 2) - frame.x(bx), 0, "truth", 2.2, 7))
    body.append(text(frame.x(bx - 0.3), frame.y(by) - 8, "v²/R", "middle", "truth", 10))
    body.append(text(frame.x(bx) + 8, frame.y(by + scale * speed) + 4, "v", "start", "range", 10))
    body.append(arrow(frame.x(1.2), frame.y(0.75), 0, frame.y(0.75 - ascale * g) - frame.y(0.75), "refuse", 2.2, 7))
    body.append(text(frame.x(1.1), frame.y(0.5), "g_R", "end", "refuse", 10))
    body.append(text(frame.x(cx), frame.y(-0.1) + 16, "R = 1 m", "middle", "ink-2", 10))
    body.append(text(40, 290, f"v = {number(speed, 4)} m/s, drawn 0.12 m per m/s; v²/R = {number(speed ** 2, 4)} m/s² "
                              f"and g_R = {number(g, 4)} m/s², each drawn 0.06 m per m/s².", "start", "ink-2", 10))
    return svg(640, 305, "Huygens's fifth theorem: the speed of a fall through a quarter of the diameter gives a "
                         "normal acceleration equal to the pull", "".join(body))  # fmt: skip


def recession(t_text, speed="3.13", radius="1"):
    """How far a body let go along the tangent of a circle of radius R at speed v lies outside the circle after t:
    d = √(R² + v²t²) − R = x²/(R + √(R² + x²)), x = v t, with its bounds x²/(2R + x²/(2R)) ≤ d ≤ x²/(2R).
    Floats: (d, lower, upper, 2d/t²)."""
    r, v, t = float(radius), float(speed), float(t_text)
    x = v * t
    d = x * x / (r + math.sqrt(r * r + x * x))  # written without the cancellation of √(R² + x²) − R
    return d, x * x / (2 * r + x * x / (2 * r)), x * x / (2 * r), 2 * d / (t * t)


def huygens_recession():
    """A body let go from a circle runs along the tangent, and its distance outside the circle after 1, 2, 3 and 4 equal
    times grows nearly as 1 : 4 : 9 : 16, as a fall does."""
    frame = Frame(40, 40, 300, 280, (-1.15, -1.15 + 2.3 * 300 / 280), (-1.1, 1.2))  # one scale on both axes
    body = [title(40, 22, "let go at B, along the tangent")]
    ring = [(math.cos(k * math.pi / 90), math.sin(k * math.pi / 90)) for k in range(181)]
    body.append(line(frame, ring, "ink-3", 1.4))
    v, dt = 1.0, 0.25
    body.append(segment(frame.x(1), frame.y(-0.1), frame.x(1), frame.y(1.15), "ink-2", 1.2))
    for k in range(1, 5):
        y = v * dt * k
        rr = math.hypot(1, y)
        body.append(segment(frame.x(0), frame.y(0), frame.x(1), frame.y(y), "ink-3", 0.8, "3 3"))
        body.append(segment(frame.x(1 / rr), frame.y(y / rr), frame.x(1), frame.y(y), "refuse", 2.4))
        body.append(dots(frame, [(1, y)], "ink", 2.6))
    body.append(dots(frame, [(1, 0), (0, 0)], "ink", 3.0))
    body.append(text(frame.x(1) + 6, frame.y(0) + 4, "B", "start", "ink", 11))
    body.append(text(frame.x(0) - 6, frame.y(0) + 14, "centre", "end", "ink-2", 10))
    right = Frame(440, 60, 170, 220, (0.5, 4.5), (0, 0.5))
    body.append(title(420, 22, "distance outside the circle"))
    body.append(right.axes([(k, str(k)) for k in range(1, 5)], ticks(0, 0.5, 0.1, digits=1), "equal times", "radii"))
    outs = [(k, math.hypot(1, v * dt * k) - 1) for k in range(1, 5)]
    body.append(dots(right, outs, "refuse", 3.2))
    body.append(line(right, [(s / 10, (v * dt * s / 10) ** 2 / 2) for s in range(5, 41)], "truth", 1.4, "4 3"))
    body.append(text(400, 336, "dots: √(R² + v²t²) − R; dashed: v²t²/(2R)", "start", "ink-2", 10))
    return svg(640, 350, "A body let go from a circle recedes from it as the square of the time", "".join(body))


def huygens_theorems():
    """Theorems I to IV as graphs: ω²R at a period of 2 s against R (I), v²/R at 2 m/s against R (II), v²/R on a circle of
    1 m against v (III), and the period at a normal acceleration of 9.8 m/s² against R (IV)."""
    panels = (
        ("I: equal times, 2 s", (0, 2.2), (0, 22), lambda r: math.pi**2 * r, "R, m", "m/s²", ticks(0, 2, 1)),
        ("II: equal speeds, 2 m/s", (0.2, 2.2), (0, 22), lambda r: 4 / r, "R, m", "m/s²", ticks(1, 2, 1)),
        ("III: equal circles, 1 m", (0, 4.4), (0, 22), lambda v: v * v, "v, m/s", "m/s²", ticks(0, 4, 2)),
        ("IV: equal pulls, 9.8 m/s²", (0, 2.2), (0, 3.2), lambda r: 2 * math.pi * math.sqrt(r / 9.8), "R, m", "s",
         ticks(0, 2, 1)),
    )
    body = []
    for k, (words, xs, ys, f, xl, yl, xt) in enumerate(panels):
        left, top = 70 + (k % 2) * 300, 62 + (k // 2) * 205
        frame = Frame(left, top, 220, 120, xs, ys)
        body.append(title(left - 30, top - 28, words, size=11))
        body.append(frame.axes(xt, ticks(0, int(ys[1]) // 10 * 10 if ys[1] > 5 else 3, 10 if ys[1] > 5 else 1), xl, yl))
        pts = [(xs[0] + (xs[1] - xs[0]) * i / 80, f(xs[0] + (xs[1] - xs[0]) * i / 80)) for i in range(81)]
        body.append(line(frame, [p for p in pts if p[1] <= ys[1]], "range", 1.8))
    return svg(640, 440, "Huygens's first four centrifugal theorems as graphs", "".join(body))


def cycloid_centre(phi, radius=1.0):
    """The centre of curvature of the cycloid R(φ − sin φ, 1 − cos φ) at φ, R(φ + sin φ, cos φ − 1), and ρ = 4R|sin(φ/2)|.
    Floats."""
    return radius * (phi + math.sin(phi)), radius * (math.cos(phi) - 1), 4 * radius * abs(math.sin(phi / 2))


def cycloid_evolute():
    """The cycloid of a point on a wheel of radius 1 m, the normals from five of its points to their centres of curvature,
    and the locus of those centres: an equal cycloid, shifted π m along and 2 m down."""
    frame = Frame(40, 30, 560, 280, (-0.3, 2 * math.pi + 0.3), (-2.3, 2.3))
    body = [frame.axes(ticks(0, 6, 1), ticks(-2, 2, 1), "x, m", "y, m")]
    phis = [k * 2 * math.pi / 200 for k in range(201)]
    body.append(line(frame, [(p - math.sin(p), 1 - math.cos(p)) for p in phis], "range", 2.0))
    body.append(line(frame, [cycloid_centre(p)[:2] for p in phis], "refuse", 2.0))
    for p in (0.9, 1.8, math.pi, 4.2, 5.3):
        x, y = p - math.sin(p), 1 - math.cos(p)
        cx, cy, _ = cycloid_centre(p)
        body.append(segment(frame.x(x), frame.y(y), frame.x(cx), frame.y(cy), "ink-3", 1.1, "4 3"))
        body.append(dots(frame, [(x, y)], "range", 2.8))
        body.append(dots(frame, [(cx, cy)], "refuse", 2.8))
    body.append(key(70, 360, [("range", "the cycloid of a point on a rolling wheel of radius 1 m"),
                              ("refuse", "its centres of curvature: an equal cycloid, π m along and 2 m down"),
                              ("ink-3", "normals, each of length ρ = 4R |sin(φ/2)|", "dash")], size=10))  # fmt: skip
    return svg(640, 416, "The evolute of a cycloid is an equal cycloid", "".join(body))


def parabola_centre(x):
    """The centre of curvature of y = x²/2 at x: (−x³, 1 + 3x²/2). Floats."""
    return -(x**3), 1 + 1.5 * x * x


# --- 3.14: the Moon's fall ----------------------------------------------------------------------


def _feet_inches_lines(feet):
    """A length in Paris feet as (feet, inches, lines with their fraction)."""
    whole = int(feet)
    inches_total = (feet - whole) * 12
    inches = int(inches_total)
    return whole, inches, (inches_total - inches) * 12


def newton_moon():
    """Book III, Prop. IV replayed from Newton's own figures: the Earth's semi-diameter from 123 249 600 Paris feet, the
    Moon at 60 of them, 27 d 7 h 43 min; the versed sine of a minute's arc and ½ a t² with a = 4π²r/T², in Paris feet;
    the same with the Sun's share restored (Prop. III, Cor.); the fall in one second at the surface from Huygens's
    pendulum of 3 ft 8½ lines, π² L/2. Floats, and the period as a quantity."""
    from simulation.datasets.moon_test import PARIS_FOOT, newton_distance, newton_period, sun_augmentation

    r_ft = (newton_distance() / PARIS_FOOT).value
    period = newton_period()
    theta = 2 * math.pi * 60 / period.value
    versed = r_ft * (1 - math.cos(theta))
    accel = 4 * math.pi**2 * r_ft / period.value**2  # Paris feet per s²
    fall = 0.5 * accel * 60**2
    sun = sun_augmentation().value
    corrected = fall * sun
    surface_lines = math.pi**2 * (3 * 144 + 8.5) / 2
    return {
        "radius_ft": r_ft / 60,
        "distance_ft": r_ft,
        "period": period,
        "theta": theta,
        "versed": versed,
        "half_a_t2": fall,
        "accel_ft": accel,
        "sun": sun,
        "corrected": corrected,
        "corrected_fil": _feet_inches_lines(corrected),
        "printed": 15 + 1 / 12 + (1 + 4 / 9) / 144,
        "surface": surface_lines / 144,
        "surface_fil": _feet_inches_lines(surface_lines / 144),
        "foot_m": PARIS_FOOT.value,
    }


def moon_modern():
    """The Moon today (simulation/datasets/lunar_orbit.py): its centripetal acceleration 4π²a/T², the surface pull
    carried out by the inverse square, the same with the Moon's mass, the Earth's spin and figure and the Sun's tide put
    back, the omitted shares, and the exponent n of a law a ∝ r⁻ⁿ read from the two accelerations, the model error as
    its σ."""
    from simulation.datasets.lunar_orbit import (LUNAR_ORBIT, centripetal_from_orbit, corrected_pull,
                                                 corrected_terms, inverse_square_terms, quadrature,
                                                 surface_pull_scaled)  # fmt: skip

    measured_a = centripetal_from_orbit()
    distance = LUNAR_ORBIT["The Moon's mean distance, the semimajor axis of JPL's mean ellipse (DE405/LE405)"].value
    radius = LUNAR_ORBIT["Equatorial radius of the Earth a_E, zero tide"].value
    g = LUNAR_ORBIT["Mean equatorial gravity g_E, zero tide"].value
    month = LUNAR_ORBIT["The Moon's sidereal month, from the IERS mean longitude and the LLR precession"]
    bare = surface_pull_scaled(distance)
    fixed = corrected_pull(distance)
    shares = inverse_square_terms()
    bare_share = quadrature([s for _, s in shares]).value
    fixed_share = quadrature(corrected_terms()).value
    ratio_d = (distance / radius).value
    a = measured_a.value.value
    n_bare = math.log(g.value / a) / math.log(ratio_d)
    n_fixed = math.log(g.value * (fixed / bare).value / a) / math.log(ratio_d)
    return {
        "a": measured_a,
        "month_days": month.value.value / 86400,
        "distance": distance,
        "ratio_d": ratio_d,
        "bare": bare,
        "fixed": fixed,
        "shares": [(name, s.value) for name, s in shares],
        "bare_share": bare_share,
        "fixed_share": fixed_share,
        "bare_sep": (bare.value - a) / (bare.value * bare_share),
        "fixed_sep": (fixed.value - a) / (fixed.value * fixed_share),
        "n_bare": n_bare,
        "n_bare_sigma": bare_share / math.log(ratio_d),
        "n_fixed": n_fixed,
        "n_fixed_sigma": fixed_share / math.log(ratio_d),
    }


def moon_fall():
    """Left: the Moon's arc and its fall below the tangent, the fall magnified. Right: acceleration toward the Earth's
    centre against distance from it on logarithmic axes: the surface pull at one Earth radius, the Moon's 4π²a/T² at 60.27,
    and the inverse square through the first."""
    m = moon_modern()
    body = [title(30, 22, "the Moon's fall below its tangent (magnified)")]
    frame = Frame(40, 50, 250, 230, (-0.2, 1.25), (-0.1, 1.3))
    ring = [(math.cos(k * math.pi / 180), math.sin(k * math.pi / 180)) for k in range(0, 91)]
    body.append(line(frame, ring, "ink-3", 1.2))
    th = 0.5
    body.append(segment(frame.x(1), frame.y(0), frame.x(1), frame.y(math.tan(th)), "ink-2", 1.4))
    body.append(segment(frame.x(math.cos(th)), frame.y(math.sin(th)), frame.x(1), frame.y(math.tan(th)), "refuse", 2.2))
    body.append(segment(frame.x(0), frame.y(0), frame.x(1), frame.y(math.tan(th)), "ink-3", 0.8, "3 3"))
    body.append(dots(frame, [(1, 0), (math.cos(th), math.sin(th)), (0, 0)], "ink", 3.0))
    body.append(text(frame.x(1) + 6, frame.y(0) + 4, "Moon", "start", "ink", 10))
    body.append(text(frame.x(1) + 6, frame.y(math.tan(th)), "along the", "start", "ink-2", 10))
    body.append(text(frame.x(1) + 6, frame.y(math.tan(th)) + 12, "tangent", "start", "ink-2", 10))
    body.append(text(frame.x(0.9), frame.y(0.62), "fall", "end", "refuse", 10))
    body.append(text(frame.x(0) + 6, frame.y(0) + 14, "Earth", "start", "ink-2", 10))
    right = Frame(400, 50, 210, 230, (0.8, 100), (1e-3, 20), xlog=True, ylog=True)
    body.append(title(370, 22, "acceleration against distance"))
    body.append(right.axes([(1, "1"), (10, "10"), (60.27, "60")],
                           [(1e-3, "10⁻³"), (1e-2, "10⁻²"), (1e-1, "10⁻¹"), (1, "1"), (10, "10")],
                           "distance, Earth radii", "m/s²"))  # fmt: skip
    g = 9.7803278
    xs = [0.8 * 1.05**k for k in range(100) if 0.8 * 1.05**k <= 100]
    body.append(line(right, [(x, g / x**2) for x in xs if g / x**2 >= 1e-3], "truth", 1.4, "4 3"))
    body.append(dots(right, [(1, g)], "ink", 3.2))
    body.append(dots(right, [(m["ratio_d"], m["a"].value.value)], "range", 3.6))
    body.append(text(right.x(1) + 6, right.y(g) - 6, "g_E at the equator", "start", "ink-2", 10))
    body.append(text(right.x(m["ratio_d"]) - 6, right.y(m["a"].value.value) - 10, "the Moon, 4π²a/T²", "end", "range",
                     10))  # fmt: skip
    body.append(text(380, 338, "dashed: g_E (a_E/r)², the inverse square", "start", "ink-2", 10))
    return svg(640, 350, "The Moon's fall below its tangent and the inverse square", "".join(body))


# --- the chapter's problems ---------------------------------------------------------------------


def answers():
    """Every numerical answer of Chapter 3's problems, worked as the book is built."""
    g = 9.8
    gr = surface_pull().value
    t_table = math.sqrt(2 * 0.8 / gr)
    rho_apex, rho_launch = apex_radius_check()
    n = ybc_numbers()
    m = moon_modern()
    t_toss = 2 * 4.91 / gr
    tower_t = math.sqrt(2 * 50 / gr)
    return {
        "scaled_north": (2.95 * 1.95, 3.05 * 2.05),
        "table_time": t_table,
        "table_x": 2 * t_table,
        "turn_distance_km": 0.1 * 6.371e6 / 1000,
        "range_30": 400 * math.sin(math.radians(60)) / g,
        "backward_shore": 30 - 12,
        "ship_speed": 10.0 / 2.0,
        "florence": 7.292115e-5 * 6.371e6 * math.cos(math.radians(43.77)),
        "florence_tower_bound": 7.292115e-5 * 50 * math.cos(math.radians(43.77)) * tower_t,
        "braking_gap": 0.5 * 1.0 * t_toss**2,
        "ybc_diagonal": n["diagonal_float"],
        "taxicab_perimeter": 8 * 3,
        "stone_a": 18.0,
        "rho_launch": rho_launch,
        "rho_apex": rho_apex,
        "chain_share_10": 0.1**2 / 12,
        "moon_minute": 0.5 * m["a"].value.value * 60**2,
    }


# --- Chapter 3 of the rewrite, "The heavens before the telescope" (tools/book_figures/part1_sky.py) ---

from book_figures.part1_sky import (  # noqa: E402,F401
    chord_figure,
    copernicus_loop,
    oppositions_orbit,
    ptolemy_error,
    ptolemy_model,
    ptolemy_path,
    retrograde_loop,
    transversals,
)
