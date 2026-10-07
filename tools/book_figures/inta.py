"""Interlude A's figures, "How a computer adds": a float's fields, additions and a product
aligned bit by bit, TwoSum's error beside the sum it belongs to, a range through four
operations, the spacing of the binary64 numbers, and three ways to sum.

Every bit and number drawn is computed here from Python's binary64 floats, checked in exact
fractions, or from the engine's Quantity (engine/tier0_kinematics_scalar/quantity.py).
Each function returns one SVG element as text, for {{svg:inta.NAME}}.
"""

import math
import struct
from fractions import Fraction

from book_figures.ch0_marks import (
    Frame,
    clipped,
    decades,
    dots,
    key,
    line,
    number,
    segment,
    svg,
    text,
    title,
)
from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, decimal

CELL = 9.0  # the width of one bit's column, in pixels


# --- bits ---------------------------------------------------------------------------------


def fields(x):
    """A binary64 number's three fields as bit strings: (sign, exponent, fraction)."""
    word = format(struct.unpack(">Q", struct.pack(">d", x))[0], "064b")
    return word[0], word[1:12], word[12:]


def significand(x):
    """A positive normal binary64 number as (its 53 significand bits, E), x = 1.f × 2^E."""
    _, exponent, fraction = fields(x)
    return "1" + fraction, int(exponent, 2) - 1023


def bits_of(value, top, count):
    """The binary digits of a nonnegative exact Fraction from the place 2^top down, `count` of
    them; the value must be a whole multiple of 2^(top - count + 1)."""
    scaled = value / Fraction(2) ** (top - count + 1)
    assert scaled.denominator == 1, "the value has bits below the last place drawn"
    return format(int(scaled), f"0{count}b")


def toy_round(value, p=4):
    """A positive exact Fraction rounded to nearest, ties to even, in a format of p bits."""
    e = math.floor(math.log2(value))
    while Fraction(2) ** e > value:
        e -= 1
    while Fraction(2) ** (e + 1) <= value:
        e += 1
    quantum = Fraction(2) ** (e - p + 1)
    m = value / quantum
    low = math.floor(m)
    rest = m - low
    pick = low + 1 if rest > Fraction(1, 2) or (rest == Fraction(1, 2) and low % 2 == 1) else low
    return pick * quantum


def _row(x0, y, cells, ink="ink", marks=()):
    """Bits drawn one per column from pixel x0; `marks` are column indexes drawn in pink."""
    out = []
    for k, bit in enumerate(cells):
        if bit == " ":
            continue
        out.append(text(x0 + k * CELL + CELL / 2, y, bit, "middle", "truth" if k in marks else ink, 11))
    return "".join(out)


# --- a float's fields ------------------------------------------------------------------------


def float_fields():
    """The tenth in four forms: the decimal written, its binary expansion, the three fields of
    the binary64 number nearest to it, and that number's exact decimal value."""
    sign, exponent, fraction = fields(0.1)
    width = 22 + 64 * CELL + 30
    body = [title(16, 22, "0.1, written, expanded, stored")]
    body.append(text(16, 46, "decimal written:  0.1  =  1/10", ink="ink-2"))
    body.append(text(16, 66, "binary:  0.0 0011 0011 0011 0011 …  (0011 repeating without end)", ink="ink-2"))
    x0, y = 22.0, 116.0
    spans = ((0, 1, "sign", "truth"), (1, 12, "exponent, 11 bits", "range"), (12, 64, "fraction, 52 bits", "pass"))
    word = sign + exponent + fraction
    for start, stop, name, ink in spans:
        left, right = x0 + start * CELL, x0 + stop * CELL
        body.append(f'<rect x="{left:.1f}" y="{y - 14:.1f}" width="{right - left:.1f}" height="20" '
                    f'style="fill:none;stroke:var(--{ink});stroke-width:1.4"/>')  # fmt: skip
        body.append(text(left + 2, y - (32 if start == 0 else 20), name, "start", ink, 10))
    body.append(_row(x0, y, word))
    e = int(exponent, 2)
    body.append(text(16, y + 32, f"sign 0: positive.   exponent {exponent}₂ = {e}, so E = {e} − 1023 = {e - 1023}.", ink="ink-2"))
    body.append(text(16, y + 52, "significand 1.1001 1001 … 1001 1010₂ (the leading 1 implied), rounded up in its last place", ink="ink-2"))
    exact = Fraction(0.1)
    shown = f"{exact.numerator * 10**55 // exact.denominator}"
    body.append(text(16, y + 78, f"stored: 0.{shown}  exactly", ink="range"))
    body.append(text(16, y + 98, f"= 1/10 + {number(float(exact - Fraction(1, 10)), 3)}", ink="truth"))
    return svg(width, y + 112, "The tenth as a decimal, a binary expansion, a binary64 number and its exact value", "".join(body))


# --- additions and a product aligned bit by bit ----------------------------------------------


def _aligned(x0, y, rows, guard_from):
    """Rows of (label, bits, ink) drawn under one another; columns from guard_from on shaded."""
    out = []
    count = max(len(bits) for _, bits, _ in rows)
    left = x0 + guard_from * CELL
    out.append(f'<rect x="{left:.1f}" y="{y - 14:.1f}" width="{(count - guard_from) * CELL:.1f}" '
               f'height="{len(rows) * 20 + 4:.1f}" style="fill:var(--refuse);fill-opacity:0.12"/>')  # fmt: skip
    for k, (label, bits, ink) in enumerate(rows):
        out.append(text(x0 - 8, y + 20 * k, label, "end", "ink-2", 10))
        out.append(_row(x0, y + 20 * k, bits, ink))
    return "".join(out)


def toy_addition():
    """3.25 + 0.6875 in a format of 4 significand bits: the smaller operand shifted to the
    larger's exponent, the exact sum, and its rounding to 4 bits, carried into a new binade."""
    a, b = Fraction(13, 4), Fraction(11, 16)
    exact = a + b
    s = toy_round(exact)
    assert (a, b) == (toy_round(a), toy_round(b)) and s == 4 and exact - s == Fraction(-1, 16)
    x0 = 190.0
    # columns: the places 2^2 down to 2^-4, seven of them
    def place(v):
        return bits_of(v, 2, 7)
    rows = [
        ("a = 1.101₂ × 2¹ = 3.25", place(a), "ink"),
        ("b = 1.011₂ × 2⁻¹ = 0.6875", place(b), "ink"),
        ("exact a + b = 3.9375", place(exact), "truth"),
        ("s = fl(a + b) = 1.000₂ × 2² = 4", place(s), "range"),
    ]
    body = [title(16, 22, "Adding in a format of four bits")]
    for k, label in enumerate(["2²", "2¹", "2⁰", "2⁻¹", "2⁻²", "2⁻³", "2⁻⁴"]):
        body.append(text(x0 + k * CELL * 2.2 + CELL, 44, label, "middle", "ink-3", 9))
    body.append(_spaced(x0, 66, [(lab, " ".join(bits), ink) for lab, bits, ink in rows]))
    body.append(segment(x0, 102, x0 + 7 * CELL * 2.2, 102, "ink-3", 1))
    body.append(text(16, 160, "Aligned, b’s significand moves two places right. The exact sum needs 6 bits, 1.11111₂ × 2¹;", ink="ink-2", size=10))
    body.append(text(16, 176, "kept to 4 bits it lies between 1.111₂ × 2¹ = 3.75 and 2² = 4, nearer 4; the error, s − (a + b), is 2⁻⁴.", ink="ink-2", size=10))
    return svg(560, 188, "Adding 3.25 and 0.6875 in a format of four significand bits", "".join(body))


def _spaced(x0, y, rows):
    out = []
    for k, (label, bits, ink) in enumerate(rows):
        out.append(text(x0 - 10, y + 20 * k, label, "end", "ink-2", 10))
        for j, bit in enumerate(bits.split(" ")):
            out.append(text(x0 + j * CELL * 2.2 + CELL, y + 20 * k, bit, "middle", ink, 12))
    return "".join(out)


def toy_product():
    """1.625 × 1.375 in a format of 4 significand bits: the 8-bit exact product of the two
    significands and its rounding."""
    a, b = Fraction(13, 8), Fraction(11, 8)
    exact = a * b
    p = toy_round(exact)
    assert p == Fraction(9, 4) and exact - p == Fraction(-1, 64)
    rows = [
        ("a = 1.101₂", bits_of(a, 1, 8), "ink"),
        ("b = 1.011₂", bits_of(b, 1, 8), "ink"),
        ("exact ab = 10.001111₂", bits_of(exact, 1, 8), "truth"),
        ("p = fl(ab) = 10.01₂", bits_of(p, 1, 8), "range"),
        ("ab − p = −2⁻⁶", bits_of(p - exact, 1, 8), "truth"),
    ]
    x0 = 190.0
    body = [title(16, 22, "Multiplying in a format of four bits")]
    for k, label in enumerate(["2¹", "2⁰", "2⁻¹", "2⁻²", "2⁻³", "2⁻⁴", "2⁻⁵", "2⁻⁶"]):
        body.append(text(x0 + k * CELL * 2.2 + CELL, 44, label, "middle", "ink-3", 9))
    body.append(_spaced(x0, 66, [(lab, " ".join(bits), ink) for lab, bits, ink in rows]))
    body.append(text(16, 180, "Four bits times four bits makes up to eight: 1.625 × 1.375 = 2.234375. Kept to four bits,", ink="ink-2", size=10))
    body.append(text(16, 196, "the product is 2.25; what was cut, 2⁻⁶ in size, has one bit and is a number of the format.", ink="ink-2", size=10))
    return svg(560, 208, "Multiplying 1.625 by 1.375 in a format of four significand bits", "".join(body))


def b64_addition():
    """0.1 + 0.2 in binary64, bit by bit: 0.1's significand shifted one place to 0.2's exponent,
    the exact sum of 54 places, renormalised, and rounded to 53 bits."""
    a, b = 0.1, 0.2
    s = a + b
    top, count = -2, 56  # the places 2^-2 down to 2^-57
    ex = Fraction(a) + Fraction(b)
    rows = [
        ("0.1 = 1.1001…1010₂ × 2⁻⁴", bits_of(Fraction(a), top, count), "ink"),
        ("0.2 = 1.1001…1010₂ × 2⁻³", bits_of(Fraction(b), top, count), "ink"),
        ("exact sum", bits_of(ex, top, count), "truth"),
        ("s = fl(0.1 + 0.2)", bits_of(Fraction(s), top, count), "range"),
    ]
    x0 = 150.0
    body = [title(16, 22, "0.1 + 0.2 in binary64, aligned")]
    body.append(text(x0 + CELL / 2, 44, "2⁻²", "middle", "ink-3", 9))
    body.append(text(x0 + 52 * CELL + CELL / 2, 44, "2⁻⁵⁴", "middle", "ink-3", 9))
    body.append(_aligned(x0, 66, rows, 53))
    body.append(segment(x0, 116, x0 + count * CELL, 116, "ink-3", 1))
    body.append(text(16, 160, "Columns are places of the binary point, 2⁻² at the left. The shaded columns lie past", ink="ink-2", size=10))
    body.append(text(16, 176, "the 53 bits s may keep. The exact sum has 1 0 0 in them, exactly half a place: a tie,", ink="ink-2", size=10))
    body.append(text(16, 192, f"and the even neighbour is the one above, so s = {s!r} and s − (0.1 + 0.2) = 2⁻⁵⁵.", ink="ink-2", size=10))
    cut = ex - Fraction(math.floor(ex * 2**54), 2**54)
    assert cut == Fraction(1, 2**55) and Fraction(s) - ex == Fraction(1, 2**55)
    return svg(x0 + count * CELL + 20, 204, "0.1 plus 0.2 in binary64, aligned bit by bit", "".join(body))


# --- TwoSum's error, exactly -----------------------------------------------------------------


def two_sum(a, b):
    """Knuth's TwoSum: s = fl(a + b) and e with s + e == a + b exactly."""
    s = a + b
    t = s - a
    return s, (a - (s - t)) + (b - t)


def two_sum_bits():
    """For 0.1 + 0.2 and for 10¹⁶ + 1: the sum s TwoSum returns and its error e, bit by bit on
    one axis of places; e lies past s's last place, and s + e is the exact sum."""
    body = [title(16, 22, "What TwoSum returns, bit by bit")]
    x0 = 150.0
    cases = (
        (0.1, 0.2, -2, 56, "places 2⁻² to 2⁻⁵⁷"),
        (1e16, 1.0, 53, 56, "places 2⁵³ to 2⁻²"),
    )
    y = 54
    for a, b, top, count, places in cases:
        s, e = two_sum(a, b)
        assert Fraction(s) + Fraction(e) == Fraction(a) + Fraction(b)
        sign = "−" if e < 0 else "+"
        body.append(text(16, y, f"a = {a!r}, b = {b!r}  ({places})", ink="ink", size=11))
        body.append(text(x0 - 8, y + 22, "s", "end", "range", 11))
        body.append(_row(x0, y + 22, bits_of(Fraction(s), top, count), "range"))
        body.append(text(x0 - 8, y + 42, f"|e|, e {sign}", "end", "truth", 11))
        body.append(_row(x0, y + 42, bits_of(abs(Fraction(e)), top, count), "truth"))
        body.append(text(16, y + 64, f"s = {s!r},  e = {sign}{number(abs(e), 4)},  s + e = a + b exactly", ink="ink-2", size=10))
        y += 100
    return svg(x0 + 56 * CELL + 20, y - 18, "TwoSum's sum and error, bit by bit, for two additions", "".join(body))


# --- a range through four operations ---------------------------------------------------------

CHAIN = (("0.1", None, Fraction(1, 10)), ("0.2", "+", Fraction(3, 10)), ("3", "×", Fraction(9, 10)), ("0.9", "−", Fraction(0)))


def chain_rows():
    """The ranges of 0.1, then + 0.2, × 3, − 0.9, each operand a decimal meant exactly:
    (what was done, value, radius, value − exact, whether the range holds the exact value)."""
    rows, q = [], None
    for written, op, exact in CHAIN:
        d = decimal(written, DIMENSIONLESS)
        q = d if op is None else q + d if op == "+" else q * d if op == "×" else q - d
        off = Fraction(q.value) - exact
        rows.append((written if op is None else f"{op} {written}", q.value, q.radius, float(off), abs(off) <= Fraction(q.radius)))
    return rows


def interval_chain():
    """Each step's range drawn about the exact result: a bar from value − radius to value +
    radius, less the exact value, in units of 10⁻¹⁶; the exact value is the zero line."""
    rows = chain_rows()
    frame = Frame(150, 30, 360, 170, (-2.6, 2.6), (len(rows) + 0.5, 0.5))
    body = [frame.axes([(v, f"{v:g}".replace("-", "−")) for v in (-2, -1, 0, 1, 2)], [], "(range − exact value) / 10⁻¹⁶", "")]
    body.append(segment(frame.x(0), frame.top, frame.x(0), frame.top + frame.height, "truth", 1.4, "4 3"))
    marks = []
    for k, (label, value, radius, off, holds) in enumerate(rows, start=1):
        lo, hi = (off - radius) * 1e16, (off + radius) * 1e16
        y = frame.y(k)
        marks.append(segment(frame.x(lo), y, frame.x(hi), y, "range", 6, opacity=0.35))
        marks.append(dots(frame, [(off * 1e16, k)], "range", 3.4))
        body.append(text(frame.left - 8, y + 4, label, "end", "ink", 11))
        body.append(text(frame.left + frame.width + 8, y + 4, f"{value!r} ± {number(radius, 2)}", "start", "ink-2", 9))
        assert holds
    body.append(clipped(frame, "inta-chain", "".join(marks)))
    body.append(key(160, 262, [("range", "the range, value ± radius", "band"), ("range", "the value held", "dot"),
                               ("truth", "the exact result", "dash")]))  # fmt: skip
    return svg(660, 320, "A range carried through four operations, drawn about the exact result", "".join(body))


# --- the spacing of the binary64 numbers, and three ways to sum ------------------------------


def spacing():
    """ulp(x) against x from 1/8 to 8 on logarithmic scales: a staircase that doubles at each
    power of two, between the lines u|x| and 2u|x|."""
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


def summation_rows():
    """Adding 0.1 n times: (n, the float sum's error, Kahan's compensated sum's error, the
    radius of decimal("0.1") added n times as a range, whether that range holds n/10)."""
    rows, total, kahan, carry, ranged, at = [], 0.0, 0.0, 0.0, decimal("0.1", DIMENSIONLESS), 0
    step = ranged
    for n in range(1, _SUM_CHECKS[-1] + 1):
        total += 0.1
        y = 0.1 - carry
        t = kahan + y
        carry = (t - kahan) - y
        kahan = t
        if n > 1:
            ranged = ranged + step
        if n == _SUM_CHECKS[at]:
            exact = Fraction(n, 10)
            holds = abs(Fraction(ranged.value) - exact) <= Fraction(ranged.radius)
            rows.append((n, abs(float(Fraction(total) - exact)), abs(float(Fraction(kahan) - exact)),
                         ranged.radius, holds))  # fmt: skip
            at += 1
    return rows


def summation():
    """The error of three sums of n tenths against n on logarithmic scales: plain binary64,
    Kahan's compensated sum, and the radius of the range."""
    rows = summation_rows()
    frame = Frame(76, 26, 420, 230, (5, 2e5), (1e-18, 1e-9), xlog=True, ylog=True)
    body = [frame.axes(decades(1, 5), decades(-18, -9, 3), "tenths added, n", "error, or radius")]
    marks = [
        line(frame, [(r[0], r[3]) for r in rows], "range", 2.0),
        line(frame, [(r[0], r[1]) for r in rows if r[1] > 0], "truth", 2.0),
        dots(frame, [(r[0], r[1]) for r in rows if r[1] > 0], "truth", 2.8),
        dots(frame, [(r[0], max(r[2], 2e-18)) for r in rows], "refuse", 3.0),
    ]
    body.append(clipped(frame, "inta-summation", "".join(marks)))
    last = rows[-1]
    body.append(text(frame.x(1e5) - 4, frame.y(last[3]) - 8, "± " + number(last[3], 2), "end", "range", 10))
    body.append(text(frame.x(1e5) - 4, frame.y(last[1]) + 15, number(last[1], 2), "end", "truth", 10))
    body.append(key(90, 46, [("range", "the range's radius, a proven bound"),
                             ("truth", "binary64, 0.1 added n times", "dot"),
                             ("refuse", "Kahan's compensated sum", "dot")]))  # fmt: skip
    return svg(520, 300, "Three sums of tenths and their errors", "".join(body))
