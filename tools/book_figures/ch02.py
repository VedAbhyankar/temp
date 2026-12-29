"""Chapter 2's figures, "Falling": Galileo's distances on folio 107v with the law of squares
fitted, the odd numbers under a straight speed line, forward Euler's steps beside the
calculator, its first-order error, and the landing's proven window at each step size.

Each function returns one SVG element as text, for {{svg:ch02.NAME}}. Every motion is the
engine's (Particle1D.step, closed_form, a preset's scene run); every datum is copied from
the source named beside it.
"""

import functools
import math

from book_figures.ch0_marks import (
    Frame,
    band,
    bar,
    clipped,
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
from physics.kinematics import line_closed_form as closed_form
from physics.kinematics.line_particle import Particle1D
from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)
from simulation.observables import readings
from simulation.epistemic.data import Source, compare, scatter_estimated
from simulation.presets import find_preset, load
from simulation.mechanics.uniform_field import surface_pull, uniform_field_model_error

# The pull of the Earth at its mean radius, G M / R², from the planet record (A5.27): the
# acceleration of every fall in the chapter, constant over a drop to within the model error
# 2 g_R h / R of a uniform field (simulation/mechanics/uniform_field.py).
G_R = surface_pull("earth")

# --- folio 107v -----------------------------------------------------------------------------

FOLIO = Source(
    "Galileo Galilei, Ms. Gal. 72, Biblioteca Nazionale Centrale, Florence, folio 107v, "
    "in the electronic representation of the Biblioteca Nazionale Centrale, the Istituto e "
    "Museo di Storia della Scienza and the Max Planck Institute for the History of Science",
    where="folio 107v, text block C01 (the table) and C02 to C08 (the calculations)",
    url="https://www.mpiwg-berlin.mpg.de/Galileo_Prototype/HTML/F107_V/F107_V.HTM",
)
# The third column of the table, in punti, as the electronic edition transcribes it; Drake
# reads the first entry as 33 (docs/project/sources/TO_READ.md).
DISTANCES = ("32", "130", "298", "526", "824", "1192", "1620", "2104")
TIMES = range(1, 9)


def readings_107v(first="33"):
    """The eight distances, the first read as `first`."""
    return (first,) + DISTANCES[1:]


def fit_107v(first="33", power=2):
    """The scale k of d = k n^power fitted to folio 107v in logarithms, as the engine reads
    a table's scatter (scatter_estimated): ln k is the mean of ln d - power ln n."""
    values = readings_107v(first)
    return math.exp(sum(math.log(float(d)) - power * math.log(n) for d, n in zip(values, TIMES)) / 8)


def measured_107v(first="33"):
    """The distances as Measurements, each sigma estimated from the table's scatter about
    the law of squares (A0.40, DATA.md rule 3): it measures the scatter, and cannot test
    the law it was read about."""
    k = fit_107v(first)
    predictions = [decimal(repr(k * n * n), DIMENSIONLESS) for n in TIMES]
    labels = [f"distance in time {n}" for n in TIMES]
    return scatter_estimated(labels, readings_107v(first), DIMENSIONLESS, "d = k n^2",
                             predictions, 1, FOLIO)  # fmt: skip


def exponent_107v(first="33"):
    """The power b of d = c n^b fitted in logarithms, and its standard uncertainty from the
    scatter about that line (six degrees of freedom)."""
    xs = [math.log(n) for n in TIMES]
    ys = [math.log(float(d)) for d in readings_107v(first)]
    mx, my = sum(xs) / 8, sum(ys) / 8
    sxx = sum((x - mx) ** 2 for x in xs)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    residual = sum((y - my - b * (x - mx)) ** 2 for x, y in zip(xs, ys))
    return b, math.sqrt(residual / 6 / sxx)


def verdicts_107v(first="33"):
    """For each reading: (n, distance, law of squares, its verdict, its separation in sigma,
    uniform speed, its verdict, its separation), from simulation.data.compare."""
    rows = []
    k, c = fit_107v(first), fit_107v(first, 1)
    for n, m in zip(TIMES, measured_107v(first)):
        squares = compare("law of squares", decimal(repr(k * n * n), DIMENSIONLESS), m)
        uniform = compare("uniform speed", decimal(repr(c * n), DIMENSIONLESS), m)
        rows.append((n, m.value.value, k * n * n, squares.verdict, squares.separation,
                     c * n, uniform.verdict, uniform.separation))  # fmt: skip
    return rows


def folio_107v():
    """Left: the eight distances against the time, the law of squares and the uniform speed
    fitted. Right: each distance less the law of squares, with the sigma of the scatter."""
    k, c = fit_107v("33"), fit_107v("33", 1)
    left = Frame(58, 34, 250, 220, (0, 8.5), (0, 2300))
    body = [title(58, 18, "distance against time, punti"),
            left.axes(ticks(0, 8, 1), ticks(0, 2000, 500), "time, Galileo's units", "")]  # fmt: skip
    curve = [(t / 10, k * (t / 10) ** 2) for t in range(0, 86)]
    body.append(line(left, curve, "truth", 1.8))
    body.append(line(left, [(0, 0), (8.5, c * 8.5)], "ink-3", 1.4, "5 4"))
    body.append(dots(left, [(n, float(d)) for n, d in zip(TIMES, readings_107v("33"))], "range", 3.6))
    body.append(key(70, 54, [("truth", f"law of squares, {k:.2f} n²"),
                             ("ink-3", f"uniform speed, {c:.0f} n", "dash"),
                             ("range", "folio 107v", "dot")]))  # fmt: skip
    right = Frame(400, 34, 230, 220, (0.5, 8.5), (-30, 30))
    body.append(title(400, 18, "distance less k n², punti"))
    body.append(right.axes(ticks(1, 8, 1), ticks(-30, 30, 10), "time, Galileo's units", ""))
    body.append(segment(right.x(0.5), right.y(0), right.x(8.5), right.y(0), "truth", 1.4))
    for n, m in zip(TIMES, measured_107v("33")):
        resid = m.value.value - k * n * n
        body.append(bar(right, n, resid - m.sigma.value, resid + m.sigma.value, "range", 1.3, 3))
        body.append(dots(right, [(n, resid)], "range", 3.4))
    k32 = fit_107v("32")
    rings = [(n, float(d) - k32 * n * n) for n, d in zip(TIMES, readings_107v("32"))]
    body.append(dots(right, rings, "refuse", 3.2, hollow=True))
    body.append(key(412, 54, [("range", "first read 33, ± σ", "dot"),
                              ("refuse", "first read 32", "dot")], size=10))  # fmt: skip
    return svg(650, 300, "Galileo's distances on folio 107v against the law of squares", "".join(body))


# --- the odd numbers under the speed line -------------------------------------------------------


def odd_numbers():
    """Speed against time for a body let go from rest, the area under it cut into equal
    times: the calculator's distances in each, in the ratio 1 : 3 : 5 : 7."""
    g = G_R
    zero_x, zero_v = 0.0 * METRE, 0.0 * METRE_PER_SECOND
    frame = Frame(58, 30, 420, 230, (0, 4.3), (0, 42))
    body = [frame.axes(ticks(0, 4, 1), ticks(0, 40, 10), "time, s", "speed, m/s")]
    for n in range(1, 5):
        t0, t1 = decimal(str(n - 1), SECOND), decimal(str(n), SECOND)
        fallen = closed_form.position_at(zero_x, zero_v, g, t1) - closed_form.position_at(zero_x, zero_v, g, t0)
        v0, v1 = closed_form.velocity_at(zero_v, g, t0).value, closed_form.velocity_at(zero_v, g, t1).value
        points = f"{frame.x(n - 1):.1f},{frame.y(0):.1f} {frame.x(n):.1f},{frame.y(0):.1f} " \
                 f"{frame.x(n):.1f},{frame.y(v1):.1f} {frame.x(n - 1):.1f},{frame.y(v0):.1f}"  # fmt: skip
        body.append(f'<polygon points="{points}" style="fill:var(--range, #1d5fc8);'
                    f'fill-opacity:{0.08 + 0.05 * n:.2f};stroke:var(--range, #1d5fc8);stroke-width:0.8"/>')
        # the two lines of the label stand on the axis when the speed line clears their top at the text's
        # left end (a strip's height there is g (n - 1/2 - half the text) seconds); else above the strip's top corner
        half = 0.64 * 11 * len(f"{number(fallen.value, 4)} m") / 2 / (frame.x(1) - frame.x(0))
        inside = frame.y(0) - frame.y(v0 + (v1 - v0) * (0.5 - half)) > 36
        lines = (f"{number(fallen.value, 4)} m", f"{2 * n - 1} × {number(G_R.value / 2, 4)}")
        if inside:
            body.append(text(frame.x(n - 0.5), frame.y(0) - 22, lines[0], "middle", "ink", 11))
            body.append(text(frame.x(n - 0.5), frame.y(0) - 8, lines[1], "middle", "ink-2", 10))
        else:
            body.append(text(frame.x(n) - 4, frame.y(v1) - 22, lines[0], "end", "ink", 11))
            body.append(text(frame.x(n) - 4, frame.y(v1) - 8, lines[1], "end", "ink-2", 10))
    body.append(line(frame, [(0, 0), (4.3, G_R.value * 4.3)], "truth", 2.0))
    body.append(text(frame.x(4.3) + 6, frame.y(G_R.value * 4.3) + 4, "v = g t", "start", "truth", 11))
    return svg(540, 300, "Distances fallen in successive seconds, as areas under the speed line", "".join(body))


# --- forward Euler beside the calculator ----------------------------------------------------------


def _drop(dt_text, steps, height="20", pull=None):
    """A body let go from rest at `height`, stepped by forward Euler: (t, x, radius, the
    calculator's x) at the start and after each step."""
    g = -G_R if pull is None else decimal(pull, METRE_PER_SECOND_SQUARED)
    x0, v0, dt = decimal(height, METRE), 0.0 * METRE_PER_SECOND, decimal(dt_text, SECOND)
    ball = Particle1D(x0, v0, g)
    rows = [(0.0, x0.value, 0.0, x0.value)]
    for n in range(1, steps + 1):
        ball.step(dt)
        rows.append((n * dt.value, ball.x.value, ball.x.radius,
                     closed_form.position_at(x0, v0, g, n * dt).value))  # fmt: skip
    return rows


def euler_steps():
    """The ball dropped from 20 m, stepped every 0.25 s: Euler's place at each step with its
    declared range, beside the calculator's parabola."""
    rows = _drop("0.25", 9)
    frame = Frame(58, 26, 430, 240, (0, 2.35), (-6, 21))
    body = [frame.axes(ticks(0, 2.25, 0.25, digits=2), ticks(-5, 20, 5), "time, s", "height, m")]
    body.append(shade(frame, 0, 2.35, -6, 0, "ink-3", 0.06))
    g = -G_R
    curve = [(t / 100, closed_form.position_at(decimal("20", METRE), 0.0 * METRE_PER_SECOND, g,
                                               decimal(str(t / 100), SECOND)).value) for t in range(0, 236)]  # fmt: skip
    marks = [line(frame, curve, "truth", 1.8)]
    stairs = []
    for (t0, x0, _, _), (t1, x1, _, _) in zip(rows, rows[1:]):
        stairs += [(t0, x0), (t1, x1)]
    marks.append(line(frame, stairs, "range", 1.2, "3 3"))
    for t, x, r, _ in rows[1:]:
        marks.append(bar(frame, t, x - r, x + r, "range", 1.4, 3))
    marks.append(dots(frame, [(t, x) for t, x, _, _ in rows], "range", 3.2))
    body.append(clipped(frame, "ch02-euler-steps", "".join(marks)))
    t8, x8, r8, c8 = rows[8]
    body.append(text(frame.x(t8) + 8, frame.y(x8) - 6, f"{number(x8, 4)} ± {number(r8, 4)} m", "start", "range", 10))
    body.append(text(frame.x(t8) - 8, frame.y(c8) + 14, f"{number(c8, 3)} m", "end", "truth", 10))
    body.append(key(262, 48, [("truth", f"the calculator, 20 − {number(G_R.value / 2, 4)} t² m"),
                              ("range", "Euler, dt = 0.25 s, ± its declared error", "dot")]))  # fmt: skip
    return svg(580, 306, "A dropped ball stepped by forward Euler beside the calculator", "".join(body))


# --- first order ---------------------------------------------------------------------------------

STEPS_10 = ("0.1", "0.05", "0.02", "0.01", "0.005", "0.002", "0.001")


def car_errors():
    """The car from rest under 2 m/s², stepped to 10 s at each step size: (dt, Euler's place
    less the calculator's, the declared radius), the CAR_FROM_REST scene's arithmetic."""
    a = decimal("2", METRE_PER_SECOND_SQUARED)
    rows = []
    for text_dt in STEPS_10:
        dt = decimal(text_dt, SECOND)
        car = Particle1D(0.0 * METRE, 0.0 * METRE_PER_SECOND, a)
        count = round(10 / dt.value)
        for _ in range(count):
            car.step(dt)
        exact = closed_form.position_at(0.0 * METRE, 0.0 * METRE_PER_SECOND, a, count * dt)
        rows.append((dt.value, (car.x - exact).value, car.x.radius))
    return rows


def first_order():
    """|Euler's error| at 10 s against the step size on logarithmic scales: a line of slope
    one, the declared radius on it."""
    rows = car_errors()
    frame = Frame(70, 26, 400, 230, (5e-4, 0.2), (5e-3, 2.0), xlog=True, ylog=True)
    xt = [(1e-3, "0.001"), (1e-2, "0.01"), (1e-1, "0.1")]
    yt = [(1e-2, "0.01"), (1e-1, "0.1"), (1.0, "1")]
    body = [frame.axes(xt, yt, "step size dt, s", "error at 10 s, m")]
    body.append(line(frame, [(5e-4, 10 * 5e-4), (0.2, 10 * 0.2)], "truth", 1.4, "5 4"))
    body.append(dots(frame, [(dt, r) for dt, _, r in rows], "range", 6.0, hollow=True))
    body.append(dots(frame, [(dt, abs(e)) for dt, e, _ in rows], "range", 3.0))
    for dt, e, _ in rows[::3]:
        body.append(text(frame.x(dt) + 9, frame.y(abs(e)) + 14, f"{number(e, 3)} m", "start", "ink-2", 10))
    body.append(key(84, 46, [("range", "|Euler − calculator|", "dot"),
                             ("truth", "½ a t dt = 10 dt m", "dash")]))  # fmt: skip
    body.append(text(84, 46 + 2 * 17, "ring: the declared radius", ink="ink-2", size=11))
    return svg(500, 296, "Forward Euler's error at 10 s in proportion to the step size", "".join(body))


# --- the landing's window ---------------------------------------------------------------------

STEPS_DROP = ("0.25", "0.1", "0.05", "0.025", "0.0125", "0.001")


@functools.lru_cache(maxsize=None)
def landing_rows():
    """BALL_DROP run at each step size: (dt, noticed, window's start, window's end,
    the calculator's moment, validated)."""
    rows = []
    for text_dt in STEPS_DROP:
        scene = load(find_preset("BALL_DROP"))
        scene.set_step_size(decimal(text_dt, SECOND))
        scene.run()
        event = readings.event_rows(scene)[0]
        w = event["window"]
        rows.append((float(text_dt), event["noticed"]["value"], w["value"] - w["radius"],
                     w["value"] + w["radius"], event["calculator"]["value"], event["validated"]))  # fmt: skip
    return tuple(rows)


def landing_windows():
    """For each step size, the moment the landing is noticed and the window proven for it,
    beside the calculator's 2.0203 s and the late bound t* = (dt + √(dt² + 8h/g))/2."""
    rows = landing_rows()
    frame = Frame(100, 26, 400, 220, (1.95, 2.55), (-0.5, len(rows) - 0.5))
    body = [frame.axes(ticks(2.0, 2.5, 0.1, digits=1), [], "time, s", "")]
    exact = rows[0][4]
    body.append(segment(frame.x(exact), frame.top, frame.x(exact), frame.top + frame.height, "truth", 1.6))
    for i, (dt, noticed, start, end, _, ok) in enumerate(rows):
        y = len(rows) - 1 - i
        body.append(shade(frame, start, end, y - 0.28, y + 0.28, "range", 0.22))
        body.append(dots(frame, [(noticed, y)], "range", 3.4))
        star = (dt + math.sqrt(dt * dt + 8 * 20 / G_R.value)) / 2
        body.append(segment(frame.x(star), frame.y(y - 0.32), frame.x(star), frame.y(y + 0.32), "refuse", 1.6))
        body.append(text(frame.left - 8, frame.y(y) + 4, f"dt = {dt:g} s", "end", "ink-2", 10))
    body.append(text(frame.x(exact) + 5, frame.top + 12, f"{number(exact, 5)} s", "start", "truth", 10))
    body.append(key(340, 150, [("range", "noticed", "dot"), ("range", "proven window", "band"),
                               ("refuse", "t*, the end of Euler's fall")]))  # fmt: skip
    return svg(600, 290, "The dropped ball's landing window at six step sizes", "".join(body))


# --- the numbers the chapter's text quotes ------------------------------------------------------


def g_model_error(height="20"):
    """2 g_R h / R over a drop from `height` metres: the uniform field's first omitted term."""
    return uniform_field_model_error(decimal(height, METRE), "earth")


def kater_pull():
    """g at London from Kater's seconds pendulum of 1818, g = π² L for a period of 2 s, with
    the standard uncertainty of the mean of his twelve runs: (g, σ), in m/s²."""
    from mathematics.special.angles import PI
    from simulation.datasets.seconds_pendulum import KATER

    length = KATER["Kater's seconds pendulum, London, Shuckburgh's scale"]
    return PI * PI * length.value / (1.0 * SECOND * SECOND), PI * PI * length.sigma / (1.0 * SECOND * SECOND)


def euler_lag(dt_text, height="20"):
    """Euler's place less the calculator's after the steps of a drop at step dt that end before
    the ball would land, with the declared radius: (t, Euler − calculator, radius)."""
    rows = _drop(dt_text, int(1.9 / float(dt_text)), height)
    t, x, r, c = rows[-1]
    return t, x - c, r


def thrown_root():
    """A ball thrown up at 20 m/s under the Earth's pull, 1 μm above the hand: the school formula's
    first root in binary64, the root to fifty digits, and the calculator's range."""
    from decimal import Decimal, getcontext

    getcontext().prec = 60
    g = G_R.value
    p, q, r = -0.5 * g, 20.0, -1e-6
    school = (-q + math.sqrt(q * q - 4 * p * r)) / (2 * p)
    P, Q, R = Decimal(p), Decimal(q), Decimal(r)
    exact = (-Q + (Q * Q - 4 * P * R).sqrt()) / (2 * P)
    times = closed_form.times_at_position(0.0 * METRE, decimal("20", METRE_PER_SECOND), -G_R,
                                          decimal("1e-6", METRE))  # fmt: skip
    return school, exact, times


def earth_gm():
    """The Earth's G M from the planet record (A5.27), TT-compatible."""
    from physics.gravitation.units import PLANETS

    return PLANETS["earth"][0]


def t_star(dt, height=20.0):
    """When Euler's height from `height` under g_R reaches zero: (dt + √(dt² + 8h/g))/2."""
    return (dt + math.sqrt(dt * dt + 8 * height / G_R.value)) / 2


def landing(dt_text):
    """The row of landing_rows() for one step size: (dt, noticed, start, end, calculator, validated)."""
    return next(row for row in landing_rows() if row[0] == float(dt_text))


# --- Galileo's apparatus, to the dimensions of the Third Day ------------------------------------
#
# Crew and de Salvio's translation (1914), pp. 178-179: a board "about 12 cubits long, half a
# cubit wide, and three finger-breadths thick", a channel "a little more than one finger in
# breadth", one end raised "some one or two cubits". A cubit (braccio) is drawn as one unit and a
# finger-breadth as a twenty-fourth of it, the ratio the drawing assumes for the section's inset.


def plane_apparatus():
    """The inclined plane at one and two cubits' rise, drawn to scale in cubits, with dimension
    lines, the board's section as an inset, and the water clock at the upper end."""
    from book_figures.ch0_marks import arrow

    unit = 38.0  # pixels per cubit
    x0, y0 = 40.0, 230.0  # the lower end of the board
    length = 12.0
    parts = []
    for rise, dash in ((1.0, None), (2.0, "5 4")):
        run = math.sqrt(length * length - rise * rise)
        x1, y1 = x0 + run * unit, y0 - rise * unit
        parts.append(segment(x0, y0, x1, y1, "ink", 3.0 if dash is None else 1.6, dash))
        parts.append(segment(x1, y1, x1, y0, "ink-3", 1.0, "2 3"))
        # the label stands 10 px right of the upright, above the board's end for the higher rise, below it for the lower
        parts.append(text(x1 + 10, y1 + (4 if rise > 1 else 16), f"{rise:g} cubit{'s' if rise > 1 else ''}", "start", "ink-2", 10))
    run = math.sqrt(length * length - 1.0)
    parts.append(segment(x0, y0, x0 + run * unit + 30, y0, "ink-3", 1.2))  # the floor
    # the ball near the top of the solid board
    s = 0.9
    bx, by = x0 + s * run * unit, y0 - s * unit - 6
    parts.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="5" style="fill:var(--ink-2);stroke:var(--ink)"/>')
    parts.append(text(bx, by - 12, "bronze ball", "middle", "ink-2", 10))
    # the length's dimension line, parallel to the solid board, offset below it
    off = 56.0  # clear of the floor under the whole board, so that no line crosses the dimension line
    angle = math.asin(1.0 / length)
    nx, ny = math.sin(angle) * off, math.cos(angle) * off
    ax, ay, cx, cy = x0 + nx, y0 + ny, x0 + run * unit + nx, y0 - unit + ny
    parts.append(segment(x0, y0, ax, ay, "ink-3", 0.8, "2 3"))  # the extension line of the board's lower end
    parts.append(arrow((ax + cx) / 2, (ay + cy) / 2, (ax - cx) / 2, (ay - cy) / 2, "ink-2", 1.0, 5))
    parts.append(arrow((ax + cx) / 2, (ay + cy) / 2, (cx - ax) / 2, (cy - ay) / 2, "ink-2", 1.0, 5))
    parts.append(text((ax + cx) / 2, (ay + cy) / 2 + 16, "12 cubits", "middle", "ink-2", 10))
    # the water clock above the upper end
    ux = x0 + run * unit - 30
    parts.append(f'<rect x="{ux - 28:.1f}" y="40" width="44" height="40" style="fill:none;stroke:var(--ink-2)"/>')
    parts.append(text(ux - 6, 34, "vessel of water", "middle", "ink-2", 10))
    parts.append(segment(ux - 6, 80, ux - 6, 112, "ink-2", 1.4))
    parts.append(text(ux - 12, 100, "thin pipe", "end", "ink-2", 10))
    parts.append(f'<path d="M {ux - 18:.1f} 114 L {ux + 6:.1f} 114 L {ux + 2:.1f} 128 L {ux - 14:.1f} 128 Z" style="fill:none;stroke:var(--ink-2)"/>')
    parts.append(segment(ux - 40, 136, ux + 28, 136, "ink-2", 1.2))
    parts.append(segment(ux - 6, 128, ux - 6, 136, "ink-2", 1.2))
    parts.append(text(ux - 44, 134, "cup on a balance", "end", "ink-2", 10))
    # the section, as an inset
    sx, sy, cub = 110.0, 52.0, 200.0  # an inset of half a cubit drawn 100 px wide
    w, h = 0.5 * cub, 3.0 / 24.0 * cub
    groove = 1.2 / 24.0 * cub
    parts.append(f'<rect x="{sx:.1f}" y="{sy:.1f}" width="{w:.1f}" height="{h:.1f}" style="fill:none;stroke:var(--ink)"/>')
    parts.append(f'<rect x="{sx + w - groove:.1f}" y="{sy:.1f}" width="{groove:.1f}" height="{groove:.1f}" style="fill:var(--range);fill-opacity:0.35;stroke:var(--range)"/>')
    parts.append(text(sx, sy - 8, "section, enlarged", "start", "ink-2", 10))
    parts.append(text(sx + w / 2, sy + h + 14, "½ cubit", "middle", "ink-2", 10))
    parts.append(text(sx - 6, sy + h / 2 + 4, "3 fingers", "end", "ink-2", 10))
    parts.append(text(sx + w + 6, sy + groove / 2 + 4, "channel, a finger and more", "start", "range", 10))
    parts.append(text(sx + w / 2, sy + h + 28, "(not to the scale of the board)", "middle", "ink-3", 9))
    return svg(560, 312, "Galileo's inclined plane and water clock, to scale", "".join(parts))


# --- Sections 2.1 to 2.7: the folio's ranges, the average and the instant, the derivative,
# --- the mean value inequality, the area under the speed line, the mean speed ------------------
#
# Exact arithmetic is done in Fraction where the text quotes a number that rests on no measured
# figure (the folio's ranges from its least count, Zeno's sums, the bisection); the fall's numbers
# carry the range of g_R through the Quantity arithmetic of mathematics/core/quantity.py.

from fractions import Fraction  # noqa: E402

HALF_PUNTO = Fraction(1, 2)  # half the least count of a rule divided into punti (Drake 1990, 10)


def folio_ranges(first="33"):
    """Each distance of folio 107v as the range [d - 1/2, d + 1/2] punti that a reading to the
    nearest punto allows (Chapter 1, the reading lemma), and its ratio to the first distance as the
    quotient of two positive ranges: (n, d, low, high, ratio's low, ratio's high)."""
    values = [Fraction(d) for d in readings_107v(first)]
    d1 = values[0]
    return [(n, d, d - HALF_PUNTO, d + HALF_PUNTO,
             (d - HALF_PUNTO) / (d1 + HALF_PUNTO), (d + HALF_PUNTO) / (d1 - HALF_PUNTO))
            for n, d in zip(TIMES, values)]  # fmt: skip


def average_speeds(first="33"):
    """The distance covered in each unit of time, d_n - d_(n-1) with d_0 = 0 exact: the average
    speed over that unit in punti per unit, (n, speed, half-width of its range). The half-width is
    1/2 for the first (one reading) and 1 for the rest (two readings)."""
    values = [Fraction(0)] + [Fraction(d) for d in readings_107v(first)]
    return [(n, values[n] - values[n - 1], HALF_PUNTO if n == 1 else 2 * HALF_PUNTO) for n in TIMES]


def speed_increments(first="33"):
    """The gain of the average speed from one unit to the next, d_(n+1) - 2 d_n + d_(n-1), for
    n = 1 to 7: (n, gain, half-width 2 punti per unit, from three readings of half-width 1/2,
    1/2 times 2, 1/2)."""
    speeds = [s for _, s, _ in average_speeds(first)]
    return [(n, speeds[n] - speeds[n - 1], 2) for n in range(1, 8)]


def folio_chords():
    """The eight distances against the time, with the chord over each unit of time and its slope,
    the average speed over that unit, written beside it."""
    values = [0] + [int(d) for d in readings_107v("33")]
    frame = Frame(64, 30, 440, 250, (0, 8.4), (0, 2250))
    body = [frame.axes(ticks(0, 8, 1), ticks(0, 2000, 500), "time, Galileo's units", "distance, punti")]
    body.append(line(frame, [(0, 0), (8, values[8])], "ink-3", 1.2, "5 4"))
    body.append(line(frame, [(n, values[n]) for n in range(9)], "range", 1.6))
    body.append(dots(frame, [(n, values[n]) for n in range(1, 9)], "range", 3.4))
    body.append(dots(frame, [(0, 0)], "ink-2", 3.0, hollow=True))
    for n in range(1, 9):
        slope = values[n] - values[n - 1]
        mx, my = n - 0.5, (values[n] + values[n - 1]) / 2
        x, y = frame.x(mx) + 9, frame.y(my) + 14  # below-right of the midpoint: the convex curve leaves it empty
        if y > frame.top + frame.height - 8:  # ... but not under the axis: above-right of the chord's end instead
            x, y = frame.x(n) + 8, frame.y(values[n]) - 16
        body.append(text(x, y, str(slope), "start", "range", 10))
    # the whole chord lies above the convex curve: its label runs along it, 8 px above
    x0, y0, x1, y1 = frame.x(0), frame.y(0), frame.x(8), frame.y(values[8])
    angle = math.degrees(math.atan2(y1 - y0, x1 - x0))
    mx, my = (x0 + x1) / 2 + 8 * math.sin(math.radians(angle)), (y0 + y1) / 2 - 8 * math.cos(math.radians(angle))
    body.append(f'<g transform="rotate({angle:.1f} {mx:.1f} {my:.1f})">'
                + text(mx, my, f"all eight units: {values[8] / 8:g} per unit", "middle", "ink-3", 10) + "</g>")
    body.append(key(80, 50, [("range", "chord over one unit, its slope written", "dot"),
                             ("ink-3", "chord over all eight units", "dash")]))  # fmt: skip
    return svg(530, 320, "Folio 107v's distances on a position-time graph, with the chords of each unit", "".join(body))


def zeno_stages(count=6):
    """Achilles at 10 m/s after a tortoise at 1 m/s with 100 m of start: the time s_n at which he
    ends his n-th stage, exact, and the shortfall 100/9 s - s_n, which is (100/9 s)/10^n."""
    limit = Fraction(100, 9)
    rows, total = [], Fraction(0)
    for n in range(1, count + 1):
        total += Fraction(10, 10 ** (n - 1))
        rows.append((n, total, limit - total))
    return rows


def _spread(wanted, gap, low=-1e9):
    """Baselines for labels that want to sit at `wanted` (top to bottom, pixels, in the order
    given), pushed down until each is at least `gap` below the one before and none is above `low`."""
    out = []
    for y in wanted:
        y = max(y, low, out[-1] + gap if out else low)
        out.append(y)
    return out


def zeno_race():
    """The race on a position-time graph: Achilles's line and the tortoise's, the meeting at
    100/9 s; an inset magnifies the ends of the first three stages. The ends of stages 2 and 3
    and the meeting lie within 14 px of each other in the inset, so their labels stand in a
    column right of it, each on a leader line to its mark, spaced by the label's height."""
    frame = Frame(64, 30, 300, 240, (0, 12.5), (0, 130))
    body = [frame.axes(ticks(0, 12, 2), ticks(0, 120, 20), "time, s", "position, m")]
    body.append(line(frame, [(0, 0), (12.5, 125)], "range", 1.8))
    body.append(line(frame, [(0, 100), (12.5, 112.5)], "truth", 1.8))
    meet = 100 / 9
    body.append(dots(frame, [(meet, 10 * meet)], "ink", 3.4))
    body.append(text(frame.x(0.4), frame.y(118) - 4, "tortoise: 100 m + 1 m/s × t", "start", "truth", 10))
    body.append(text(frame.x(4.6), frame.y(38), "Achilles: 10 m/s × t", "start", "range", 10))
    body.append(shade(frame, 9.8, 11.3, 98, 113, "ink-3", 0.10))
    inset = Frame(400, 30, 140, 240, (9.8, 11.3), (98, 113))
    body.append(title(400, 18, "the shaded box, magnified"))
    body.append(inset.axes(ticks(10, 11, 0.5, digits=1), ticks(100, 112, 4), "time, s", ""))
    marks = [line(inset, [(9.8, 98), (11.3, 113)], "range", 1.8),
             line(inset, [(9.8, 109.8), (11.3, 111.3)], "truth", 1.8)]  # fmt: skip
    stages = zeno_stages(3)
    for n, s, _ in stages:
        t = float(s)
        marks.append(dots(inset, [(t, 10 * t)], "range", 3.0, hollow=True))
    marks.append(dots(inset, [(meet, 10 * meet)], "ink", 3.4))
    body.append(clipped(inset, "ch02-zeno-inset", "".join(marks)))
    t1 = float(stages[0][1])
    body.append(text(inset.x(t1) + 7, inset.y(10 * t1) + 4, f"stage 1 ends, {number(t1, 4)} s", "start", "ink-2", 9))
    targets = [("meeting, 100/9 s", meet), ("stage 3 ends, 11.1 s", float(stages[2][1])),
               ("stage 2 ends, 11 s", float(stages[1][1]))]  # fmt: skip
    rows = _spread([inset.y(10 * t) + 4 for _, t in targets], 14)
    for (words, t), y in zip(targets, rows):
        px, py = inset.x(t), inset.y(10 * t)
        body.append(segment(px + 4, py, inset.left + inset.width + 10, y - 3, "ink-3", 0.8))
        body.append(text(inset.left + inset.width + 14, y, words, "start", "ink-2", 10))
    return svg(690, 310, "Achilles and the tortoise on a position-time graph, the stages magnified", "".join(body))


def fall_quotients(t=1, steps=(1, Fraction(1, 10), Fraction(1, 100), Fraction(1, 1000))):
    """For x = 1/2 g t^2 at t (s), the average velocity over the stretch from t to t + h and from
    t - h to t, worked exactly on the float of g_R's value: (h, after, before), m/s. The exact
    forms are g t + g h/2 and g t - g h/2."""
    g = Fraction(G_R.value)
    t = Fraction(t)

    def x(s):
        return g * s * s / 2

    return [(h, (x(t + h) - x(t)) / h, (x(t) - x(t - h)) / h) for h in steps]


def secants():
    """x = 1/2 g t^2 against t, with the chords from t = 1 s over h = 1, 0.5 and 0.25 s and the
    tangent at 1 s, whose slope g t the chords close on."""
    g = G_R.value
    frame = Frame(64, 26, 420, 250, (0, 2.2), (0, 24))
    body = [frame.axes(ticks(0, 2, 0.5, digits=1), ticks(0, 20, 5), "time t, s", "distance fallen, m")]
    marks = [line(frame, [(s / 100, g * (s / 100) ** 2 / 2) for s in range(0, 221)], "ink", 2.0)]
    x1 = g / 2
    for h, dash in ((1.0, "6 3"), (0.5, "4 3"), (0.25, "2 3")):
        slope = g + g * h / 2
        marks.append(line(frame, [(0.4, x1 + slope * (0.4 - 1)), (2.2, x1 + slope * 1.2)], "range", 1.2, dash))
        marks.append(dots(frame, [(1 + h, g * (1 + h) ** 2 / 2)], "range", 3.0))
    marks.append(line(frame, [(0.4, x1 + g * (0.4 - 1)), (2.2, x1 + g * 1.2)], "truth", 1.6))
    body.append(clipped(frame, "ch02-secants", "".join(marks)))
    body.append(dots(frame, [(1, x1)], "ink", 3.6))
    body.append(text(frame.x(1) + 8, frame.y(x1) + 16, "t = 1 s", "start", "ink", 10))
    entries = [("range", f"chord over {h:g} s: slope {number(g + g * h / 2, 4)} m/s", "dash") for h in (1.0, 0.5, 0.25)]
    entries.append(("truth", f"tangent at 1 s: slope g t = {number(g, 4)} m/s"))
    body.append(key(80, 44, entries, size=10))
    return svg(510, 316, "Chords of a fall's distance closing on the tangent at one second", "".join(body))


SQUARE_PLACES = (-1.5, -0.5, 0.5, 1.5)


def slopes_of_squares():
    """Left: y = t^2 with its tangents at t = -1.5, -0.5, 0.5 and 1.5. Right: the slopes of those
    tangents against t, on the line 2t."""
    left = Frame(50, 46, 250, 220, (-2.1, 2.1), (-1.5, 4.4))
    body = [title(50, 46 - 26, "y = t² and four tangents"),
            left.axes(ticks(-2, 2, 1), ticks(-1, 4, 1), "t", "y")]  # fmt: skip
    marks = [line(left, [(s / 50, (s / 50) ** 2) for s in range(-105, 106)], "ink", 2.0)]
    for c in SQUARE_PLACES:
        marks.append(line(left, [(c - 0.45, c * c - 0.45 * 2 * c), (c + 0.45, c * c + 0.45 * 2 * c)], "range", 1.3))  # short, so no two cross
        marks.append(dots(left, [(c, c * c)], "range", 3.0))
    body.append(clipped(left, "ch02-squares-left", "".join(marks)))
    right = Frame(380, 46, 230, 220, (-2.1, 2.1), (-4.4, 4.4))
    body.append(title(380, 46 - 26, "their slopes, on the line 2t"))
    body.append(right.axes(ticks(-2, 2, 1), ticks(-4, 4, 2), "t", "slope"))
    body.append(line(right, [(-2.1, -4.2), (2.1, 4.2)], "truth", 1.6))
    body.append(dots(right, [(c, 2 * c) for c in SQUARE_PLACES], "range", 3.4))
    for c in SQUARE_PLACES:
        body.append(text(right.x(c) + 7, right.y(2 * c) + 12, f"{2 * c:g}", "start", "range", 10))
    return svg(640, 306, "The square and the slopes of its tangents", "".join(body))


def _curve(x):
    """The smooth function of the bisection figure, chosen so that its slope varies."""
    return 0.6 * x + 0.35 * x * x - 0.06 * x**3 + 0.5 * math.sin(1.7 * x)


def _curve_slope(x):
    """The derivative of _curve, term by term."""
    return 0.6 + 0.7 * x - 0.18 * x * x + 0.85 * math.cos(1.7 * x)


def bisection_rows(a=0.0, b=4.0, levels=6):
    """The bisection of the mean value inequality on _curve over [a, b]: at each level the half
    whose chord is no steeper than the chord of [a, b], as (level, left end, right end, its chord's
    slope); then the point c the halves close on, the tangent's slope there, and the first chord's."""
    m = (_curve(b) - _curve(a)) / (b - a)
    rows = [(0, a, b, m)]
    for k in range(1, 40):
        mid = (a + b) / 2
        if (_curve(mid) - _curve(a)) / (mid - a) <= m:
            b = mid
        else:
            a = mid
        if k <= levels:
            rows.append((k, a, b, (_curve(b) - _curve(a)) / (b - a)))
    c = (a + b) / 2
    return rows, c, _curve_slope(c), m


def chord_bisection():
    """A curve over [0, 4], its chord, and the nested halves chosen by the bisection, each with a
    chord no steeper than the first; the tangent at the point they close on."""
    rows, c, slope, m = bisection_rows()
    frame = Frame(60, 26, 460, 200, (-0.1, 4.2), (-0.3, 4.6))
    body = [frame.axes(ticks(0, 4, 1), ticks(0, 4, 1), "x", "f(x)")]
    body.append(line(frame, [(s / 50, _curve(s / 50)) for s in range(0, 201)], "ink", 2.0))
    body.append(line(frame, [(0, _curve(0)), (4, _curve(4))], "truth", 1.4, "5 4"))
    marks = [line(frame, [(c - 1.2, _curve(c) - 1.2 * slope), (c + 1.2, _curve(c) + 1.2 * slope)], "range", 1.6)]
    body.append(clipped(frame, "ch02-bisection", "".join(marks)))
    body.append(dots(frame, [(c, _curve(c))], "range", 3.6))
    body.append(text(frame.x(c) + 2, frame.y(_curve(c)) + 18, "c", "start", "range", 11))
    body.append(key(80, 40, [("truth", f"chord over [0, 4], slope {m:.3f}", "dash"),
                             ("range", f"tangent at c = {c:.3f}, slope {slope:.3f}")], size=10))  # fmt: skip
    strip = Frame(60, 262, 460, 120, (-0.1, 4.2), (-0.5, len(rows) - 0.5))
    body.append(strip.axes(ticks(0, 4, 1), [], "x", ""))
    for k, a, b, s in rows:
        y = len(rows) - 1 - k
        body.append(segment(strip.x(a), strip.y(y), strip.x(b), strip.y(y), "range", 3.0))
        body.append(text(strip.x(4.2) + 6, strip.y(y) + 4, f"{s:.3f}", "start", "ink-2", 9))
    body.append(segment(strip.x(c), strip.top, strip.x(c), strip.top + strip.height, "range", 0.8, "2 3"))
    body.append(text(strip.x(4.2) + 6, strip.top - 6, "chord's slope", "start", "ink-2", 9))
    return svg(610, 420, "Bisection closes on a point whose tangent is no steeper than the chord", "".join(body))


def dual_speed(t="1"):
    """The derivative of x = 1/2 g_R t^2 at t seconds, by mathematics.exponential.derivative,
    which evaluates the function once on a dual number (A5.18): g_R t with g_R's range."""
    from mathematics.special.exponential import derivative

    return derivative(lambda s: 0.5 * G_R * s * s, decimal(t, SECOND))


def fall_sums(n, t="2"):
    """The left and right sums of v = g_R s over [0, t] in n equal steps, and the exact distance
    1/2 g_R t^2, as quantities: (dt, left, right, exact). The sums use 0 + 1 + ... + (n - 1) =
    n(n - 1)/2 and 1 + ... + n = n(n + 1)/2."""
    t_q = decimal(t, SECOND)
    dt = t_q / float(n)
    left = G_R * dt * dt * float(n * (n - 1) // 2)
    right = G_R * dt * dt * float(n * (n + 1) // 2)
    return dt, left, right, 0.5 * G_R * t_q * t_q


def rectangles():
    """v = g t over 2 s cut into 4, 8 and 16 steps: the left rectangles shaded, the right
    rectangles' excess outlined above them, the line through both."""
    g = G_R.value
    parts = []
    for i, n in enumerate((4, 8, 16)):
        x0 = 56 + i * 205
        frame = Frame(x0, 50, 160, 170, (0, 2.05), (0, 21))
        parts.append(title(x0, 50 - 26, f"{n} steps of {2 / n:g} s"))
        parts.append(frame.axes(ticks(0, 2, 1), ticks(0, 20, 10), "time, s", "speed, m/s" if i == 0 else ""))
        dt = 2 / n
        for k in range(n):
            t0, t1 = k * dt, (k + 1) * dt
            parts.append(shade(frame, t0, t1, 0, g * t0, "range", 0.30))
            parts.append(
                f'<rect x="{frame.x(t0):.1f}" y="{frame.y(g * t1):.1f}" width="{frame.x(t1) - frame.x(t0):.1f}" '
                f'height="{frame.y(g * t0) - frame.y(g * t1):.1f}" style="fill:var(--refuse, #c0392b);'
                f'fill-opacity:0.10;stroke:var(--refuse, #c0392b);stroke-width:0.6"/>'
            )
        parts.append(line(frame, [(0, 0), (2.05, g * 2.05)], "truth", 1.6))
        _, left, right, _ = fall_sums(n)
        below = frame.top + frame.height + 34  # the axis label's baseline; the sums stand under it
        parts.append(text(x0, below + 20, f"left sum {number(left.value, 4)} m", "start", "range", 10))
        parts.append(text(x0, below + 35, f"right sum {number(right.value, 4)} m", "start", "refuse", 10))
    exact = fall_sums(4)[3].value
    parts.append(text(56, 50 + 170 + 34 + 58, f"the area under v = g t, ½ g t² = {number(exact, 4)} m, lies between every pair",
                      "start", "truth", 10))  # fmt: skip
    return svg(660, 330, "Rectangles under the speed of a fall, at three widths", "".join(parts))


def thrown_down():
    """A ball thrown straight down at 5 m/s, for 2 s under g_R: (v0, v at 2 s, the mean speed,
    the distance as mean speed times time, the distance as v0 t + 1/2 g t^2), as quantities."""
    v0, t = decimal("5", METRE_PER_SECOND), decimal("2", SECOND)
    v1 = v0 + G_R * t
    mean = 0.5 * (v0 + v1)
    return v0, v1, mean, mean * t, v0 * t + 0.5 * G_R * t * t


def mean_speed():
    """Speed against time for the ball thrown down: the trapezium under the line, the rectangle at
    the mean speed, and the two triangles Oresme's proof exchanges."""
    v0, v1, mean, dist, _ = thrown_down()
    a, b, m = v0.value, v1.value, mean.value
    frame = Frame(64, 26, 380, 250, (0, 2.3), (0, 28))
    body = [frame.axes(ticks(0, 2, 0.5, digits=1), ticks(0, 25, 5), "time, s", "speed, m/s")]
    trap = (f"{frame.x(0):.1f},{frame.y(0):.1f} {frame.x(2):.1f},{frame.y(0):.1f} "
            f"{frame.x(2):.1f},{frame.y(b):.1f} {frame.x(0):.1f},{frame.y(a):.1f}")  # fmt: skip
    body.append(f'<polygon points="{trap}" style="fill:var(--range, #1d5fc8);fill-opacity:0.14;stroke:none"/>')
    upper = f"{frame.x(1):.1f},{frame.y(m):.1f} {frame.x(2):.1f},{frame.y(m):.1f} {frame.x(2):.1f},{frame.y(b):.1f}"
    lower = f"{frame.x(0):.1f},{frame.y(a):.1f} {frame.x(0):.1f},{frame.y(m):.1f} {frame.x(1):.1f},{frame.y(m):.1f}"
    body.append(f'<polygon points="{upper}" style="fill:var(--refuse, #c0392b);fill-opacity:0.25;stroke:var(--refuse, #c0392b)"/>')
    body.append(f'<polygon points="{lower}" style="fill:none;stroke:var(--refuse, #c0392b);stroke-dasharray:3 2"/>')
    body.append(line(frame, [(0, m), (2, m)], "ink-2", 1.2, "5 4"))
    body.append(line(frame, [(0, a), (2.3, a + (b - a) * 2.3 / 2)], "truth", 2.0))
    body.append(segment(frame.x(2), frame.y(0), frame.x(2), frame.y(b), "ink-3", 0.8, "2 3"))
    body.append(segment(frame.x(1), frame.y(0), frame.x(1), frame.y(m), "ink-3", 0.8, "2 3"))
    body.append(text(frame.x(0) + 6, frame.y(a) + 16, f"v₀ = {number(a, 3)} m/s", "start", "ink-2", 10))
    body.append(text(frame.x(2) - 6, frame.y(b) - 8, f"v = {number(b, 4)} m/s at 2 s", "end", "ink-2", 10))
    body.append(text(frame.x(2) + 6, frame.y(m) + 4, f"mean {number(m, 4)} m/s", "start", "ink-2", 10))
    # set between the dashed line at the middle time and the grid line at 1.5 s, which cut no word
    body.append(text(frame.x(1.25), frame.y(m / 2), f"area {number(dist.value, 4)} m", "middle", "range", 11))
    body.append(text(frame.x(1.62), frame.y(m) - 14, "cut off", "middle", "refuse", 10))
    body.append(text(frame.x(0.38), frame.y(m) + 30, "filled in", "middle", "refuse", 10))
    return svg(560, 324, "Oresme's mean speed: the trapezium and the rectangle of equal area", "".join(body))


# --- the second half: the odd numbers, the folio judged, the plane, the pull, the steps -----------
#
# Sections 2.8 to 2.14 and the problems (2026-11-28). Every number of those sections is computed
# here; the folio's readings are FOLIO, Galileo's tenth of a pulse-beat is his account of 1638
# (Crew and de Salvio 1914, p. 179), Kater's runs are the record KATER.

from book_figures.ch0_marks import arrow  # noqa: E402

BEAT_SPREAD = Fraction(1, 10)  # "never exceeded one-tenth of a pulse-beat" (Galileo 1914, 179)
RULE = 60  # punti in Drake's rule, read from the margins' sixties (fol. 107v, C02-C05)
MEAN_RADIUS = 6371008.8  # m, the Earth's mean radius of the planet record (A5.27)


def odd_rows(first="33"):
    """For each time n: (n, the distance covered in the n-th unit as a range from the least count,
    its ratio to the first distance as a range, 2n - 1), in exact fractions. The n-th difference
    d_n - d_(n-1) of two readings each within half a punto lies within one punto of the written
    difference; for n = 2 the ratio is d_2/d_1 - 1, so that d_1 is not counted twice."""
    vals = [Fraction(v) for v in readings_107v(first)]
    lo1, hi1 = vals[0] - HALF_PUNTO, vals[0] + HALF_PUNTO
    rows = [(1, (lo1, hi1), (Fraction(1), Fraction(1)), 1)]
    for n in range(2, 9):
        diff = vals[n - 1] - vals[n - 2]
        lo, hi = diff - 2 * HALF_PUNTO, diff + 2 * HALF_PUNTO
        if n == 2:
            ratio = ((vals[1] - HALF_PUNTO) / hi1 - 1, (vals[1] + HALF_PUNTO) / lo1 - 1)
        else:
            ratio = (lo / hi1, hi / lo1)
        rows.append((n, (lo, hi), ratio, 2 * n - 1))
    return rows


def odd_squares():
    """The squares of side 1 to 5 built from L-shaped strips of 1, 3, 5, 7, 9 unit cells."""
    cell, x0, y0 = 40, 40, 236
    body = []
    shades = (0.10, 0.18, 0.26, 0.34, 0.42)
    for n in range(1, 6):
        cells = [(i, n - 1) for i in range(n)] + [(n - 1, j) for j in range(n - 1)]
        for i, j in cells:
            body.append(f'<rect x="{x0 + i * cell:.1f}" y="{y0 - (j + 1) * cell:.1f}" width="{cell}" '
                        f'height="{cell}" style="fill:var(--range, #1d5fc8);fill-opacity:{shades[n - 1]};'
                        f'stroke:var(--ink, #111);stroke-width:0.8"/>')  # fmt: skip
        body.append(text(x0 + (n - 0.5) * cell, y0 - n * cell + cell / 2 + 4, str(2 * n - 1), "middle", "ink", 12))
        words = "1 = 1²" if n == 1 else f"1 + … + {2 * n - 1} = {n * n} = {n}²"
        body.append(text(x0 + 5 * cell + 16, y0 - (n - 0.5) * cell + 4, words, "start", "ink-2", 11))
    body.append(text(x0, y0 + 22, "each strip of 2n − 1 cells wraps the square of side n − 1", "start", "ink-2", 11))
    return svg(464, 272, "The odd numbers as L-shaped strips building the squares", "".join(body))


def model_sigmas(model, first="33"):
    """The standard uncertainty of each of the eight distances, in punti, under a stated model:
    'least count': each of the m placements of the 60-punti rule (the d // 60 whole rules and the
    remainder) errs evenly within half a punto, independently, so sigma = sqrt(m/12);
    'beat': that, and the moment of each mark in error evenly over a tenth of the time unit, the
    unit taken as one pulse-beat, carried to distance by the speed 2 k n with k = d_8/64."""
    vals = [float(v) for v in readings_107v(first)]
    lc = [math.sqrt((int(d // RULE) + 1) / 12) for d in vals]
    if model == "least count":
        return lc
    k = vals[7] / 64
    st = float(BEAT_SPREAD) / math.sqrt(12)
    return [math.sqrt((2 * k * n * st) ** 2 + s * s) for n, s in zip(TIMES, lc)]


def model_test(model, first="33"):
    """The law of squares and its rival judged under a model of the readings' errors: k of
    d = k n^2 by weighted least squares, the separation z of each reading from k n^2, the uniform
    speed c n fitted the same way with its separations, and the power b of d = c n^b by a
    weighted straight line in logarithms, with its sigma from the model. Under 'scatter' the
    sigmas are the table's own scatter about the fitted law, and the power is the unweighted fit
    with its sigma from the scatter about that line (exponent_107v)."""
    vals = [float(v) for v in readings_107v(first)]
    if model == "scatter":
        sig = [m.sigma.value for m in measured_107v(first)]
    else:
        sig = model_sigmas(model, first)
    w = [1 / s**2 for s in sig]
    k = sum(wi * d * n * n for wi, d, n in zip(w, vals, TIMES)) / sum(wi * n**4 for wi, n in zip(w, TIMES))
    z = [(d - k * n * n) / s for d, n, s in zip(vals, TIMES, sig)]
    c = sum(wi * d * n for wi, d, n in zip(w, vals, TIMES)) / sum(wi * n * n for wi, n in zip(w, TIMES))
    zu = [(d - c * n) / s for d, n, s in zip(vals, TIMES, sig)]
    if model == "scatter":
        b, sb = exponent_107v(first)
    else:
        xs, ys = [math.log(n) for n in TIMES], [math.log(d) for d in vals]
        wl = [(d / s) ** 2 for d, s in zip(vals, sig)]  # the sigma of ln d is sigma/d
        total = sum(wl)
        mx = sum(a * x for a, x in zip(wl, xs)) / total
        my = sum(a * y for a, y in zip(wl, ys)) / total
        sxx = sum(a * (x - mx) ** 2 for a, x in zip(wl, xs))
        b = sum(a * (x - mx) * (y - my) for a, x, y in zip(wl, xs, ys)) / sxx
        sb = 1 / math.sqrt(sxx)
    return {"sigma": sig, "k": k, "z": z, "c": c, "z_uniform": zu, "b": b, "sb": sb,
            "zb": (b - 2) / sb, "zmax": max(abs(v) for v in z), "zu_min": min(abs(v) for v in zu)}  # fmt: skip


def drift_test(model, first="33"):
    """The sharp test of the law of squares: q_n = d_n / n², the same number at every time under
    the law, fitted by a weighted straight line q = k + s (n - n̄) in the time. Returns (k, s, the
    sigma of s, s / sigma, the drift over the record 7 s / k). Under 'least count' and 'beat' the
    sigma of q_n is the model's sigma_n / n² and the sigma of s is 1/sqrt(sum w (n - n̄)²); under
    'scatter' the line is unweighted (equal relative errors) and the sigma of s comes from the
    scatter of q about the line itself, with 8 - 2 = 6 degrees of freedom."""
    vals = [float(v) for v in readings_107v(first)]
    q = [d / (n * n) for d, n in zip(vals, TIMES)]
    if model == "scatter":
        w = [1.0] * 8
    else:
        w = [(n * n / s) ** 2 for n, s in zip(TIMES, model_sigmas(model, first))]
    total = sum(w)
    nbar = sum(a * n for a, n in zip(w, TIMES)) / total
    qbar = sum(a * v for a, v in zip(w, q)) / total
    snn = sum(a * (n - nbar) ** 2 for a, n in zip(w, TIMES))
    s = sum(a * (n - nbar) * (v - qbar) for a, n, v in zip(w, TIMES, q)) / snn
    if model == "scatter":
        res = sum((v - qbar - s * (n - nbar)) ** 2 for n, v in zip(TIMES, q)) / 6
        ss = math.sqrt(res / snn)
    else:
        ss = 1 / math.sqrt(snn)
    return qbar, s, ss, s / ss, 7 * s / qbar


def folio_models():
    """Each distance of folio 107v less the law of squares fitted under each model, in punti,
    with the bar of one sigma that model gives: least count, the tenth of a beat, the scatter."""
    names = (("least count", "the least count"), ("beat", "a tenth of a beat"), ("scatter", "the table's scatter"))
    body = []
    for i, (model, label) in enumerate(names):
        t = model_test(model)
        f = Frame(54 + i * 205, 36, 160, 200, (0.5, 8.5), (-40, 40))
        body.append(title(54 + i * 205, 20, label))
        body.append(f.axes(ticks(1, 8, 1), ticks(-40, 40, 20), "time n, residual in punti", ""))
        body.append(segment(f.x(0.5), f.y(0), f.x(8.5), f.y(0), "truth", 1.2))
        for n, d, s in zip(TIMES, readings_107v("33"), t["sigma"]):
            r = float(d) - t["k"] * n * n
            body.append(bar(f, n, r - s, r + s, "range", 1.3, 3))
            body.append(dots(f, [(n, r)], "range", 3.0))
        body.append(text(f.x(4.5), f.y(40) + 14, f"largest |z| = {number(t['zmax'], 2)}", "middle", "ink-2", 10))
    return svg(670, 290, "Folio 107v's residuals from the law of squares under three models of its errors", "".join(body))


def plane_numbers(first="33"):
    """Drake's plane, a rise of 60 punti in 2100, a solid ball rolling on its equator: sin θ,
    the acceleration (5/7) g sin θ in m/s², the folio's k in punti per unit squared, and the time
    unit the reconstruction implies for each value of the punto (29/30 mm, 0.94 mm), in s."""
    sin = 60 / 2100
    a = 5 / 7 * G_R.value * sin
    k = fit_107v(first)
    units = [math.sqrt(2 * k * p / 1000 / a) for p in (29 / 30, 0.94)]
    return sin, a, k, units


def groove_factor(width_over_radius):
    """The fraction of g sin θ a solid ball of radius r keeps rolling in a groove of width w that it
    touches at both edges: 1/(1 + (2/5) r²/ρ²), ρ² = r² - (w/2)², the radius it rolls on."""
    rho2 = 1 - (width_over_radius / 2) ** 2
    return 1 / (1 + 0.4 / rho2)


def plane_forces():
    """A ball on a plane at 25° (drawn steep to be legible), the pull g straight down, split into
    g sin θ along the plane and g cos θ into it."""
    th = math.radians(25)
    x0, y0, length = 40, 262, 480
    x1, y1 = x0 + length * math.cos(th), y0 - length * math.sin(th)
    body = [f'<polygon points="{x0},{y0} {x1:.1f},{y0} {x1:.1f},{y1:.1f}" style="fill:var(--ink-3, #888);'
            f'fill-opacity:0.10;stroke:var(--ink, #111);stroke-width:1.2"/>']  # fmt: skip
    body.append(f'<path d="M {x0 + 60},{y0} A 60 60 0 0 0 {x0 + 60 * math.cos(th):.1f},{y0 - 60 * math.sin(th):.1f}" '
                'style="fill:none;stroke:var(--ink-2, #444);stroke-width:1"/>')  # fmt: skip
    body.append(text(x0 + 68, y0 - 10, "θ", "start", "ink", 13))
    s, r, g = 0.62, 16, 120
    bx, by = x0 + s * length * math.cos(th), y0 - s * length * math.sin(th)
    cx, cy = bx - r * math.sin(th), by - r * math.cos(th)
    body.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" style="fill:var(--range, #1d5fc8);'
                'fill-opacity:0.35;stroke:var(--range, #1d5fc8)"/>')  # fmt: skip
    body.append(arrow(cx, cy, 0, g, "refuse", 2.2))
    body.append(text(cx - 8, cy + 0.3 * g, "g", "end", "refuse", 13))
    along = g * math.sin(th)
    ax, ay = cx - along * math.cos(th), cy + along * math.sin(th)
    body.append(arrow(cx, cy, ax - cx, ay - cy, "truth", 2.2))
    body.append(text(ax - 6, ay - 8, "g sin θ, along the plane", "end", "truth", 11))
    into = g * math.cos(th)
    ex, ey = cx + into * math.sin(th), cy + into * math.cos(th)
    body.append(arrow(cx, cy, ex - cx, ey - cy, "ink-2", 1.6))
    body.append(segment(ex, ey, cx, cy + g, "ink-3", 0.8, "3 3"))
    body.append(segment(ax, ay, cx, cy + g, "ink-3", 0.8, "3 3"))
    body.append(text(ex + 8, ey + 4, "g cos θ,", "start", "ink-2", 11))
    body.append(text(ex + 8, ey + 18, "into the plane", "start", "ink-2", 11))
    return svg(560, 290, "The pull on a ball on an inclined plane, split along and into the plane", "".join(body))


def pull_with_height():
    """g(h) = g_R (R/(R + h))² against the height h up to 2000 km, beside the lower bound
    g_R (1 - 2h/R) of equation pull-bound."""
    g, big_r = G_R.value, MEAN_RADIUS
    f = Frame(64, 30, 420, 220, (0, 2000), (5, 10.5))
    body = [f.axes(ticks(0, 2000, 500), ticks(5, 10, 1), "height above the mean radius, km", "pull, m/s²")]
    body.append(line(f, [(h, g * (big_r / (big_r + h * 1000)) ** 2) for h in range(0, 2001, 20)], "truth", 2.0))
    h_end = big_r * (1 - 5 / g) / 2 / 1000  # where the bound meets the frame's floor, 5 m/s²
    body.append(line(f, [(0, g), (h_end, 5.0)], "ink-3", 1.4, "5 4"))
    body.append(line(f, [(0, g), (2000, g)], "ink-3", 1.0, "2 3"))
    # the key stands in the clear space under the uniform field, right of the curves, which cross none of its words
    body.append(key(300, 84, [("truth", "g(R) × (R/(R + h))²"), ("ink-3", "g(R) × (1 − 2h/R)", "dash"),
                              ("ink-3", "g(R), a uniform field", "dotted")], size=10))  # fmt: skip
    return svg(510, 290, "The pull against height, with the bound of a uniform field", "".join(body))


def kater_example():
    """Kater's seconds pendulum reduced: (L in inches, L in metres, g = π² L in m/s², sigma of g)."""
    g, s = kater_pull()
    inches = 39.13860
    return inches, inches * 0.0254, g.value, s.value


def quadratic_roots(p=None, q=20.0, r=-1e-6):
    """The stable roots k/p and r/k of p t² + q t + r = 0 as floats, by equation stable-roots;
    by default the ball thrown up at 20 m/s under g_R and the level 1 μm above the hand."""
    p = -0.5 * G_R.value if p is None else p
    kk = -0.5 * (q + math.copysign(math.sqrt(q * q - 4 * p * r), q))
    return kk / p, r / kk


def roots():
    """The height of the ball thrown up at 20 m/s against time, the level 1 μm above the hand,
    and the two moments it is there."""
    g = G_R.value
    t1, t2 = sorted(quadratic_roots())
    f = Frame(64, 30, 420, 220, (0, 4.4), (-3, 22))
    body = [f.axes(ticks(0, 4, 1), ticks(0, 20, 5), "time, s", "height above the hand, m")]
    body.append(line(f, [(t / 100, 20 * t / 100 - 0.5 * g * (t / 100) ** 2) for t in range(0, 431)], "truth", 2.0))
    body.append(line(f, [(0, 0), (4.4, 0)], "ink-3", 1.0, "4 3"))
    body.append(dots(f, [(t1, 0), (t2, 0)], "refuse", 4))
    body.append(text(f.x(0) + 10, f.y(0) + 16, f"t₁ = {t1 * 1e8:.4g} × 10⁻⁸ s", "start", "refuse", 11))
    body.append(text(f.x(t2) - 8, f.y(0) + 16, f"t₂ = {number(t2, 5)} s", "end", "refuse", 11))
    body.append(text(f.x(2.04), f.y(20.4) - 8, "x = 20 t − ½ g t²", "middle", "truth", 11))
    return svg(510, 290, "The ball thrown up and the two moments it is 1 micrometre above the hand", "".join(body))


def euler_hand(dt=0.25, steps=3, height=20.0):
    """Forward Euler by hand for the drop: (k, t, x, v, the calculator's x, x less Euler's x)."""
    g = G_R.value
    x, v, rows = height, 0.0, [(0, 0.0, height, 0.0, height, 0.0)]
    for k in range(1, steps + 1):
        x, v = x + v * dt, v - g * dt
        t = k * dt
        exact = height - 0.5 * g * t * t
        rows.append((k, t, x, v, exact, x - exact))
    return rows


def richardson_car():
    """The car's place at 10 s by Euler at 0.1 s and 0.05 s, and Richardson's 2 x(dt/2) - x(dt)."""
    errors = {dt: e for dt, e, _ in car_errors()}
    a, b = 100 + errors[0.1], 100 + errors[0.05]
    return a, b, 2 * b - a


def _euler_float(a, t, dt, v0=0.0):
    """Forward Euler's place at t from rest at 0 under a constant a, in plain binary64."""
    x, v = 0.0, v0
    for _ in range(round(t / dt)):
        x, v = x + v * dt, v + a * dt
    return x


# --- the figures of Example 2.6, equation (2.x) speed-place, the rival rule and Kater's pendulum -----------

INK_VAR = {"range": "var(--range, #1d5fc8)", "truth": "var(--truth, #c2185b)", "ink-3": "var(--ink-3, #888)",
           "refuse": "var(--refuse, #b06d00)"}


def _polygon(frame, points, ink, opacity, stroke=None):
    """A filled polygon through data points, the edge in `stroke` (an ink) if given."""
    drawn = " ".join(f"{frame.x(a):.1f},{frame.y(b):.1f}" for a, b in points)
    edge = f"stroke:{INK_VAR[stroke]};stroke-width:0.8" if stroke else "stroke:none"
    return f'<polygon points="{drawn}" style="fill:{INK_VAR[ink]};fill-opacity:{opacity};{edge}"/>'


def speedometer_numbers():
    """The example's numbers: the bounds on the distance in 5 s from a speed within [9, 11] m/s,
    (t, lowest speed, highest speed, lowest distance, highest distance), and one car whose speed
    10 + sin(1.5 t) m/s stays inside: its distance 10 t + (1 - cos 1.5 t)/1.5 at 5 s, the integral
    of its speed."""
    t, lo, hi = 5.0, 9.0, 11.0
    return t, lo, hi, lo * t, hi * t, 10 * t + (1 - math.cos(1.5 * t)) / 1.5


def speedometer():
    """Position against time: the lines 9 t and 11 t from the origin, the car's curve between them
    (a speed 10 + sin 1.5 t, always within [9, 11] m/s), and the range [45, 55] m at 5 s."""
    t5, lo, hi, x_lo, x_hi, x_car = speedometer_numbers()
    frame = Frame(64, 46, 320, 240, (0, 5.4), (0, 62))
    body = [title(64, 20, "distance against time"),
            frame.axes(ticks(0, 5, 1), ticks(0, 60, 10), "time, s", "")]  # fmt: skip
    body.append(text(frame.x(0) - 6, frame.top - 10, "distance, m", "start", None, 11))
    body.append(_polygon(frame, [(0, 0), (t5, x_lo), (t5, x_hi)], "range", 0.14))
    body.append(line(frame, [(0, 0), (t5, x_hi)], "range", 1.6))
    body.append(line(frame, [(0, 0), (t5, x_lo)], "range", 1.6, "6 3"))
    curve = [(s / 20, 10 * s / 20 + (1 - math.cos(1.5 * s / 20)) / 1.5) for s in range(0, 101)]
    body.append(line(frame, curve, "truth", 2.0))
    body.append(bar(frame, t5 + 0.22, x_lo, x_hi, "range", 1.8, 4))
    body.append(dots(frame, [(t5, x_car)], "truth", 3.6))
    right = frame.x(t5 + 0.22) + 10  # the range's ends beside its bar
    body.append(text(right, frame.y(x_hi) + 4, f"{x_hi:g} m", "start", "range", 11))
    body.append(text(right, frame.y(x_lo) + 4, f"{x_lo:g} m", "start", "range", 11))
    body.append(key(78, 66, [("range", f"fastest: {hi:g} m/s throughout"),
                             ("range", f"slowest: {lo:g} m/s throughout", "dash"),
                             ("truth", f"one car, {lo:g} to {hi:g} m/s")], size=10))  # fmt: skip
    return svg(480, 330, "A distance known within a range from a speed known within a range", "".join(body))


def speed_place_numbers(v0="5", t="2", steps=4):
    """Equation speed-place on a body thrown down at v0 under g_R: the points (t, v, x - x0,
    v^2) at equal steps up to t from the engine's closed form, and the line's slope 2 a (from
    the points' ends) and intercept v0^2."""
    zero_x, speed0, a = 0.0 * METRE, decimal(v0, METRE_PER_SECOND), G_R
    rows = []
    for k in range(steps + 1):
        tk = decimal(str(float(t) * k / steps), SECOND)
        v = closed_form.velocity_at(speed0, a, tk).value
        x = closed_form.position_at(zero_x, speed0, a, tk).value
        rows.append((float(t) * k / steps, v, x, v * v))
    slope = (rows[-1][3] - rows[0][3]) / (rows[-1][2] - rows[0][2])
    return rows, slope, float(v0) ** 2, a.value


def speed_place():
    """Left: the speed against the time with the distance as the area under it. Right: the square of
    the speed against the distance gone, a straight line of slope 2 a and height v0^2 at the start."""
    rows, slope, intercept, a = speed_place_numbers()
    t_end, v_end, x_end, w_end = rows[-1]
    v0 = rows[0][1]
    left = Frame(56, 46, 210, 210, (0, 2.1), (0, 28))
    body = [title(56, 20, "speed against time"),
            left.axes(ticks(0, 2, 0.5, digits=1), ticks(0, 25, 5), "time, s", "")]  # fmt: skip
    body.append(text(left.x(0) - 6, left.top - 10, "speed, m/s", "start", None, 11))
    body.append(_polygon(left, [(0, 0), (0, v0), (t_end, v_end), (t_end, 0)], "range", 0.16, "range"))
    body.append(line(left, [(0, v0), (2.1, v0 + a * 2.1)], "truth", 1.8))
    body.append(dots(left, [(t, v) for t, v, _, _ in rows], "truth", 3.2))
    body.append(text(left.x(1.05), left.y(0) - 16, f"area = x − x₀ = {number(x_end, 4)} m", "middle", "ink", 10))
    body.append(segment(left.x(0) + 3, left.y(15) + 4, left.x(0), left.y(v0), "ink-3", 0.8))
    body.append(text(left.x(0) + 8, left.y(15) + 4, f"v₀ = {v0:g} m/s", "start", "truth", 10))
    body.append(text(left.x(t_end) - 6, left.y(v_end) - 10, f"v = {number(v_end, 4)} m/s", "end", "truth", 10))
    right = Frame(360, 46, 230, 210, (0, 32), (0, 680))
    body.append(title(360, 20, "speed squared against distance"))
    body.append(right.axes(ticks(0, 30, 10), ticks(0, 600, 200), "distance gone x − x₀, m", ""))
    body.append(text(right.x(0) - 6, right.top - 10, "v², m²/s²", "start", None, 11))
    body.append(line(right, [(0, intercept), (32, intercept + slope * 32)], "truth", 1.8))
    body.append(dots(right, [(x, w) for _, _, x, w in rows], "truth", 3.2))
    body.append(segment(right.x(0) + 3, right.y(330) + 4, right.x(0), right.y(intercept), "ink-3", 0.8))
    body.append(text(right.x(0) + 8, right.y(330) + 4, f"v₀² = {intercept:g} m²/s²", "start", "truth", 10))
    body.append(text(right.x(x_end * 0.5) + 12, right.y(intercept + slope * x_end * 0.5) + 22,
                     f"slope 2a = {number(slope, 4)} m/s²", "start", "truth", 10))  # fmt: skip
    return svg(640, 316, "Speed against time with the area, beside speed squared against distance", "".join(body))


def rival_numbers(first="33"):
    """The folio's average speeds against its distances, and the two rules fitted to them: for
    each unit n, (n, mean of the two distances, the distance gone in the unit = its average speed in
    punti per unit); the law of squares' k; and the rival rule's slope s, the least squares line
    through the origin v = s x, s = sum(v x) / sum(x^2)."""
    d = [0.0] + [float(v) for v in readings_107v(first)]
    rows = [(n, (d[n - 1] + d[n]) / 2, d[n] - d[n - 1]) for n in range(1, 9)]
    s = sum(x * v for _, x, v in rows) / sum(x * x for _, x, _ in rows)
    return rows, fit_107v(first), s, d


def rival_rule():
    """Left: distance against time on the folio's data; the law of squares, the rival rule's one
    solution from x = 0 (x = 0 at every time) and its solution from the first reading, the growth rate
    fitted so that it ends on the last. Right: the same data as average speed against the mean of the
    two distances, the law's curve and the rival's line through the origin."""
    rows, k, s, d = rival_numbers()
    left = Frame(56, 46, 250, 210, (0, 8.5), (0, 2300))
    body = [title(56, 20, "distance against time, punti"),
            left.axes(ticks(0, 8, 1), ticks(0, 2000, 500), "time, Galileo's units", "")]  # fmt: skip
    body.append(text(left.x(0) - 6, left.top - 10, "distance", "start", None, 11))
    body.append(line(left, [(t / 10, k * (t / 10) ** 2) for t in range(0, 86)], "truth", 1.8))
    kappa = math.log(d[8] / d[1]) / 7
    grow = line(left, [(t / 10, d[1] * math.exp(kappa * (t / 10 - 1))) for t in range(0, 86)], "ink-3", 1.4, "5 4")
    body.append(clipped(left, "ch02-rival-left", grow))
    body.append(segment(left.x(0), left.y(0), left.x(8.5), left.y(0), "refuse", 3.0))
    body.append(dots(left, [(n, d[n]) for n in range(1, 9)], "range", 3.6))
    body.append(key(70, 62, [("truth", "law of squares, k n²"),
                             ("refuse", "rival from x = 0: x = 0"),
                             ("ink-3", "rival from first reading", "dash"),
                             ("range", "folio 107v", "dot")], size=10))  # fmt: skip
    right = Frame(390, 46, 230, 210, (0, 2200), (0, 560))
    body.append(title(390, 20, "average speed against distance"))
    body.append(right.axes(ticks(0, 2000, 500), ticks(0, 500, 100), "mean of the two distances, punti", ""))
    body.append(text(right.x(0) - 6, right.top - 10, "speed, punti per unit", "start", None, 11))
    curve = [(k * (n * n - n + 0.5), k * (2 * n - 1)) for n in [0.5 + i / 20 for i in range(0, 151)]]
    marks = [line(right, curve, "truth", 1.8), line(right, [(0, 0), (2200, s * 2200)], "ink-3", 1.4, "5 4")]
    body.append(clipped(right, "ch02-rival-right", "".join(marks)))
    body.append(dots(right, [(x, v) for _, x, v in rows], "range", 3.6))
    body.append(key(right.x(700), right.y(130), [("truth", "law: speed ∝ √distance"),
                                                 ("ink-3", f"rival: {s:.3f} × distance", "dash")], size=10))  # fmt: skip
    return svg(660, 316, "The rival rule against the law of squares on the folio's data", "".join(body))


def kater_runs():
    """Kater's twelve experiments' lengths of the seconds pendulum in vacuo, inches, their mean and its
    standard uncertainty, and his three reductions to the level of the sea on the three scales (Shuckburgh's,
    Bird's, Roy's), in inches: (runs, mean, sigma of the mean, scales)."""
    from simulation.datasets.seconds_pendulum import KATER, READINGS

    runs = [(label, float(text_)) for label, text_ in READINGS]
    mean = sum(v for _, v in runs) / len(runs)
    shuck = KATER["Kater's seconds pendulum, London, Shuckburgh's scale"]
    scales = []
    for name, short in (("Shuckburgh's scale", "Shuckburgh"), ("Bird's Parliamentary standard", "Bird"),
                        ("General Roy's scale", "Roy")):  # fmt: skip
        record = KATER[f"Kater's seconds pendulum, London, {name}"]
        scales.append((short, record.value.value / 0.0254))
    return runs, mean, shuck.sigma.value / 0.0254, scales


def kater_pendulum():
    """Left: Kater's reversible pendulum, a bar with two knife edges facing each other a distance L
    apart, a heavy end, and a weight that slides. Right: his twelve measured lengths, their mean, and
    the three scales' values for the reduced length."""
    from book_figures.ch0_marks import arrow

    runs, mean, sigma, scales = kater_runs()
    cx, top, bottom = 150, 50, 280  # the bar's axis and ends, pixels
    body = [title(30, 20, "the bar (no scale)")]
    body.append(f'<rect x="{cx - 8}" y="{top}" width="16" height="{bottom - top}" style="fill:var(--ink-3, #888);'
                'fill-opacity:0.12;stroke:var(--ink, #111);stroke-width:1.2"/>')  # fmt: skip
    k1, k2 = top + 40, bottom - 36  # the knife edges' places on the bar
    for y, away in ((k1, -1), (k2, 1)):  # the blades, end-on, the edges pointing at each other
        body.append(f'<polygon points="{cx - 26},{y + away * 12} {cx - 8},{y + away * 12} {cx - 17},{y}" '
                    f'style="fill:var(--ink, #111)"/>')
    body.append(f'<rect x="{cx - 14}" y="{bottom - 22}" width="28" height="22" style="fill:var(--ink-2, #444);'
                'fill-opacity:0.5;stroke:var(--ink, #111)"/>')  # fmt: skip
    wy = top + 98  # the sliding weight
    body.append(f'<rect x="{cx - 14}" y="{wy}" width="28" height="14" style="fill:var(--range, #1d5fc8);'
                'fill-opacity:0.35;stroke:var(--range, #1d5fc8)"/>')  # fmt: skip
    body.append(arrow(cx + 24, wy + 7 - 10, 0, -22, "range", 1.2, 5))
    body.append(arrow(cx + 24, wy + 7 + 10, 0, 22, "range", 1.2, 5))
    body.append(text(cx + 32, wy + 11, "weight, moved", "start", "range", 10))
    body.append(text(cx + 32, wy + 24, "until T₁ = T₂", "start", "range", 10))
    mid = (k1 + k2) / 2
    body.append(arrow(cx - 60, mid, 0, (k2 - k1) / 2 - 2, "ink-2", 1.2, 6))
    body.append(arrow(cx - 60, mid, 0, -(k2 - k1) / 2 + 2, "ink-2", 1.2, 6))
    body.append(segment(cx - 17, k1, cx - 64, k1, "ink-3", 0.8, "2 3"))
    body.append(segment(cx - 17, k2, cx - 64, k2, "ink-3", 0.8, "2 3"))
    body.append(text(cx - 66, mid + 4, "L", "end", "ink", 13))
    body.append(text(cx - 30, k1 - 16, "edge 1: period T₁", "end", "ink-2", 10))
    body.append(text(cx - 30, k2 + 22, "edge 2: period T₂", "end", "ink-2", 10))
    body.append(text(cx + 22, bottom - 8, "heavy end", "start", "ink-2", 10))
    # the measured lengths: twelve runs, the mean and its sigma, the three scales
    unit = 1e-5  # inches
    base = 39.138
    right = Frame(330, 50, 260, 230, (0.4, 12.6), (-100, 70))
    body.append(title(330, 20, "the length of the seconds pendulum"))
    body.append(right.axes([(i, lab) for i, (lab, _) in enumerate(runs, 1)], ticks(-100, 60, 20), "experiment", ""))
    body.append(text(right.x(0.4) - 6, right.top - 10, "(length − 39.138 in) / 10⁻⁵ in", "start", None, 10))
    u_mean, u_sig = (mean - base) / unit, sigma / unit
    body.append(_polygon(right, [(0.4, u_mean - u_sig), (12.6, u_mean - u_sig), (12.6, u_mean + u_sig),
                                 (0.4, u_mean + u_sig)], "range", 0.22))  # fmt: skip
    body.append(line(right, [(0.4, u_mean), (12.6, u_mean)], "range", 1.2))
    body.append(dots(right, [(i, (v - base) / unit) for i, (_, v) in enumerate(runs, 1)], "range", 3.4))
    body.append(text(right.x(12.6) - 4, right.y(u_mean) + 30, f"mean {mean:.5f} in", "end", "range", 10))
    wanted = [right.y((v - base) / unit) + 4 for _, v in scales]
    for (name, v), yy in zip(scales, _spread(wanted, 13, low=right.top)):
        body.append(segment(right.x(12.6), right.y((v - base) / unit), right.x(12.6) + 14, yy - 3, "truth", 0.9))
        body.append(text(right.x(12.6) + 18, yy, f"{name} {v:.5f}", "start", "truth", 10))
    return svg(760, 336, "Kater's reversible pendulum and the lengths he measured with it", "".join(body))


def answers():
    """Every numerical answer of Chapter 2's problems, worked as the book is built."""
    g, big_r = G_R.value, MEAN_RADIUS
    _, a_plane, _, _ = plane_numbers()
    beat = model_test("beat")
    tower = 300.0
    land = max(quadratic_roots(-0.5 * g, 15.0, 1.5))
    x01, x005 = _euler_float(g, 2.0, 0.1), _euler_float(g, 2.0, 0.05)
    return {
        "fifth_second": 9 * 0.5 * g,
        "first_ten": 0.5 * g * 100,
        "plane_a": a_plane,
        "plane_time": math.sqrt(2 * 2100 * 0.94e-3 / a_plane),
        "groove_w_r": groove_factor(1.0),
        "beat_sigma1": beat["sigma"][0],
        "beat_sigma8": beat["sigma"][7],
        "beat_zu_min": beat["zu_min"],
        "tower_g": g * (big_r / (big_r + tower)) ** 2,
        "tower_drop": g - g * (big_r / (big_r + tower)) ** 2,
        "tower_bound": 2 * g * tower / big_r,
        "pendulum_L": 9.80665 / math.pi**2,
        "pendulum_dg": math.pi**2 * 0.001,
        "land": land,
        "euler_x3": _euler_float(2.0, 3.0, 1.0),
        "euler_lag3": 0.5 * 2.0 * 3.0 * 1.0,
        "rich_01": x01,
        "rich_005": x005,
        "rich_est": 2 * x005 - x01,
        "exact_2s": 0.5 * g * 4,
        "backward_car": 100 + 10 * 0.1,
        "tstar_01": t_star(0.1),
        "notice_01": math.ceil(t_star(0.1) / 0.1 - 1e-9) * 0.1,
    }
