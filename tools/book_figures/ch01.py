"""Chapter 1's figures, "Numbers that know their own error": each drawn from the engine's
own arithmetic (engine/tier0_kinematics_scalar/quantity.py) or from a source's printed
figures, cited where they are held.

Each function returns one SVG element as text, for {{svg:ch01.NAME}}.
"""

import math
from fractions import Fraction

from book_figures.ch0_marks import (
    Frame,
    arrow,
    band,
    bar,
    clipped,
    decades,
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
from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    SECOND,
    Quantity,
    decimal,
)
from simulation.data import Source, compare, measured

# --- the Patriot's clock (GAO/IMTEC-92-26) -------------------------------------------------

GAO = Source(
    "U.S. General Accounting Office, 'Patriot Missile Defense: Software Problem Led to "
    "System Failure at Dhahran, Saudi Arabia', report GAO/IMTEC-92-26, 4 February 1992",
    where="Appendix II, 'Effect of Extended Run Time on Patriot Operation', p. 15",
    url="https://www-users.cse.umn.edu/~arnold/disasters/GAO-IMTEC-92-96.pdf",
)
# (hours of continuous operation, the time's inaccuracy in s, the range gate's shift in m),
# as Appendix II prints them.
GAO_TABLE = (
    (0, "0", "0"),
    (1, "0.0034", "7"),
    (8, "0.0275", "55"),
    (20, "0.0687", "137"),
    (48, "0.1648", "330"),
    (72, "0.2472", "494"),
    (100, "0.3433", "687"),
)


def _chopped_tenth():
    """0.1 cut after 23 binary places, as a 24-bit register held it: 0.1 x (1 - 2^-20)."""
    return Fraction(math.floor(Fraction(1, 10) * 2**23), 2**23)


def patriot_clock():
    """The GAO's table of the time's inaccuracy against hours of running, beside the line
    n x (1/10 - the chopped tenth) worked in exact fractions."""
    lost = Fraction(1, 10) - _chopped_tenth()  # per tenth of a second
    frame = Frame(64, 30, 470, 220, (0, 105), (0, 0.4))
    body = [frame.axes(ticks(0, 100, 20), ticks(0, 0.4, 0.1, digits=1),
                       "hours of continuous running", "time lost, s")]  # fmt: skip
    body.append(shade(frame, 20, 105, 0, 0.4, "refuse", 0.08))
    body.append(text(frame.x(58), frame.y(0.06), "beyond about 20 h the Scud", ink="refuse"))
    body.append(text(frame.x(58), frame.y(0.06) + 14, "falls outside the range gate", ink="refuse"))
    model = [(h, float(lost * h * 36000)) for h in range(0, 106, 5)]
    body.append(line(frame, model, "truth", 1.6))
    points = [(h, float(s)) for h, s, _ in GAO_TABLE]
    body.append(dots(frame, points, "range", 3.6))
    for h, s, shift in GAO_TABLE[2:]:
        body.append(text(frame.x(h) + 7, frame.y(float(s)) + 14, f"{shift} m", "start", "ink-2", 10))
    body.append(key(78, 48, [("range", "the GAO's figures, each with the gate's shift", "dot"),
                             ("truth", "n tenths x 0.1 x 2⁻²⁰ s, worked exactly")]))  # fmt: skip
    return svg(560, 290, "Time lost by the Patriot's clock against hours of running", "".join(body))


# --- three clocks counting tenths of a second -----------------------------------------------

_CHECKS = (10, 30, 100, 300, 1000, 3000, 10**4, 3 * 10**4, 10**5, 3 * 10**5, 10**6, 3_600_000)


def _three_clocks():
    """At each checkpoint n: (n, the summed float's error, the engine's product error,
    the engine's radius, the 24-bit register's error), each in seconds, exact."""
    dt = decimal("0.1", SECOND)
    lost = Fraction(1, 10) - _chopped_tenth()
    rows, total, at = [], 0.0, 0
    for n in range(1, _CHECKS[-1] + 1):
        total += 0.1
        if n == _CHECKS[at]:
            exact = Fraction(n, 10)
            product = n * dt
            rows.append((
                n,
                abs(float(Fraction(total) - exact)),
                abs(float(Fraction(product.value) - exact)),
                product.radius,
                float(lost * n),
            ))  # fmt: skip
            at += 1
    return rows


def three_clocks():
    """Three ways to count n tenths of a second, the size of each one's error on log
    scales: the Patriot's register, a float added to itself, and the engine's clock,
    n x dt, whose error is zero at every checkpoint and whose range is drawn."""
    rows = _three_clocks()
    frame = Frame(70, 26, 450, 250, (10, 1e7), (1e-19, 1.0), xlog=True, ylog=True)
    body = [frame.axes(decades(1, 7), decades(-18, 0, 3), "tenths counted, n", "error, s")]
    xs = [r[0] for r in rows]
    marks = [
        band(frame, xs, [1e-19] * len(xs), [r[3] for r in rows], "range", 0.14),
        line(frame, [(r[0], r[4]) for r in rows], "refuse", 2.0),
        line(frame, [(r[0], r[1]) for r in rows if r[1] > 0], "truth", 2.0),
        dots(frame, [(r[0], r[1]) for r in rows if r[1] > 0], "truth", 2.8),
    ]
    body.append(clipped(frame, "ch01-clocks", "".join(marks)))
    last = rows[-1]
    body.append(text(frame.x(3e6) - 4, frame.y(last[4]) - 8, "0.3433 s", "end", "refuse", 10))
    body.append(text(frame.x(3e6) - 4, frame.y(last[1]) - 8, number(last[1], 2) + " s", "end", "truth", 10))
    body.append(text(frame.x(3e6) - 4, frame.y(last[3]) + 15, "± " + number(last[3], 2) + " s", "end", "range", 10))
    body.append(key(84, 44, [
        ("refuse", "24-bit register: n x chopped 0.1"),
        ("truth", "binary64, 0.1 added n times", "dot"),
        ("range", "engine: n x decimal(\"0.1\"), its range", "band"),
    ]))  # fmt: skip
    return svg(540, 316, "The errors of three clocks counting tenths of a second", "".join(body))


# --- the binary64 numbers near one tenth --------------------------------------------------------


def near_one_tenth():
    """The binary64 numbers either side of 1/10, the exact tenth among them, and the range
    decimal("0.1") gives: every value drawn in units of 10^-18 s from 1/10, exactly."""
    tenth = Fraction(1, 10)
    nearest = 0.1
    below = math.nextafter(nearest, 0.0)
    above = math.nextafter(nearest, 1.0)
    dt = decimal("0.1", SECOND)
    scale = Fraction(10) ** 18
    place = lambda v: float((Fraction(v) - tenth) * scale)  # noqa: E731
    frame = Frame(30, 40, 500, 60, (-22, 26), (0, 1))
    body = [title(30, 20, "binary64 numbers near 1/10, in units of 10⁻¹⁸ from it")]
    y = frame.y(0.5)
    body.append(segment(frame.x(-22), y, frame.x(26), y, "ink-3", 1.2))
    for value, words in ((below, "next below"), (nearest, "0.1 as stored"), (above, "next above")):
        x = frame.x(place(value))
        body.append(segment(x, y - 10, x, y + 10, "ink", 1.6))
        body.append(text(x, y + 26, words, "middle", "ink-2", 10))
        body.append(text(x, y + 39, f"{place(value):+.2f}".replace("-", "−"), "middle", "ink-3", 10))
    radius = float(Fraction(dt.radius) * scale)
    low, high = place(nearest) - radius, place(nearest) + radius
    body.append(shade(frame, low, high, 0.2, 0.8, "range", 0.2))
    body.append(segment(frame.x(low), frame.y(0.8), frame.x(high), frame.y(0.8), "range", 2))
    body.append(text(frame.x(place(nearest)), frame.y(0.8) - 10,
                     f"decimal(\"0.1\"): ± {radius:.2f}", "middle", "range", 10))  # fmt: skip
    x0 = frame.x(0)
    body.append(arrow(x0, y + 58, 0, -54, "truth", 1.6, 6))
    body.append(text(x0, y + 70, "1/10, exact", "middle", "truth", 10))
    return svg(560, 180, "The binary64 numbers either side of one tenth", "".join(body))


# --- the radius of a product, as an area ---------------------------------------------------------


def product_rectangle():
    """The product of a = 3 ± 0.4 and b = 2 ± 0.3 as a rectangle: ab, and the strips
    |a| r_b, |b| r_a and r_a r_b that the radius formula adds, checked by the engine."""
    a = Quantity(3.0, DIMENSIONLESS, 0.4)
    b = Quantity(2.0, DIMENSIONLESS, 0.3)
    p = a * b
    s = 70.0  # pixels per unit
    ox, oy = 60.0, 250.0
    w, h = a.value * s, b.value * s
    ra, rb = a.radius * s, b.radius * s
    parts = [
        f'<rect x="{ox:.1f}" y="{oy - h:.1f}" width="{w:.1f}" height="{h:.1f}" '
        'style="fill:var(--wash, #eef3fb);stroke:var(--ink-3);stroke-width:1"/>',
        f'<rect x="{ox + w:.1f}" y="{oy - h:.1f}" width="{ra:.1f}" height="{h:.1f}" '
        'style="fill:var(--range);fill-opacity:0.28;stroke:var(--range);stroke-width:1"/>',
        f'<rect x="{ox:.1f}" y="{oy - h - rb:.1f}" width="{w:.1f}" height="{rb:.1f}" '
        'style="fill:var(--range);fill-opacity:0.28;stroke:var(--range);stroke-width:1"/>',
        f'<rect x="{ox + w:.1f}" y="{oy - h - rb:.1f}" width="{ra:.1f}" height="{rb:.1f}" '
        'style="fill:var(--truth);fill-opacity:0.35;stroke:var(--truth);stroke-width:1"/>',
    ]
    parts.append(text(ox + w / 2, oy - h / 2, "ab = 6", "middle", "ink", 13))
    parts.append(text(ox + w + ra + 8, oy - h / 2, "b·r_a = 0.8", "start", "range", 11))
    parts.append(text(ox + w / 2, oy - h - rb - 8, "a·r_b = 0.9", "middle", "range", 11))
    parts.append(text(ox + w + ra + 8, oy - h - rb + 4, "r_a·r_b = 0.12", "start", "truth", 11))
    parts.append(text(ox + w / 2, oy + 18, "a = 3", "middle", "ink-2", 11))
    parts.append(text(ox + w + ra / 2, oy + 18, "r_a", "middle", "range", 11))
    parts.append(text(ox - 8, oy - h / 2, "b = 2", "end", "ink-2", 11))
    parts.append(text(ox - 8, oy - h - rb / 2 + 4, "r_b", "end", "range", 11))
    lines = [
        f"the engine: a × b = {p.value:g} ± {p.radius:.6g}",
        "the widest exact product: 3.4 × 2.3 = 7.82, and 7.82 − 6 = 0.8 + 0.9 + 0.12",
        f"the radius's own rounding, moved up, adds {number(p.radius - 1.82, 2)} more",
    ]
    for i, words in enumerate(lines):
        parts.append(text(60, 300 + 17 * i, words, "start", "ink-2", 11))
    return svg(560, 390, "The radius of a product drawn as the area of strips", "".join(parts))


# --- the verdicts, in standard uncertainties -------------------------------------------------------


def verdicts():
    """The rule docs/DATA.md states (A0.40), drawn in units of a measurement's standard
    uncertainty: three predictions' proven ranges, each judged by simulation.data.compare."""
    source = Source("an illustration of the rule, in units of sigma; no measured figure")
    unit = measured("a measured value", "0", "1", DIMENSIONLESS, source)
    cases = (("1.2", "0.6"), ("3.9", "0.5"), ("7.0", "0.8"))
    frame = Frame(30, 34, 500, 120, (-8.5, 8.5), (0, 3.4))
    body = [frame.axes(ticks(-8, 8, 1), [], "prediction − measured value, in standard uncertainties σ")]
    body.append(shade(frame, -3, 3, 0, 3.4, "pass", 0.10))
    body.append(shade(frame, 3, 5, 0, 3.4, "refuse", 0.10))
    body.append(shade(frame, -5, -3, 0, 3.4, "refuse", 0.10))
    body.append(shade(frame, 5, 8.5, 0, 3.4, "truth", 0.07))
    body.append(shade(frame, -8.5, -5, 0, 3.4, "truth", 0.07))
    body.append(text(frame.x(0), frame.y(3.4) - 6, "agrees", "middle", "pass", 10))
    body.append(text(frame.x(4), frame.y(3.4) - 6, "tension", "middle", "refuse", 10))
    body.append(text(frame.x(-4), frame.y(3.4) - 6, "tension", "middle", "refuse", 10))
    body.append(text(frame.x(7.0), frame.y(3.4) - 6, "disagrees", "middle", "truth", 10))
    body.append(text(frame.x(-7.0), frame.y(3.4) - 6, "disagrees", "middle", "truth", 10))
    body.append(segment(frame.x(0), frame.y(0), frame.x(0), frame.y(3.4), "ink", 1.4, "4 3"))
    for row, (value, radius) in enumerate(cases, start=1):
        prediction = Quantity(float(value), DIMENSIONLESS, float(radius))
        verdict = compare("a theory", prediction, unit)
        y = 3.4 - row * 0.85
        body.append(segment(frame.x(prediction.lower), frame.y(y), frame.x(prediction.upper),
                            frame.y(y), "range", 3))  # fmt: skip
        body.append(text(frame.x(prediction.lower) - 6, frame.y(y) + 4,
                         f"{verdict.verdict}: least {verdict.least:.1f}σ", "end", "ink-2", 10))  # fmt: skip
    return svg(560, 200, "Agreement, tension and disagreement in standard uncertainties", "".join(body))


# --- the Mars Climate Orbiter's periapsis ------------------------------------------------------------

MCO = Source(
    "Mars Climate Orbiter Mishap Investigation Board, Phase I Report, NASA, 10 November 1999",
    where="the first periapsis altitudes predicted before orbit insertion, the minimum "
    "considered survivable, and the reconstruction with the small forces corrected",
    url="https://llis.nasa.gov/llis_lib/pdf/1009464main1_0641-mr.pdf",
)
# (what the figure is, its altitude in km, low and high), as the report prints them.
MCO_ALTITUDES = (
    ("aimed for by the last correction", 226, 226),
    ("orbit determination, the week before", 150, 170),
    ("an hour before orbit insertion", 110, 110),
    ("lowest the craft could survive", 80, 80),
    ("reconstructed, impulses in N·s", 57, 57),
)


def mco_periapsis():
    """The first periapsis altitudes the Phase I report gives, as horizontal bars; the
    week before insertion it gives a range, 150 to 170 km."""
    frame = Frame(250, 20, 280, 150, (0, 240), (0, 5))
    body = [frame.axes(ticks(0, 240, 40), [], "altitude of the first periapsis, km")]
    for i, (words, low, high) in enumerate(MCO_ALTITUDES):
        y = 4.5 - i
        ink = "refuse" if low == 80 else ("truth" if low == 57 else "range")
        body.append(segment(frame.x(0), frame.y(y), frame.x(low), frame.y(y), ink, 9))
        if high > low:
            body.append(segment(frame.x(low), frame.y(y), frame.x(high), frame.y(y), ink, 9, opacity=0.4))
        shown = f"{low} to {high} km" if high > low else f"{low} km"
        body.append(text(frame.x(high) + 6, frame.y(y) + 4, shown, "start", ink, 10))
        body.append(text(244, frame.y(y) + 4, words, "end", "ink-2", 10))
    body.append(segment(frame.x(80), frame.y(0), frame.x(80), frame.y(5), "refuse", 1, "4 3"))
    return svg(560, 210, "Mars Climate Orbiter: predicted and reconstructed periapsis", "".join(body))


# --- Interlude A: the spacing of the binary64 numbers, and three ways to sum ------------------------


def ia_spacing():
    """The spacing of the binary64 numbers, ulp(x), against x from 1/8 to 8 on logarithmic
    scales: a staircase that doubles at each power of two, under the line 2u|x|."""
    frame = Frame(76, 26, 420, 220, (0.1, 10.0), (1e-17, 4e-15), xlog=True, ylog=True)
    xt = [(0.125, "1/8"), (0.5, "1/2"), (1.0, "1"), (2.0, "2"), (8.0, "8")]
    yt = [(1e-16, "10⁻¹⁶"), (1e-15, "10⁻¹⁵")]
    body = [frame.axes(xt, yt, "x", "spacing at x")]
    stairs = []
    for k in range(-4, 4):
        low, high = 2.0**k, 2.0 ** (k + 1)
        stairs += [(max(low, 0.1), math.ulp(low)), (min(high, 10.0), math.ulp(low))]
    body.append(line(frame, stairs, "range", 2.0))
    u = 2.0**-53
    body.append(line(frame, [(0.1, 2 * u * 0.1), (10.0, 2 * u * 10.0)], "truth", 1.4, "5 4"))
    body.append(line(frame, [(0.1, u * 0.1), (10.0, u * 10.0)], "truth", 1.4, "2 3"))
    body.append(text(frame.x(1.0) + 6, frame.y(math.ulp(1.0)) - 6, "ulp(1) = 2⁻⁵² = 2.2 × 10⁻¹⁶", "start", "range", 10))
    body.append(key(90, 46, [("range", "ulp(x), the spacing"), ("truth", "2u|x|", "dash"), ("truth", "u|x|, u = 2⁻⁵³")]))
    return svg(520, 290, "The spacing of binary64 numbers against their size", "".join(body))


_SUM_CHECKS = (10, 30, 100, 300, 1000, 3000, 10**4, 3 * 10**4, 10**5)


def ia_summation_rows():
    """Adding 0.1 n times: (n, the float sum's error, Kahan's compensated sum's error, the
    engine's radius for decimal("0.1") added n times, whether its range holds n/10)."""
    rows, total, kahan, carry, engine, at = [], 0.0, 0.0, 0.0, decimal("0.1", DIMENSIONLESS), 0
    step = engine
    for n in range(1, _SUM_CHECKS[-1] + 1):
        total += 0.1
        y = 0.1 - carry
        t = kahan + y
        carry = (t - kahan) - y
        kahan = t
        if n > 1:
            engine = engine + step
        if n == _SUM_CHECKS[at]:
            exact = Fraction(n, 10)
            holds = abs(Fraction(engine.value) - exact) <= Fraction(engine.radius)
            rows.append((n, abs(float(Fraction(total) - exact)), abs(float(Fraction(kahan) - exact)),
                         engine.radius, holds))  # fmt: skip
            at += 1
    return rows


def ia_summation():
    """The error of three sums of n tenths against n on logarithmic scales: plain binary64,
    Kahan's compensated sum, and the engine's proven radius."""
    rows = ia_summation_rows()
    frame = Frame(76, 26, 420, 230, (5, 2e5), (1e-18, 1e-9), xlog=True, ylog=True)
    body = [frame.axes(decades(1, 5), decades(-18, -9, 3), "tenths added, n", "error, or radius")]
    marks = [
        line(frame, [(r[0], r[3]) for r in rows], "range", 2.0),
        line(frame, [(r[0], r[1]) for r in rows if r[1] > 0], "truth", 2.0),
        dots(frame, [(r[0], r[1]) for r in rows if r[1] > 0], "truth", 2.8),
        dots(frame, [(r[0], max(r[2], 2e-18)) for r in rows], "refuse", 3.0),
    ]
    body.append(clipped(frame, "ia-summation", "".join(marks)))
    last = rows[-1]
    body.append(text(frame.x(1e5) - 4, frame.y(last[3]) - 8, "± " + number(last[3], 2), "end", "range", 10))
    body.append(text(frame.x(1e5) - 4, frame.y(last[1]) + 15, number(last[1], 2), "end", "truth", 10))
    body.append(key(90, 46, [("range", "the engine's radius, a proven bound"),
                             ("truth", "binary64, 0.1 added n times", "dot"),
                             ("refuse", "Kahan's compensated sum", "dot")]))  # fmt: skip
    return svg(520, 300, "Three sums of tenths and their errors", "".join(body))
