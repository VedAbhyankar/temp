"""Chapter 1's figures, "Numbers that know their own error": each drawn from the engine's
own arithmetic (mathematics/core/quantity.py) or from a source's printed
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
    superscript,
    svg,
    text,
    ticks,
    title,
)
from mathematics.core.quantity import DIMENSIONLESS, SECOND, Quantity, decimal
from simulation.epistemic.data import Source, compare, measured

# --- the Patriot's clock (GAO/IMTEC-92-26) -------------------------------------------------

# The GAO's figures are the record PATRIOT, simulation/datasets/patriot.py.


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
    from simulation.datasets.patriot import GAO_TABLE as PRINTED  # the record, as Appendix II prints it

    printed = [(int(h), s, shift) for h, s, shift in PRINTED]
    points = [(h, float(s)) for h, s, _ in printed]
    body.append(dots(frame, points, "range", 3.6))
    for h, s, shift in printed[1:]:
        body.append(text(frame.x(h) - 6, frame.y(float(s)) - 8, f"{shift} m", "end", "ink-2", 10))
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
    # the axis runs to 10³ s, so the key above the register's line crosses none of the lines
    frame = Frame(70, 26, 450, 250, (10, 1e7), (1e-19, 1e3), xlog=True, ylog=True)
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
    body.append(key(84, 40, [
        ("refuse", "24-bit register: n × chopped 0.1"),
        ("truth", "binary64, 0.1 added n times", "dot"),
        ("range", "n × 0.1 as a quantity, its range", "band"),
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
                     f"the range of the decimal 0.1: ± {radius:.2f}", "middle", "range", 10))  # fmt: skip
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
        f"as quantities: a × b = [{p.lower:.4g}, {p.upper:.4g}], written {p}",
        "greatest corner: 3.4 × 2.3 = 6 + 0.9 + 0.8 + 0.12 = 7.82",
        "least corner: 2.6 × 1.7 = 6 − 0.9 − 0.8 + 0.12 = 4.42",
    ]
    for i, words in enumerate(lines):
        parts.append(text(60, 300 + 17 * i, words, "start", "ink-2", 11))
    drawn = "".join(parts)
    for name in "ab":  # the radii r_a and r_b, their letters set as subscripts
        drawn = drawn.replace(f"r_{name}", f'r<tspan baseline-shift="sub" font-size="8">{name}</tspan>')
    return svg(560, 360, "The radius of a product drawn as the area of strips", drawn)


# --- the verdicts, in standard uncertainties -------------------------------------------------------


def verdicts():
    """The rule docs/guides/data.md states (A0.40), drawn in units of a measurement's standard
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
        words = f"{verdict.verdict}: least {verdict.least:.1f}σ"
        if prediction.lower > 5:  # near the right edge: the label ends at the bar's upper end
            body.append(text(frame.x(prediction.upper), frame.y(y) - 8, words, "end", "ink-2", 10))
        else:  # the label starts at the bar's lower end, clear of the zero line
            body.append(text(frame.x(prediction.lower), frame.y(y) - 8, words, "start", "ink-2", 10))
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
    frame = Frame(250, 20, 260, 150, (0, 290), (0, 5))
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
    # the line stops above the bottom bar, so it does not run through that bar's "57 km"
    body.append(segment(frame.x(80), frame.y(1.0), frame.x(80), frame.y(5), "refuse", 1, "4 3"))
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


# --- pictures of numbers: the line, its ticks, the log scale, the binary ruler ---------------------
#
# Every position drawn below is worked out as the book is built, in exact fractions or by
# the engine's own decimal(); the drawings place the numbers and compute nothing else.

G_TEXT = "9.80665"  # the standard acceleration of gravity, m/s², exact by definition (NIST SP 811)
G_EXACT = Fraction(980665, 100000)


def _rule(x0, x1, y, ink="ink-3", width=1.2):
    return segment(x0, y, x1, y, ink, width)


def _tick(x, y, size, ink="ink", width=1.2):
    return segment(x, y - size, x, y + size, ink, width)


def _disc(x, y, ink, filled=True, r=3.4):
    fill = f"var(--{ink})" if filled else "var(--paper, #fff)"
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" style="fill:{fill};stroke:var(--{ink});stroke-width:1.2"/>'


def number_line():
    """The line from 0 to 3 with the range Sunaga reads in the numeral 1.4, [1.4, 1.5], and
    a magnified stretch with the range of the rounded numeral 1.414, [1.4135, 1.4145],
    each holding the square root of 2."""
    root2 = math.sqrt(2.0)
    body = []
    top = Frame(30, 30, 500, 40, (0, 3), (0, 1))
    y = top.y(0.5)
    body.append(_rule(top.x(0), top.x(3), y))
    for k in range(4):
        body.append(_tick(top.x(k), y, 7))
        body.append(text(top.x(k), y + 22, str(k), "middle", "ink-2", 11))
    for k in range(1, 30):
        if k % 10:
            body.append(_tick(top.x(k / 10), y, 3, "ink-3", 1))
    body.append(shade(top, 1.4, 1.5, 0.2, 0.8, "range", 0.25))
    body.append(segment(top.x(1.4), y - 12, top.x(1.5), y - 12, "range", 2.4))
    body.append(text(top.x(1.45), y - 18, "the numeral 1.4 read as [1.4, 1.5]", "middle", "range", 10))
    body.append(segment(top.x(root2), y - 6, top.x(root2), y + 6, "truth", 2))
    body.append(text(top.x(root2) - 4, y + 22, "√2", "end", "truth", 11))
    low = Frame(30, 140, 500, 40, (1.4130, 1.4150), (0, 1))
    y2 = low.y(0.5)
    body.append(segment(top.x(1.4), y + 8, low.x(1.4130), y2 - 24, "ink-3", 0.8, "3 3"))
    body.append(segment(top.x(1.5), y + 8, low.x(1.4150), y2 - 24, "ink-3", 0.8, "3 3"))
    body.append(_rule(low.x(1.4130), low.x(1.4150), y2))
    for k in range(21):
        v = 1.4130 + k * 0.0001
        big = k % 5 == 0
        body.append(_tick(low.x(v), y2, 6 if big else 3, "ink" if big else "ink-3", 1))
        if big:
            body.append(text(low.x(v), y2 + 22, f"{v:.4f}", "middle", "ink-2", 10))
    body.append(shade(low, 1.4135, 1.4145, 0.2, 0.8, "range", 0.25))
    body.append(segment(low.x(1.4135), y2 - 12, low.x(1.4145), y2 - 12, "range", 2.4))
    body.append(text(low.x(1.4140), y2 - 18, "the rounded numeral 1.414 read as [1.4135, 1.4145]", "middle", "range", 10))
    body.append(segment(low.x(root2), y2 - 6, low.x(root2), y2 + 6, "truth", 2))
    body.append(text(low.x(root2) + 4, y2 + 36, f"√2 = {root2:.10f}…", "start", "truth", 10))
    return svg(560, 214, "A range drawn on the number line, and magnified", "".join(body))


def fraction_ticks():
    """The fractions k/q between 0 and 1 for q = 2, 3, 4, 5, 8 and 10, each row a ruler of
    spacing 1/q, with 1/10 marked on each: filled where it is a tick of the row."""
    rows = (2, 3, 4, 5, 8, 10)
    frame = Frame(100, 20, 430, 6 * 30, (0, 1), (0, len(rows)))
    body = []
    for i, q in enumerate(rows):
        y = frame.top + 15 + 30 * i
        body.append(_rule(frame.x(0), frame.x(1), y))
        body.append(text(frame.left - 10, y + 4, f"spacing 1/{q}", "end", "ink-2", 10))
        for k in range(q + 1):
            body.append(_tick(frame.x(k / q), y, 6 if k in (0, q) else 4, "ink", 1.2))
        on_a_tick = (Fraction(1, 10) * q).denominator == 1
        body.append(_disc(frame.x(0.1), y, "truth", on_a_tick))
    y = frame.top + 15 + 30 * len(rows)
    for v, words, ink in ((0, "0", "ink-2"), (0.1, "1/10", "truth"), (1, "1", "ink-2")):
        body.append(text(frame.x(v), y, words, "middle", ink, 10))
    return svg(560, 224, "Fractions as tick marks: rulers of spacing 1/q", "".join(body))


def log_scale():
    """A logarithmic axis from 10⁻¹² to 10², on which G, 0.1 and g are placed by their
    common logarithms; the decade from 1 to 10 magnified, with g read at 0.9915 of it."""
    body = []
    frame = Frame(40, 30, 480, 40, (1e-12, 1e2), (0, 1), xlog=True)
    y = frame.y(0.5)
    body.append(_rule(frame.x(1e-12), frame.x(1e2), y))
    for k in range(-12, 3):
        body.append(_tick(frame.x(10.0**k), y, 6 if k % 2 == 0 else 3))
        if k % 2 == 0:
            body.append(text(frame.x(10.0**k), y + 22, "10" + superscript(k), "middle", "ink-2", 10))
    for value, words in ((6.6743e-11, "G = 6.674 × 10⁻¹¹"), (0.1, "0.1"), (9.80665, "g")):
        body.append(_disc(frame.x(value), y, "truth"))
        body.append(text(frame.x(value), y - 12, words, "middle", "truth", 10))
    zoom = Frame(40, 130, 480, 40, (1, 10), (0, 1), xlog=True)
    y2 = zoom.y(0.5)
    body.append(segment(frame.x(1), y + 28, zoom.x(1), y2 - 24, "ink-3", 0.8, "3 3"))
    body.append(segment(frame.x(10), y + 28, zoom.x(10), y2 - 24, "ink-3", 0.8, "3 3"))
    body.append(_rule(zoom.x(1), zoom.x(10), y2))
    for k in range(1, 11):
        body.append(_tick(zoom.x(k), y2, 6))
        body.append(text(zoom.x(k), y2 + 22, str(k), "middle", "ink-2", 10))
    for k in range(10, 100):
        if k % 10:
            body.append(_tick(zoom.x(k / 10), y2, 2.5, "ink-3", 0.8))
    g = float(G_EXACT)
    body.append(_disc(zoom.x(g), y2, "truth"))
    body.append(text(zoom.x(g), y2 - 12, f"g at log₁₀ 9.80665 = {math.log10(g):.4f} of the decade", "end", "truth", 10))
    body.append(text(zoom.x(1), y2 + 42, "equal lengths are equal ratios: 1 to 2 is as long as 5 to 10", "start", "ink-2", 10))
    return svg(560, 226, "A logarithmic scale, and its decade from 1 to 10", "".join(body))


def binary_ruler():
    """The ruler from 0 to 1 whose ticks halve: halves, quarters, eighths, … to 1/64, each
    level's ticks half as tall as the last; with 1/10 on it and its binary approximations
    cut after 4, 5, 8 and 23 places, worked exactly."""
    frame = Frame(30, 30, 500, 120, (0, 1), (0, 1))
    base = frame.top + 110
    body = [_rule(frame.x(0), frame.x(1), base, "ink", 1.4)]
    for level in range(0, 7):
        height = 90 if level == 0 else 80 / 2**level
        for k in range(2**level + 1):
            if level and k % 2 == 0:
                continue
            x = frame.x(k / 2**level)
            body.append(segment(x, base, x, base - height, "ink", 1.2 if level < 3 else 0.9))
    for v, words in ((0, "0"), (0.25, "0.01₂"), (0.5, "0.1₂ = ½"), (0.75, "0.11₂"), (1, "1")):
        body.append(text(frame.x(v), base + 16, words, "middle", "ink-2", 10))
    body.append(segment(frame.x(0.1), base + 4, frame.x(0.1), base - 96, "truth", 1.6, "4 3"))
    body.append(text(frame.x(0.1) + 4, base - 98, "1/10 falls between ticks at every level", "start", "truth", 10))
    for i, places in enumerate((4, 5, 8, 23)):
        count = math.floor(Fraction(1, 10) * 2**places)  # whole ticks of 2^-places below 1/10
        bits = format(count, f"0{places}b")
        words = f"{places} places: 0.{bits}₂ = {count}/2{superscript(places)} = {count / 2**places:.10g}"
        body.append(text(30, base + 40 + 15 * i, words, "start", "ink-2", 10))
    return svg(560, 248, "The binary ruler: ticks that halve, and one tenth on it", "".join(body))


def binades():
    """The numbers of a toy binary format with three significant bits, from 0 to 4: four to
    each binade [2^e, 2^(e+1)), the gap doubling from one binade to the next, and the
    subnormal numbers below 1/4 at the gap of the binade above them, down to 0."""
    frame = Frame(30, 30, 500, 60, (0, 4), (0, 1))
    y = frame.y(0.5)
    body = [_rule(frame.x(0), frame.x(4), y)]
    marks = [(Fraction(m, 4) * Fraction(2) ** e, "range") for e in range(-2, 2) for m in range(4, 8)]
    marks += [(Fraction(m, 16), "refuse") for m in range(4)] + [(Fraction(4), "range")]
    for v, ink in marks:
        body.append(segment(frame.x(float(v)), y - 9, frame.x(float(v)), y + 9, ink, 1.6))
    for v, words in ((0, "0"), (0.25, "¼"), (0.5, "½"), (1, "1"), (2, "2"), (4, "4")):
        body.append(text(frame.x(v), y + 24, words, "middle", "ink-2", 11))
    for a, b, gap in ((0.5, 1, "⅛"), (1, 2, "¼"), (2, 4, "½")):
        body.append(text(frame.x((a + b) / 2), y - 16, f"gap {gap}", "middle", "range", 10))
    body.append(text(frame.x(0.25), y - 16, "gap 1/16", "middle", "ink-2", 10))
    body.append(key(40, 140, [("range", "normal: 1.b₁b₂₍₂₎ × 2ᵉ, three significant bits"),
                              ("refuse", "subnormal: 0.b₁b₂₍₂₎ × 2⁻², the last gap carried to 0")]))  # fmt: skip
    return svg(560, 184, "A toy binary format: a gap that doubles binade by binade", "".join(body))


def g_bits():
    """The 64 bits of the binary64 number nearest 9.80665, read from the machine: the sign,
    the 11 bits of the exponent (1026, so 2³) and the 52 stored bits of the significand."""
    import struct
    from decimal import Decimal

    word = struct.unpack(">Q", struct.pack(">d", float(G_EXACT)))[0]
    bits = format(word, "064b")
    cell, left, top = 8.0, 24.0, 40.0
    body = []
    for i, b in enumerate(bits):
        kind = "truth" if i == 0 else ("refuse" if i < 12 else "range")
        x = left + i * cell
        body.append(f'<rect x="{x:.1f}" y="{top:.1f}" width="{cell - 1:.1f}" height="18" '
                    f'style="fill:var(--{kind});fill-opacity:{0.6 if b == "1" else 0.1}"/>')  # fmt: skip
        body.append(text(x + (cell - 1) / 2, top + 13, b, "middle", "ink", 8))
    body.append(text(left, top - 8, "sign", "start", "truth", 10))
    body.append(text(left + 1 * cell, top + 34, "exponent 10000000010₂ = 1026, so 2¹⁰²⁶⁻¹⁰²³ = 2³", "start", "refuse", 10))
    body.append(text(left + 12 * cell, top - 8, "the significand's 52 stored bits; its leading 1 is implied", "start", "range", 10))
    significand = int("1" + bits[12:], 2)
    body.append(text(left, top + 62, f"value = {significand} × 2⁻⁴⁹", "start", "ink-2", 10))
    body.append(text(left, top + 78, f"= {Decimal(float(G_EXACT))}", "start", "ink-2", 10))
    return svg(560, 132, "The 64 bits of the binary64 number nearest 9.80665", "".join(body))


def four_ways():
    """9.80665 m/s² as four objects on one magnified line, in units of 10⁻¹⁶ m/s² from the
    exact value: the real number, the binary64 numbers either side of it, and the range of
    decimal("9.80665"), the engine's numbers worked in exact fractions."""
    from mathematics.core.quantity import METRE_PER_SECOND_SQUARED

    q = decimal(G_TEXT, METRE_PER_SECOND_SQUARED)
    stored = float(G_EXACT)
    below, above = math.nextafter(stored, 0.0), math.nextafter(stored, 20.0)
    scale = Fraction(10) ** 16
    place = lambda v: float((Fraction(v) - G_EXACT) * scale)  # noqa: E731
    frame = Frame(30, 40, 500, 60, (-26, 16), (0, 1))
    y = frame.y(0.5)
    body = [title(30, 20, "9.80665 m/s², magnified: units of 10⁻¹⁶ m/s² from the exact value")]
    body.append(_rule(frame.x(-26), frame.x(16), y))
    for value, words in ((below, "binary64 below"), (stored, "fl(9.80665)"), (above, "binary64 above")):
        x = frame.x(place(value))
        body.append(segment(x, y - 10, x, y + 10, "ink", 1.6))
        body.append(text(x, y + 26, words, "middle", "ink-2", 10))
        body.append(text(x, y + 39, f"{place(value):+.2f}".replace("-", "−"), "middle", "ink-3", 10))
    r = float(Fraction(q.radius) * scale)
    low, high = place(q.value) - r, place(q.value) + r
    body.append(shade(frame, low, high, 0.2, 0.8, "range", 0.2))
    body.append(segment(frame.x(low), frame.y(0.85), frame.x(high), frame.y(0.85), "range", 2))
    body.append(text(frame.x(place(q.value)), frame.y(0.85) - 8, "the quantity: from the float below to the float above", "middle", "range", 10))
    x0 = frame.x(0)
    body.append(arrow(x0, y + 60, 0, -56, "truth", 1.6, 6))
    body.append(text(x0, y + 72, "the real 980665/100000, written 9.80665", "middle", "truth", 10))
    return svg(560, 190, "Four representations of 9.80665 on one magnified line", "".join(body))


def archimedes_bounds():
    """Left: a circle between an inscribed and a circumscribed regular hexagon, where
    Archimedes began before doubling the sides four times to 96. Right: the range he proved,
    3 10/71 to 3 1/7, his two 96-gon ratios 6336 : 2017¼ and 14688 : 4673½, and π inside,
    each position worked in exact fractions."""
    body = []
    cx, cy, rad = 90.0, 96.0, 58.0
    body.append(f'<circle cx="{cx}" cy="{cy}" r="{rad}" style="fill:none;stroke:var(--truth);stroke-width:1.6"/>')
    for scale, ink in ((1.0, "range"), (1 / math.cos(math.pi / 6), "refuse")):
        pts = " ".join(
            f"{cx + rad * scale * math.cos(math.pi / 3 * k + math.pi / 6):.1f},"
            f"{cy + rad * scale * math.sin(math.pi / 3 * k + math.pi / 6):.1f}"
            for k in range(6)
        )
        body.append(f'<polygon points="{pts}" style="fill:none;stroke:var(--{ink});stroke-width:1.4"/>')
    body.append(text(cx, cy + rad + 26, "perimeter ÷ diameter:", "middle", "ink-2", 10))
    body.append(text(cx, cy + rad + 40, "3 inside,", "middle", "ink-2", 10))
    body.append(text(cx, cy + rad + 54, "2√3 = 3.46 outside", "middle", "ink-2", 10))
    lo, hi = Fraction(223, 71), Fraction(22, 7)
    inner = Fraction(6336) / Fraction(8069, 4)
    outer = Fraction(14688) / Fraction(9347, 2)
    frame = Frame(200, 30, 330, 130, (3.139, 3.144), (0, 4))
    body.append(frame.axes(ticks(3.139, 3.144, 0.001, digits=3), [], "circumference ÷ diameter"))
    rows = ((3.3, lo, hi, "3 10/71 to 3 1/7", "range"),
            (2.0, inner, outer, "the 96-gons' ratios", "refuse"))  # fmt: skip
    for yv, a, b, words, ink in rows:
        body.append(segment(frame.x(float(a)), frame.y(yv), frame.x(float(b)), frame.y(yv), ink, 3))
        body.append(text(frame.x(3.1391), frame.y(yv) - 8, words, "start", ink, 10))
    body.append(segment(frame.x(math.pi), frame.y(0), frame.x(math.pi), frame.y(3.8), "truth", 1.4, "4 3"))
    body.append(text(frame.x(math.pi) + 4, frame.y(0.7), "π = 3.14159…", "start", "truth", 10))
    return svg(560, 224, "Archimedes's bounds on π, as polygons and as a range", "".join(body))


def nested_root_two():
    """The square root of 2 caught in nested intervals one decimal digit at a time, [1, 2],
    [1.4, 1.5], [1.41, 1.42], [1.414, 1.415], [1.4142, 1.4143], each drawn at the scale that
    gives it the same width, with dashed lines from the tenth of it its child occupies."""
    root2 = Fraction(math.isqrt(2 * 10**40), 10**20)
    body = []
    left, width = 130.0, 390.0
    for k in range(5):
        y = 24 + 34 * k
        unit = Fraction(1, 10**k)
        a = Fraction(math.floor(root2 / unit)) * unit
        body.append(segment(left, y, left + width, y, "range", 3))
        body.append(text(left - 8, y + 4, f"[{float(a):.{k}f}, {float(a + unit):.{k}f}]", "end", "range", 10))
        for j in range(11):
            x = left + width * j / 10
            body.append(segment(x, y - 4, x, y + 4, "ink-3", 1))
        x = left + width * float((root2 - a) / unit)
        body.append(segment(x, y - 8, x, y + 8, "truth", 2))
        if k < 4:
            child = Fraction(math.floor(root2 / (unit / 10))) * (unit / 10)
            x0 = left + width * float((child - a) / unit)
            body.append(segment(x0, y + 5, left, y + 30, "ink-3", 0.7, "3 3"))
            body.append(segment(x0 + width / 10, y + 5, left + width, y + 30, "ink-3", 0.7, "3 3"))
    body.append(text(left + width, 24 + 34 * 5, f"√2 = {float(root2):.12f}…, inside every one", "end", "truth", 10))
    return svg(560, 204, "The square root of 2 in nested decimal intervals", "".join(body))


def _fall_chains():
    """The fall time t = √(2h/g) computed one operation at a time with g = decimal("9.80665"):
    for h = 20 m exact and h = 20 m ± 5 mm, the quantities h, g, 2h, 2h/g and t."""
    from mathematics.core.quantity import METRE, METRE_PER_SECOND_SQUARED
    from mathematics.core.quantity import sqrt as root

    g = decimal(G_TEXT, METRE_PER_SECOND_SQUARED)
    chains = []
    for h in (Quantity(20.0, METRE, 0.0), Quantity(20.0, METRE, 0.005)):
        ratio = (2 * h) / g
        chains.append((h, g, 2 * h, ratio, root(ratio)))
    return chains


def interval_growth():
    """The radius of each quantity on the way to the fall time, for h exact and for h
    measured to ± 5 mm, on a logarithmic scale; a zero radius sits on the floor."""
    chains = _fall_chains()
    steps = ["h", "g", "2h", "2h/g", "t"]
    frame = Frame(80, 24, 440, 200, (-0.5, 4.5), (1e-17, 1e-1), ylog=True)
    body = [frame.axes([(i, s) for i, s in enumerate(steps)], decades(-16, -2, 2), "", "radius, SI units")]
    floor = 1.2e-17
    for chain, ink, dx in ((chains[0], "range", -0.13), (chains[1], "refuse", 0.13)):
        for i, q in enumerate(chain):
            r = q.radius if q.radius > 0 else floor
            body.append(segment(frame.x(i + dx), frame.y(floor), frame.x(i + dx), frame.y(r), ink, 9, opacity=0.65))
            if i == 1 and ink == "refuse":
                continue  # g is the same quantity in both chains; its radius is labelled once
            words = number(q.radius, 2) if q.radius > 0 else "0"
            x = frame.x(i) if i == 1 else frame.x(i + dx)
            body.append(text(x, frame.y(r) - 5, words, "middle", "ink-2" if i == 1 else ink, 9))
    body.append(key(96, 262, [("range", "h = 20 m exactly")]))
    body.append(key(300, 262, [("refuse", "h = 20 m ± 5 mm")]))
    return svg(560, 276, "A range growing through a computation, step by step", "".join(body))


# --- the numbers the chapter's text quotes ----------------------------------------------------------
#
# Every computed number in docs/book/src/01-numbers.md is one of these, read by {{eval:...}} as the
# book is built: the engine's arithmetic, or exact fractions where the text works a number by hand.


def written(quantity, spec=".17g"):
    """A quantity as the engine writes it (two digits of radius, rounded up so that the written
    range holds the computed one, A0.8), in the book's typography: × 10⁻¹⁵, a true minus, m/s²."""
    import re

    shown = format(quantity, spec)
    shown = re.sub(r"\^(-?\d+)", lambda m: superscript(int(m.group(1))), shown)
    shown = re.sub(r"(\d)e([+-]?\d+)", lambda m: f"{m.group(1)} × 10{superscript(int(m.group(2)))}", shown)
    return shown.replace("-", "−").replace("+", "")


def exact_decimal(x):
    """The exact decimal expansion of a binary64 number, digits grouped in threes after the point."""
    from decimal import Decimal

    whole, _, fraction = str(Decimal(x)).partition(".")
    groups = " ".join(fraction[i : i + 3] for i in range(0, len(fraction), 3))
    return f"{whole}.{groups}" if fraction else whole


def ends(quantity, digits=17):
    """The two stored ends of a quantity, '[a, b]', each to `digits` significant figures."""
    return f"[{quantity.lower:.{digits}g}, {quantity.upper:.{digits}g}]"


def tick_loss():
    """The time the Patriot's register lost each tick, 1/10 − its 23-place tenth, exactly."""
    return Fraction(1, 10) - _chopped_tenth()


def patriot_lag(hours):
    """The register's lag after `hours` of running, n tenths times tick_loss(), in seconds."""
    return float(tick_loss() * hours * 36000)


def patriot_digits_agree():
    """How many of the GAO's printed inaccuracies the lag reproduces when rounded to four places."""
    from simulation.datasets.patriot import GAO_TABLE as PRINTED

    return sum(f"{patriot_lag(int(h)):.4f}" == s for h, s, _ in PRINTED), len(PRINTED)


def scud_metres_per_second():
    """3750 miles an hour, the GAO's figure, in m/s, as the engine computes it."""
    from simulation.presets.tier0_history import scud_speed

    return scud_speed()


def chopped_clock(hours):
    """The register's tenth entered as a range that holds 1/10, [chopped, chopped + 2⁻²³] s,
    times the tenths counted in `hours`: the clock the register would have kept with ranges."""
    low = float(_chopped_tenth())
    tenth = Quantity.from_ends(low, low, low + 2.0**-23, SECOND)
    return (hours * 36000) * tenth


def clock_rows():
    """The three clocks at 3.6 million tenths: (n, summed error, product error, product radius,
    register error), as _three_clocks() gives them."""
    return _three_clocks()[-1]


def sum_bound(n):
    """The bound of the running sum's rounding after n additions of fl(0.1) (Section 1.5):
    u d n(n + 1)/2 (1 + u)^n, with d = fl(0.1); exact up to the last factor, which is bounded
    by e^(n u) and evaluated in floats."""
    d = Fraction(0.1)
    u = Fraction(1, 2**53)
    return float(u * d * n * (n + 1) / 2) * math.exp(n * float(u))


def g_quantity():
    """decimal("9.80665") in m/s², the standard acceleration of gravity as a quantity."""
    from mathematics.core.quantity import METRE_PER_SECOND_SQUARED

    return decimal(G_TEXT, METRE_PER_SECOND_SQUARED)


def g_float_gap():
    """(stored − real, next above − real, the spacing) at 9.80665, in m/s², exact."""
    stored = float(G_EXACT)
    above = math.nextafter(stored, 20.0)
    return (float(Fraction(stored) - G_EXACT), float(Fraction(above) - G_EXACT), math.ulp(stored))


def binary32(x):
    """The binary32 number nearest x, as a float."""
    import struct

    return struct.unpack(">f", struct.pack(">f", x))[0]


def running_total(x, n):
    """x added to a running total n times, one binary64 rounding per addition.

    Python's built-in sum compensates its float additions since 3.12, so the loop is written out."""
    total = 0.0
    for _ in range(n):
        total += x
    return total


def tenth_gap():
    """(fl(0.1) − 1/10, the float below − 1/10, the spacing there), exact."""
    stored = 0.1
    below = math.nextafter(stored, 0.0)
    return (float(Fraction(stored) - Fraction(1, 10)), float(Fraction(below) - Fraction(1, 10)),
            math.ulp(stored))  # fmt: skip


def dedekind_step(x, d=2):
    """Dedekind's map y = x(x² + 3D)/(3x² + D), exactly."""
    x = Fraction(x)
    return x * (x * x + 3 * d) / (3 * x * x + d)


def product_box():
    """(3 ± 0.4) × (2 ± 0.3) by the engine: the product of the nominal values and its ends."""
    return Quantity(3.0, DIMENSIONLESS, 0.4) * Quantity(2.0, DIMENSIONLESS, 0.3)


def tenths_summed():
    """(0.1 + 0.2, 0.3, (0.1 + 0.2) − 0.2) with each decimal entered as decimal(), dimensionless."""
    a, b, c = (decimal(t, DIMENSIONLESS) for t in ("0.1", "0.2", "0.3"))
    return a + b, c, (a + b) - b


def scaled_velocity():
    """A velocity (3, 4) m/s scaled by the time 0.1 s, and the length of each, by the engine:
    (t, v, t v, |v|, |t v|)."""
    from mathematics.core.quantity import METRE_PER_SECOND
    from mathematics.geometry.vector import Vector2

    t = decimal("0.1", SECOND)
    v = Vector2(decimal("3", METRE_PER_SECOND), decimal("4", METRE_PER_SECOND))
    tv = t * v
    return t, v, tv, v.magnitude(), tv.magnitude()


def pound_force():
    """1 lbf = 0.45359237 kg × 9.80665 m/s², both exact by definition, as quantities."""
    from simulation.presets.tier0_history import POUND_FORCE

    return POUND_FORCE


def dependency():
    """x − x, x·1 − x and (x + x) − 2x for x = 2 ± 0.1 m, by the engine."""
    from mathematics.core.quantity import METRE

    x = Quantity(2.0, METRE, 0.1)
    return x - x, x * 1.0 - x, (x + x) - 2 * x


def cancellation():
    """1.000000000000001 − 1, each entered as decimal(): a true range, wide beside its value."""
    return decimal("1.000000000000001", DIMENSIONLESS) - decimal("1", DIMENSIONLESS)


def gravitation():
    """The Newtonian constant of gravitation as the engine's CODATA 2022 record holds it."""
    from physics.kinematics.records import CODATA_2022

    return CODATA_2022["gravitational constant"]


def unmodelled_share():
    """The share of each impulse the orbiter's navigation left out, 1 − 1/4.4482216152605."""
    from simulation.presets.tier0_history import unmodelled_share as share

    return share()


def tenth():
    """decimal("0.1"), dimensionless."""
    return decimal("0.1", DIMENSIONLESS)


def big_integer():
    """The integer 2⁵³ + 1 as a quantity: a range from 2⁵³ to 2⁵³ + 2 that holds it."""
    return Quantity(2**53 + 1)


def corner_example():
    """(−1 ± 2) × (3 ± 1) by the corner rule."""
    return Quantity(-1.0, DIMENSIONLESS, 2.0) * Quantity(3.0, DIMENSIONLESS, 1.0)


def quoted_height():
    """A height of 20 m read to the millimetre, quoted("20.000")."""
    from mathematics.core.quantity import METRE, quoted

    return quoted("20.000", METRE)


def fall_time_quoted():
    """√(2h/g) with h = quoted("20.000") m and g the decimal 9.80665 m/s²."""
    from mathematics.core.quantity import sqrt as root

    return root(2 * quoted_height() / g_quantity())


# Archimedes's doublings, Measurement of a Circle, Prop. 3, in Heath's edition (1897), pp. 94-98.
# For the circumscribed polygons, OA : AT > n : 153, a lower bound on cot of the half-angle at the
# centre; for the inscribed ones, AT : TB < n : d, an upper bound on the same cotangent. As printed:
# 265, 571, 1162 1/8, 2334 1/4, 4673 1/2 over 153; 1351, 2911 over 780; 1823 over 240; 1007,
# 2016 1/6 over 66.
ARCHIMEDES_DOUBLINGS = (
    (6, Fraction(265), 153, Fraction(1351), 780),
    (12, Fraction(571), 153, Fraction(2911), 780),
    (24, Fraction(9297, 8), 153, Fraction(1823), 240),
    (48, Fraction(9337, 4), 153, Fraction(1007), 66),
    (96, Fraction(9347, 2), 153, Fraction(12097, 6), 66),
)


def archimedes_rows():
    """For each polygon: (sides, his lower bound on cot(π/n), cot(π/n), his upper bound), floats."""
    rows = []
    for n, outer, d_outer, inner, d_inner in ARCHIMEDES_DOUBLINGS:
        rows.append((n, float(outer / d_outer), 1 / math.tan(math.pi / n), float(inner / d_inner)))
    return rows


def archimedes_table():
    """The doublings as a Markdown table, his ratios as printed beside the cotangent they bound."""
    printed = {
        6: ("265 : 153", "1351 : 780"),
        12: ("571 : 153", "2911 : 780"),
        24: ("1162⅛ : 153", "1823 : 240"),
        48: ("2334¼ : 153", "1007 : 66"),
        96: ("4673½ : 153", "2016⅙ : 66"),
    }
    lines = [
        "| Sides | Outside: radius to half-side, more than | cot(π/n) | Inside: chord to side, less than |",
        "|---|---|---|---|",
    ]
    for n, low, exact, high in archimedes_rows():
        outer, inner = printed[n]
        lines.append(f"| {n} | {outer} = {low:.7f} | {exact:.7f} | {inner} = {high:.7f} |")
    return "\n".join(lines)


def arch(row, column):
    """One figure of archimedes_rows(), to seven places, for the text's table."""
    return f"{archimedes_rows()[row][column]:.7f}"


# --- St Paul's, June 1710 (Principia, Book II, Prop. 40, Scholium, Exper. 13 and 14) --------
#
# The figures are the record ST_PAULS, simulation/datasets/st_pauls.py, read from Motte's
# translation as Chittenden's edition of 1846 prints it, pp. 351-354.

_FOOT = "0.3048"  # metres in a foot, exact by definition
_FIRST_SECOND_INCHES = Fraction(580, 3)  # 193 1/3 inches fallen in vacuo in the first second
_READINGS = {"4": (3.875, 4.125), "4 −": (3.875, 4.0), "4 +": (4.0, 4.125)}


def height_metres(feet="220"):
    """A height printed in English feet, as metres: the feet times 0.3048 m, a quantity."""
    from mathematics.core.quantity import METRE

    return decimal(feet, DIMENSIONLESS) * decimal(_FOOT, METRE)


def reading(printed):
    """A time read to the nearest quarter second, as the range it stands for (s)."""
    low, high = _READINGS[printed]
    return Quantity.from_ends(min(max(4.0, low), high), low, high, SECOND)


def predicted_time(feet):
    """The time to fall `feet` by t = 1 s x sqrt(h / 193 1/3 in), the scaling law with
    Newton's figure for the first second, as a quantity (s)."""
    from mathematics.core.quantity import sqrt

    inches = decimal(str(feet), DIMENSIONLESS) * decimal("12", DIMENSIONLESS)
    first = decimal("580", DIMENSIONLESS) / decimal("3", DIMENSIONLESS)
    return sqrt(inches / first) * decimal("1", SECOND)


def predicted_exact(feet):
    """The same time as a float worked from exact fractions, for the figures' curve."""
    return math.sqrt(float(Fraction(12 * feet) / _FIRST_SECOND_INCHES))


def time_ratio(corrected=False):
    """The reading "4" over the predicted time for 220 ft; with `corrected`, the reading less
    Newton's 18 thirds (0.3 s) over it. A dimensionless quantity."""
    t = reading("4")
    if corrected:
        t = t - decimal("0.3", SECOND)
    return t / predicted_time(220)


def corrected_time():
    """The reading "4" less Newton's 18 thirds, 0.3 s, as a quantity (s)."""
    return reading("4") - decimal("0.3", SECOND)


def pull_over_c2():
    """h/t^2 for h = 220 ft and t in the reading "4", m/s^2: g / C^2 by the scaling law."""
    t = reading("4")
    return height_metres() / (t * t)


def stpauls_setup():
    """The apparatus of Exper. 13: the hinged table at the top of St Paul's, the iron wire
    that pulled its pin, the seconds pendulum let go by the same pull, and the height."""
    body = []
    ground, top = 330.0, 60.0
    body.append('<path d="M 60 330 L 60 210 L 90 210 L 90 160 A 70 70 0 0 1 230 160 L 230 210 '
                'L 260 210 L 260 330" style="fill:none;stroke:var(--ink-3);stroke-width:1"/>')
    body.append(segment(160, 90, 160, top, "ink-3", 1))
    body.append(segment(40, ground, 520, ground, "ink", 1.4))
    body.append(text(160, ground + 16, "the churchyard", "middle", "ink-2", 10))
    hinge, pin = 160.0, 232.0
    body.append(segment(hinge, top, pin, top, "ink", 3))
    body.append(f'<circle cx="{hinge}" cy="{top}" r="3.5" style="fill:var(--paper, #fff);stroke:var(--ink);stroke-width:1.4"/>')
    body.append(segment(pin, top, pin, top + 10, "ink", 2.2))
    body.append(text(hinge - 8, top + 4, "iron hinges", "end", "ink-2", 10))
    body.append(text(pin + 8, top + 4, "wooden pin", "start", "ink-2", 10))
    body.append(f'<circle cx="190" cy="{top - 5}" r="3" style="fill:var(--ink)"/>')
    body.append(f'<circle cx="212" cy="{top - 12}" r="10" style="fill:none;stroke:var(--ink);stroke-width:1.2"/>')
    body.append(text(200, top - 30, "a globe of quicksilver and a globe of air", "middle", "ink-2", 10))
    body.append(segment(pin, top + 10, 360, ground - 80, "ink-3", 0.9, "2 2"))
    body.append(text(330, ground - 230, "an iron wire from the pin", "start", "ink-2", 10))
    body.append(text(330, ground - 216, "to the ground; one pull frees", "start", "ink-2", 10))
    body.append(text(330, ground - 202, "the table and the pendulum", "start", "ink-2", 10))
    body.append(segment(360, ground - 80, 400, ground - 80, "ink", 2))
    body.append(segment(380, ground - 80, 396, ground - 30, "ink", 1.2))
    body.append(f'<circle cx="397" cy="{ground - 27}" r="5" style="fill:var(--ink)"/>')
    body.append(text(410, ground - 50, "a pendulum", "start", "ink-2", 10))
    body.append(text(410, ground - 36, "beating seconds", "start", "ink-2", 10))
    body.append(segment(190, top + 4, 190, ground - 4, "truth", 1, "4 3"))
    body.append(arrow(190, ground - 44, 0, 30, "truth", 1.2, 6))
    x = 530.0
    body.append(segment(x, top, x, ground, "range", 1.2))
    body.append(segment(x - 6, top, x + 6, top, "range", 1.2))
    body.append(segment(x - 6, ground, x + 6, ground, "range", 1.2))
    body.append(text(x - 8, 170, "220 English feet", "end", "range", 11))
    body.append(text(x - 8, 185, f"= {height_metres().value:.3f} m", "end", "range", 11))
    return svg(560, 350, "The drop from St Paul's in 1710: table, wire, pendulum and height", "".join(body))


def unit_comparison():
    """A rod laid against a scale of feet ruled in quarters: three whole units and a
    remainder that ends between the ticks 3 1/4 and 3 1/2."""
    frame = Frame(50, 70, 460, 80, (0, 5), (0, 1))
    body = []
    y = frame.y(0.35)
    body.append(segment(frame.x(0), y, frame.x(5), y, "ink", 1.4))
    for k in range(21):
        major = k % 4 == 0
        x = frame.x(k / 4)
        body.append(segment(x, y, x, y + (14 if major else 7), "ink" if major else "ink-3", 1.2 if major else 1))
        if major:
            body.append(text(x, y + 28, f"{k // 4} ft", "middle", "ink-2", 10))
    rod = 3.37
    body.append(f'<rect x="{frame.x(0):.1f}" y="{y - 20:.1f}" width="{frame.x(rod) - frame.x(0):.1f}" height="14" '
                'style="fill:var(--wash, #eef3fb);stroke:var(--ink);stroke-width:1.2"/>')
    body.append(text(frame.x(rod / 2), y - 26, "the length measured", "middle", "ink", 11))
    for k in range(3):
        body.append(segment(frame.x(k), y - 46, frame.x(k + 1), y - 46, "ink-2", 1.2))
        body.append(segment(frame.x(k + 1), y - 50, frame.x(k + 1), y - 42, "ink-2", 1.2))
    body.append(segment(frame.x(0), y - 50, frame.x(0), y - 42, "ink-2", 1.2))
    body.append(text(frame.x(1.5), y - 56, "the unit, one foot, laid off three times", "middle", "ink-2", 10))
    body.append(shade(frame, 3.25, 3.5, 0.0, 0.7, "range", 0.22))
    body.append(segment(frame.x(rod), y - 22, frame.x(rod), y + 4, "truth", 1.6))
    body.append(text(frame.x(3.375), y + 48, "the end lies between the ticks 3¼ ft and 3½ ft;", "middle", "range", 10))
    body.append(text(frame.x(3.375), y + 62, "the least count, ¼ ft, is the width of the stretch", "middle", "range", 10))
    return svg(560, 200, "A length compared with a unit and its scale", "".join(body))


def reading_scale():
    """The time axis ruled in quarter seconds, the least count marked, the readings "4",
    "4 −" and "4 +" as ranges, and Galileo's 3" 42''' for 220 ft."""
    frame = Frame(40, 30, 480, 170, (3.5, 4.5), (0, 4))
    body = []
    yaxis = frame.y(0.6)
    body.append(segment(frame.x(3.5), yaxis, frame.x(4.5), yaxis, "ink", 1.4))
    names = ("3½", "3¾", "4", "4¼", "4½")
    for k, name in enumerate(names):
        x = frame.x(3.5 + k / 4)
        body.append(segment(x, yaxis, x, yaxis + 10, "ink", 1.2))
        body.append(text(x, yaxis + 24, f"{name} s", "middle", "ink-2", 10))
    yl = yaxis + 40
    body.append(segment(frame.x(4.0), yl, frame.x(4.25), yl, "ink-2", 1.2))
    body.append(segment(frame.x(4.0), yl - 4, frame.x(4.0), yl + 4, "ink-2", 1.2))
    body.append(segment(frame.x(4.25), yl - 4, frame.x(4.25), yl + 4, "ink-2", 1.2))
    body.append(text(frame.x(4.27), yl + 4, "least count, ¼ s", "start", "ink-2", 10))
    for printed, level in (("4", 3.2), ("4 −", 2.4), ("4 +", 1.6)):
        low, high = _READINGS[printed]
        yy = frame.y(level)
        body.append(shade(frame, low, high, level - 0.2, level + 0.2, "range", 0.25))
        body.append(segment(frame.x(low), yy, frame.x(high), yy, "range", 2.2))
        body.append(text(frame.x(4.15), yy + 4, f"“{printed}”: [{low}, {high}] s", "start", "range", 10))
    galileo = predicted_exact(220)
    body.append(segment(frame.x(galileo), frame.y(3.6), frame.x(galileo), yaxis, "truth", 1.4, "4 3"))
    body.append(text(frame.x(galileo) - 4, frame.y(3.75), f"Galileo's theory: 3″ 42‴, {galileo:.3f} s", "middle", "truth", 10))
    return svg(560, 250, "Quarter-second readings drawn as ranges on the time axis", "".join(body))


def fall_scaling():
    """t against h: the curve t = 1 s x sqrt(h / 193 1/3 in), Newton's first second, the
    readings at 220 ft and 272 ft as ranges, and the globes of air."""
    frame = Frame(64, 24, 460, 250, (0, 300), (0, 9))
    body = [frame.axes(ticks(0, 300, 50), ticks(0, 9, 1), "height of the fall, English feet", "time, s")]
    curve = [(h, predicted_exact(h)) for h in range(0, 301, 4)]
    body.append(line(frame, curve, "truth", 1.6))
    first = float(_FIRST_SECOND_INCHES / 12)
    body.append(dots(frame, [(first, 1.0)], "ink", 3.4))
    body.append(text(frame.x(first) + 8, frame.y(1.0) + 14, f"193⅓ in = {first:.2f} ft in the first second", "start", "ink-2", 10))
    body.append(bar(frame, 220, 3.875, 4.125, "range", 2.0, 5))
    body.append(text(frame.x(220) - 10, frame.y(4.0) - 10, "quicksilver, 220 ft", "end", "range", 10))
    body.append(dots(frame, [(220, 3.7)], "ink-2", 3.0, hollow=True))
    body.append(bar(frame, 272, 4.125, 4.375, "range", 2.0, 5))
    body.append(text(frame.x(272) - 2, frame.y(4.25) - 14, "lead, 272 ft", "middle", "range", 10))
    body.append(bar(frame, 220, 7.875, 8.625, "refuse", 2.0, 5))
    body.append(text(frame.x(220) + 10, frame.y(8.25) + 4, "air, 220 ft", "start", "refuse", 10))
    body.append(key(84, 40, [("truth", "t = 1 s × √(h / 193⅓ in)"),
                             ("range", "a reading to the nearest quarter second", "dot"),
                             ("ink-2", "Newton's corrected time, 3.7 s", "dot")]))  # fmt: skip
    return svg(560, 320, "The fall time against height, the scaling law and the readings", "".join(body))


def range_sum():
    """Two ranges laid end to end make their sum; the difference takes the second reversed."""
    frame = Frame(30, 20, 500, 200, (0, 10), (0, 5))
    body = []
    axis = frame.y(0.4)
    body.append(segment(frame.x(0), axis, frame.x(10), axis, "ink", 1.2))
    for k in range(11):
        body.append(segment(frame.x(k), axis, frame.x(k), axis + 6, "ink", 1))
        body.append(text(frame.x(k), axis + 20, str(k), "middle", "ink-2", 10))
    rows = (
        ("a = [1.5, 2.5]", 1.5, 2.5, 4.4, "range"),
        ("b = [3.75, 4.25]", 3.75, 4.25, 3.6, "range"),
        ("a + b = [5.25, 6.75]", 5.25, 6.75, 2.6, "truth"),
        ("b − a = [1.25, 2.75]", 1.25, 2.75, 1.4, "truth"),
    )
    for words, low, high, level, ink in rows:
        y = frame.y(level)
        body.append(shade(frame, low, high, level - 0.18, level + 0.18, ink, 0.25))
        body.append(segment(frame.x(low), y, frame.x(high), y, ink, 2.2))
        body.append(text(frame.x(high) + 8, y + 4, words, "start", ink, 10))
    y = frame.y(2.6) + 16
    body.append(segment(frame.x(5.25), y, frame.x(6.25), y, "range", 1.4))
    body.append(segment(frame.x(6.25), y, frame.x(6.75), y, "range", 3))
    body.append(text(frame.x(6.0), y + 14, "width 1 of a, then width 0.5 of b", "middle", "range", 9))
    return svg(560, 250, "A sum of ranges laid end to end, and a difference", "".join(body))


def monotone_map():
    """The falling function t ↦ h/t² for h = 67.056 m, carrying the reading [3.875, 4.125] s
    to the range of h/t² between the images of its two ends."""
    h = height_metres().value
    frame = Frame(70, 20, 430, 230, (3.5, 4.5), (3.0, 5.5))
    body = [frame.axes(ticks(3.5, 4.5, 0.25, digits=2), ticks(3.0, 5.5, 0.5, digits=1), "t, s", "h/t², m/s²")]
    curve = [(3.5 + k / 100, h / (3.5 + k / 100) ** 2) for k in range(101)]
    body.append(line(frame, curve, "truth", 1.8))
    q = pull_over_c2()
    for t, v in ((3.875, q.upper), (4.125, q.lower)):
        body.append(segment(frame.x(t), frame.y(3.0), frame.x(t), frame.y(v), "ink-3", 0.9, "3 3"))
        body.append(segment(frame.x(3.5), frame.y(v), frame.x(t), frame.y(v), "ink-3", 0.9, "3 3"))
    body.append(shade(frame, 3.875, 4.125, 3.0, 3.12, "range", 0.5))
    body.append(shade(frame, 3.5, 3.53, q.lower, q.upper, "range", 0.5))
    body.append(text(frame.x(4.0), frame.y(3.12) - 6, "the reading", "middle", "range", 10))
    body.append(text(frame.x(3.55), frame.y((q.lower + q.upper) / 2) + 4,
                     f"[{q.lower:.3f}, {q.upper:.3f}] m/s²", "start", "range", 10))
    body.append(text(frame.x(4.18), frame.y(h / 4.18 ** 2) - 12, "h/t² falls as t rises", "start", "truth", 10))
    return svg(560, 300, "A falling function carries a range to the range between its ends' images", "".join(body))


# --- Section 1.7: measured numbers -------------------------------------------------------------

# Exper. 13's six globes of quicksilver in the order Newton prints them (Principia, Book II,
# Prop. 40, Scholium), each reading taken as the midpoint of the range Section 1.3 gives it.
_GLOBE_PRINTED = ("4", "4 −", "4", "4 +", "4", "4 +")
_LEAST_COUNT = Fraction(1, 4)  # the quarter second, read from the air globes' 8, 8¼, 8½ s


def globe_times():
    """The six readings as numbers, in seconds: the midpoints of their ranges, exact."""
    return [Fraction(_READINGS[p][0] + _READINGS[p][1]) / 2 for p in _GLOBE_PRINTED]


def mean_scatter(values):
    """(mean, s, s/sqrt(n)) of a list of exact numbers, by JCGM 100:2008, 4.2.1 to 4.2.3: the
    mean and the experimental variance s^2 = sum (q_k - mean)^2/(n - 1) exact, the square roots
    in binary64 (each an estimate, printed to two figures)."""
    n = len(values)
    mean = sum(values, Fraction(0)) / n
    variance = sum(((q - mean) ** 2 for q in values), Fraction(0)) / (n - 1)
    return mean, math.sqrt(variance), math.sqrt(variance / n)


def least_count_sigma(count=_LEAST_COUNT):
    """The standard uncertainty of one reading to the nearest mark, c/sqrt(12) (GUM 4.3.7)."""
    return float(count) / math.sqrt(12)


def uniform_variance(cells, half=Fraction(1)):
    """The mean square of `cells` readings, one at the middle of each of `cells` equal cells of
    [-half, half]: (worked by the sum, the closed form half^2 (N^2 - 1)/(3 N^2)), both exact."""
    n = cells
    points = [-half + (2 * k - 1) * half / n for k in range(1, n + 1)]
    direct = sum((p * p for p in points), Fraction(0)) / n
    return direct, half * half * (n * n - 1) / (3 * n * n)


def globe_mean():
    """The six readings' mean and its standard uncertainty from the least count:
    (mean, u) with u = (c/sqrt 12)/sqrt 6, the six reading errors taken as independent."""
    mean, _, _ = mean_scatter(globe_times())
    return mean, least_count_sigma() / math.sqrt(len(_GLOBE_PRINTED))


def globe_verdict(corrected=False):
    """The six readings' mean as a measurement with the least count's sigma, less Newton's 18
    thirds with `corrected`, judged against the predicted time for 220 ft by `compare`."""
    mean, sigma = globe_mean()
    if corrected:
        mean -= Fraction(3, 10)
    source = Source(
        "Newton, Principia, Book II, Prop. 40, Scholium, Exper. 13; the mean of the six readings "
        "and the least count's sigma, worked in tools/book_figures/ch01.py"
    )
    value, spread = format(float(mean), ".6f"), format(sigma, ".4f")
    reading_mean = measured("the six globes' mean time", value, spread, SECOND, source)
    return compare("the law of the square root", predicted_time(220), reading_mean)


def kater_stats():
    """Kater's twelve lengths in vacuo, inches: (values, mean, s, s/sqrt 12, largest |q - mean|)."""
    from simulation.datasets.seconds_pendulum import READINGS

    values = [Fraction(text) for _, text in READINGS]
    mean, s, u = mean_scatter(values)
    return values, mean, s, u, max(abs(q - mean) for q in values)


def kater_runs():
    """Kater's twelve runs, their mean, the scatter of one run and the uncertainty of the mean."""
    from simulation.datasets.seconds_pendulum import READINGS

    values, mean, s, u, _ = kater_stats()
    base = Fraction("39.138")
    scale = 10**5  # the axis counts hundred-thousandths of an inch above 39.138 in
    m = float((mean - base) * scale)
    frame = Frame(70, 26, 440, 190, (0.3, 12.7), (-5, 65))
    body = [frame.axes([(k + 1, READINGS[k][0]) for k in range(12)], ticks(0, 60, 20),
                       "the twelve sets of experiments, as Kater lettered them",
                       "length − 39.138 in, in 10⁻⁵ in")]  # fmt: skip
    body.append(shade(frame, 0.3, 12.7, m - s * scale, m + s * scale, "range", 0.08))
    body.append(shade(frame, 0.3, 12.7, m - u * scale, m + u * scale, "range", 0.28))
    body.append(segment(frame.x(0.3), frame.y(m), frame.x(12.7), frame.y(m), "range", 1.6))
    points = [(k + 1, float((q - base) * scale)) for k, q in enumerate(values)]
    body.append(dots(frame, points, "truth", 3.4))
    body.append(text(frame.x(12.6), frame.y(60), f"one run's scatter, ± s = ± {s * scale:.1f}",
                     "end", "ink-2", 10))  # fmt: skip
    body.append(text(frame.x(0.5), frame.y(m + s * scale) - 5, f"mean {float(mean):.5f} in", "start", "range", 10))
    body.append(text(frame.x(0.5), frame.y(m - s * scale) + 14, f"mean ± s/√12 = ± {u * scale:.1f}, the dark band",
                     "start", "range", 10))  # fmt: skip
    return svg(560, 270, "Kater's twelve lengths of the seconds pendulum, their mean and its uncertainty",
               "".join(body))  # fmt: skip


def uniform_cells():
    """Readings spread evenly over a least count: their standard deviation for N = 2, 4, 8, 16
    readings, approaching a/sqrt 3 for the half-width a."""
    frame = Frame(30, 30, 460, 170, (-1.45, 1.3), (0, 5))
    body = [frame.axes(ticks(-1, 1, 0.5), [], "distance from the reading, in units of a")]
    root3 = 1 / math.sqrt(3)
    body.append(segment(frame.x(root3), frame.y(0), frame.x(root3), frame.y(4.85), "truth", 1.3, "4 3"))
    body.append(text(frame.x(root3) + 4, frame.y(4.85) - 2, "a/√3 = 0.577 a", "start", "truth", 10))
    for row, n in enumerate((2, 4, 8, 16)):
        y = 4.0 - row
        direct, _ = uniform_variance(n)
        sd = math.sqrt(direct)
        body.append(segment(frame.x(-1), frame.y(y), frame.x(1), frame.y(y), "ink-3", 1))
        for k in range(n + 1):
            xk = -1 + 2 * k / n
            body.append(segment(frame.x(xk), frame.y(y) - 4, frame.x(xk), frame.y(y) + 4, "ink-3", 1))
        pts = [(float(-1 + Fraction(2 * k - 1, n)), y) for k in range(1, n + 1)]
        body.append(dots(frame, pts, "range", 2.8))
        body.append(segment(frame.x(0), frame.y(y) - 12, frame.x(sd), frame.y(y) - 12, "pass", 2.2))
        body.append(text(frame.x(-1.16), frame.y(y) + 4, f"N = {n}", "end", "ink-2", 10))
        body.append(text(frame.x(1.06), frame.y(y) + 4, f"{sd:.3f} a", "start", "pass", 10))
    return svg(560, 240, "Readings spread evenly over a least count and their standard deviation",
               "".join(body))  # fmt: skip


# --- Section 1.8: the computer as an instrument -------------------------------------------------

def binary_digits(x, places):
    """The first `places` binary digits after the point of the fraction part of x, by doubling."""
    x = Fraction(x) - math.floor(Fraction(x))
    digits = []
    for _ in range(places):
        x *= 2
        digits.append(int(x >= 1))
        x -= int(x >= 1)
    return "".join(map(str, digits))


def toy_round(x, bits, mode="nearest"):
    """x > 0 on a ruler of `bits` significant bits: (tick below, tick above, spacing, the tick
    taken), exact. `mode` is "nearest" (ties to even), "down" or "up"."""
    x = Fraction(x)
    e = 0
    while Fraction(2) ** e > x:
        e -= 1
    while Fraction(2) ** (e + 1) <= x:
        e += 1
    spacing = Fraction(2) ** (e - bits + 1)
    below = math.floor(x / spacing) * spacing
    above = below if below == x else below + spacing
    if mode in ("down", "up"):
        return below, above, spacing, below if mode == "down" else above
    if x - below != above - x:
        return below, above, spacing, below if x - below < above - x else above
    return below, above, spacing, below if (below / spacing) % 2 == 0 else above


def height_float():
    """fl(67.056) in binary64: (the float, float − 67.056 exact, ulp)."""
    stored = 67.056
    return stored, float(Fraction(stored) - Fraction("67.056")), math.ulp(stored)


def height_bits():
    """The height 67.056 m on a ruler of eight significant bits: ticks half a metre apart in the
    binade from 64 to 128, the nearer tick, and the half-spacing it answers for."""
    frame = Frame(40, 40, 480, 110, (63.6, 72.4), (0, 3))
    body = []
    y = frame.y(1.0)
    body.append(segment(frame.x(64), y, frame.x(72), y, "ink", 1.4))
    for k in range(17):
        v = 64 + k / 2
        tall = 10 if k % 2 == 0 else 6
        body.append(segment(frame.x(v), y, frame.x(v), y + tall, "ink", 1.2))
        if k % 2 == 0:
            body.append(text(frame.x(v), y + 24, f"{int(v)}", "middle", "ink-2", 10))
    body.append(shade(frame, 66.75, 67.25, 1.0, 1.8, "range", 0.25))
    body.append(segment(frame.x(66.75), frame.y(2.0), frame.x(67.25), frame.y(2.0), "range", 1.4))
    body.append(text(frame.x(66.6), frame.y(2.0) + 4, "67 ± ¼", "end", "range", 10))
    body.append(segment(frame.x(67.056), frame.y(2.6), frame.x(67.056), y, "truth", 1.6))
    body.append(text(frame.x(67.25), frame.y(2.6) + 4, "67.056, the height in metres", "start", "truth", 10))
    body.append(segment(frame.x(70), y + 36, frame.x(70.5), y + 36, "ink-2", 1.6))
    body.append(text(frame.x(70.6), y + 40, "spacing ½", "start", "ink-2", 10))
    return svg(560, 200, "The height of St Paul's on a ruler of eight significant bits", "".join(body))


# --- Section 1.10: outward rounding ---------------------------------------------------------------

def outward_chain(bits=8):
    """Galileo's time for 220 ft, 1 s × sqrt(2640 in / 193⅓ in), on a ruler of `bits` bits with
    every end rounded outward: (the ratio's ends, the root's ends, the exact root). The ratio's
    ends are its ticks below and above; the root of each end is bounded on a 2^-20 grid (the
    integer square root, below for the lower end and above for the upper), then rounded
    outward to the ruler, so each end stays on its safe side."""
    ratio = Fraction(2640 * 3, 580)
    low = toy_round(ratio, bits, "down")[3]
    high = toy_round(ratio, bits, "up")[3]
    below_root = Fraction(math.isqrt(math.floor(low * 2**40)), 2**20)
    above_root = Fraction(math.isqrt(math.ceil(high * 2**40)) + 1, 2**20)
    root_low = toy_round(below_root, bits, "down")[3]
    root_high = toy_round(above_root, bits, "up")[3]
    return (low, high), (root_low, root_high), math.sqrt(float(ratio))


def outward_root():
    """The 8-bit ruler near 3.7 s: the root's range rounded outward, the exact root and 3″ 42‴."""
    _, (lo, hi), exact = outward_chain()
    frame = Frame(40, 40, 480, 120, (3.645, 3.745), (0, 3))
    body = []
    y = frame.y(1.0)
    body.append(segment(frame.x(3.645), y, frame.x(3.745), y, "ink", 1.4))
    for k in range(math.ceil(3.645 * 64), math.floor(3.745 * 64) + 1):
        v = k / 64
        body.append(segment(frame.x(v), y, frame.x(v), y + 8, "ink", 1.2))
        body.append(text(frame.x(v), y + 22, f"{k}/64", "middle", "ink-2", 9))
    body.append(shade(frame, float(lo), float(hi), 1.0, 1.7, "range", 0.25))
    body.append(text(frame.x(float(lo)) - 4, frame.y(1.35) + 4, f"[{float(lo)}, {float(hi)}] s", "end", "range", 10))
    body.append(segment(frame.x(exact), frame.y(2.6), frame.x(exact), y, "truth", 1.6))
    body.append(text(frame.x(exact) - 8, frame.y(2.6) + 4, f"exact {exact:.5f} s", "end", "truth", 10))
    body.append(segment(frame.x(3.7), frame.y(2.2), frame.x(3.7), y, "ink-2", 1.3, "4 3"))
    body.append(text(frame.x(3.7) + 4, frame.y(2.2) + 4, "3″ 42‴ = 3.7 s", "start", "ink-2", 10))
    return svg(560, 210, "Galileo's time for 220 feet on a ruler of eight bits, rounded outward", "".join(body))


# --- Section 1.11: true, false or undecided ---------------------------------------------------------

_DECISION_CASES = (((1.0, 2.0), (2.5, 3.5)), ((3.0, 4.0), (1.5, 3.0)), ((1.5, 3.0), (2.5, 4.0)))


def decide_less(x, y):
    """The verdict on "x < y" for ranges x = (l, u) and y = (l, u): true, false or undecided."""
    if x[1] < y[0]:
        return "true"
    if x[0] >= y[1]:
        return "false"
    return "undecided"


def decision_cases():
    """Three pairs of ranges and the verdict on x < y for each."""
    frame = Frame(180, 16, 250, 236, (0.5, 4.5), (0, 9))
    body = [frame.axes(ticks(1, 4, 1), [], "")]
    for row, (x, yr) in enumerate(_DECISION_CASES):
        base = 8.2 - row * 3
        for span, level, ink, name in ((x, base, "range", "x"), (yr, base - 1.1, "truth", "y")):
            body.append(segment(frame.x(span[0]), frame.y(level), frame.x(span[1]), frame.y(level), ink, 3))
            body.append(text(frame.x(4.5) + 6, frame.y(level) + 4, f"{name} in [{span[0]:g}, {span[1]:g}]",
                             "start", ink, 10))  # fmt: skip
        body.append(text(frame.x(0.5) - 10, frame.y(base - 0.55) + 4, f"x < y: {decide_less(x, yr)}",
                         "end", "ink", 11))  # fmt: skip
    return svg(560, 290, "The verdict on x < y for three pairs of ranges", "".join(body))


def verdict_1710():
    """The six globes' mean time with 1, 3 and 5 standard uncertainties, against the predicted
    time, as printed and with Newton's 18 thirds taken off."""
    mean, sigma = globe_mean()
    predicted = predicted_exact(220)
    frame = Frame(40, 30, 480, 170, (3.45, 4.25), (0, 4))
    body = [frame.axes(ticks(3.5, 4.2, 0.1, " s", 1), [], "time of the fall")]
    rows = ((3.0, float(mean), "as printed"), (1.3, float(mean) - 0.3, "18‴ taken off"))
    for level, m, words in rows:
        for k, alpha in ((5, 0.08), (3, 0.16), (1, 0.30)):
            body.append(shade(frame, m - k * sigma, m + k * sigma, level - 0.35, level + 0.35, "range", alpha))
        body.append(dots(frame, [(m, level)], "range", 3.4))
        body.append(text(frame.x(m + 5 * sigma) + 6, frame.y(level) + 4, words, "start", "ink-2", 10))
    body.append(segment(frame.x(predicted), frame.y(3.9), frame.x(predicted), frame.y(0), "truth", 1.5, "4 3"))
    body.append(text(frame.x(predicted) + 5, frame.y(3.9) + 4, f"predicted {predicted:.4f} s", "start", "truth", 10))
    return svg(560, 240, "The mean of Exper. 13 against the law of the square root", "".join(body))


# --- the problems' answers -------------------------------------------------------------------------

def answers():
    """Every numerical answer of Chapter 1's problems, worked as the book is built."""
    _, k_mean, k_s, k_u, _ = kater_stats()
    length = Fraction("39.13860") * Fraction("0.0254")
    third = toy_round(Fraction(1, 3), 8, "down")[3], toy_round(Fraction(1, 3), 8, "up")[3]
    return {
        "272ft": float(Fraction(272) * Fraction("0.3048")),
        "kater_m": float(length),
        "kater_g": math.pi**2 * float(length),
        "kater_g_sigma": math.pi**2 * k_u * 0.0254,
        "air_sigma": least_count_sigma(),
        "ratio_272": math.sqrt(272 / 220),
        "ratio_low": 4.125 / 4.125,
        "ratio_high": 4.375 / 3.875,
        "lag48": patriot_lag(48),
        "third_low": third[0],
        "third_high": third[1],
        "ulp_height": math.ulp(67.056),
        "ulp_G": math.ulp(6.67430e-11),
        "five_var": float(uniform_variance(5, Fraction(1, 8))[1]),
        "sum_bound_hour": sum_bound(36000),
        "sum_loop_hour": float(Fraction(running_total(0.1, 36000)) - 3600),
        "kater_mean": float(k_mean),
        "kater_s": k_s,
        "kater_u": k_u,
    }
