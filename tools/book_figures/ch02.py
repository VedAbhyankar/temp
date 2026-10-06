"""Chapter 2's figures, "Falling": Galileo's distances on folio 107v with the law of squares
fitted, the odd numbers under a straight speed line, forward Euler's steps beside the
calculator, its first-order error, and the landing's proven window at each step size.

Each function returns one SVG element as text, for {{svg:ch02.NAME}}. Every motion is the
engine's (Particle1D.step, closed_form, a preset's scene run); every datum is copied from
the source named beside it.
"""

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
    g = decimal("9.8", METRE_PER_SECOND_SQUARED)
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
        body.append(text(frame.x(n - 0.5), frame.y(v1 / 4) + 18, f"{2 * n - 1} × 4.9", "middle", "ink-2", 10))
    body.append(line(frame, [(0, 0), (4.3, 9.8 * 4.3)], "truth", 2.0))
    body.append(text(frame.x(3.0), frame.y(36), "v = g t", "end", "truth", 11))
    return svg(500, 300, "Distances fallen in successive seconds, as areas under the speed line", "".join(body))


# --- forward Euler beside the calculator ----------------------------------------------------------


def _drop(dt_text, steps, height="20", pull="-9.8"):
    """A body let go from rest at `height`, stepped by forward Euler: (t, x, radius, the
    calculator's x) at the start and after each step."""
    g = decimal(pull, METRE_PER_SECOND_SQUARED)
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
    g = decimal("-9.8", METRE_PER_SECOND_SQUARED)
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
    body.append(key(300, 48, [("truth", "the calculator, 20 − 4.9 t² m"),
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
    return rows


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
        star = (dt + math.sqrt(dt * dt + 8 * 20 / 9.8)) / 2
        body.append(segment(frame.x(star), frame.y(y - 0.32), frame.x(star), frame.y(y + 0.32), "refuse", 1.6))
        body.append(text(frame.left - 8, frame.y(y) + 4, f"dt = {dt:g} s", "end", "ink-2", 10))
    body.append(text(frame.x(exact) + 5, frame.top + 12, "2.0203 s", "start", "truth", 10))
    body.append(key(330, 150, [("range", "noticed", "dot"), ("range", "proven window", "band"),
                               ("refuse", "t*, the end of Euler's fall")]))  # fmt: skip
    return svg(510, 290, "The dropped ball's landing window at six step sizes", "".join(body))
