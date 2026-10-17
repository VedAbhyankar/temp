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
from engine.tier0_kinematics_scalar import closed_form
from engine.tier0_kinematics_scalar.particle import Particle1D
from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)
from simulation import readings
from simulation.data import Source, compare, scatter_estimated
from simulation.presets import find_preset, load
from simulation.uniform_field import surface_pull, uniform_field_model_error

# The pull of the Earth at its mean radius, G M / R², from the planet record (A5.27): the
# acceleration of every fall in the chapter, constant over a drop to within the model error
# 2 g_R h / R of a uniform field (simulation/uniform_field.py).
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
# reads the first entry as 33 (docs/sources/TO_READ.md).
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
    body.append(key(412, 54, [("range", "first read 33, ± σ of the scatter", "dot"),
                              ("refuse", "first read 32", "dot")], size=10))  # fmt: skip
    return svg(650, 290, "Galileo's distances on folio 107v against the law of squares", "".join(body))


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
        body.append(text(frame.x(n - 0.5), frame.y(v1 / 4) + 4, f"{number(fallen.value, 4)} m", "middle", "ink", 11))
        body.append(text(frame.x(n - 0.5), frame.y(v1 / 4) + 18, f"{2 * n - 1} × {number(G_R.value / 2, 4)}", "middle", "ink-2", 10))
    body.append(line(frame, [(0, 0), (4.3, G_R.value * 4.3)], "truth", 2.0))
    body.append(text(frame.x(3.0), frame.y(36), "v = g t", "end", "truth", 11))
    return svg(500, 300, "Distances fallen in successive seconds, as areas under the speed line", "".join(body))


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
    body.append(key(300, 48, [("truth", f"the calculator, 20 − {number(G_R.value / 2, 4)} t² m"),
                              ("range", "Euler, dt = 0.25 s, ± its declared error", "dot")]))  # fmt: skip
    return svg(510, 306, "A dropped ball stepped by forward Euler beside the calculator", "".join(body))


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
    frame = Frame(90, 26, 400, 220, (1.95, 2.55), (-0.5, len(rows) - 0.5))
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
    body.append(key(330, 150, [("range", "noticed", "dot"), ("range", "proven window", "band"),
                               ("refuse", "t*, the end of Euler's fall")]))  # fmt: skip
    return svg(510, 290, "The dropped ball's landing window at six step sizes", "".join(body))


# --- the numbers the chapter's text quotes ------------------------------------------------------


def g_model_error(height="20"):
    """2 g_R h / R over a drop from `height` metres: the uniform field's first omitted term."""
    return uniform_field_model_error(decimal(height, METRE), "earth")


def kater_pull():
    """g at London from Kater's seconds pendulum of 1818, g = π² L for a period of 2 s, with
    the standard uncertainty of the mean of his twelve runs: (g, σ), in m/s²."""
    from engine.tier1_vectors.angles import PI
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
    from engine.tier5_gravitation.units import PLANETS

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
        parts.append(text(x1 + 6, (y0 + y1) / 2 + 4, f"{rise:g} cubit{'s' if rise > 1 else ''}", "start", "ink-2", 10))
    run = math.sqrt(length * length - 1.0)
    parts.append(segment(x0, y0, x0 + run * unit + 30, y0, "ink-3", 1.2))  # the floor
    # the ball near the top of the solid board
    s = 0.9
    bx, by = x0 + s * run * unit, y0 - s * unit - 6
    parts.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="5" style="fill:var(--ink-2);stroke:var(--ink)"/>')
    parts.append(text(bx + 4, by + 22, "bronze ball", "middle", "ink-2", 10))
    # the length's dimension line, parallel to the solid board, offset below it
    off = 18.0
    angle = math.asin(1.0 / length)
    nx, ny = math.sin(angle) * off, math.cos(angle) * off
    ax, ay, cx, cy = x0 + nx, y0 + ny, x0 + run * unit + nx, y0 - unit + ny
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
    return svg(560, 280, "Galileo's inclined plane and water clock, to scale", "".join(parts))
