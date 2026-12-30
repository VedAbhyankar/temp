"""Interlude A's figures, "How a computer adds": a float's fields, additions and a product
aligned bit by bit, TwoSum's error beside the sum it belongs to, a range through four
operations, the spacing of the binary64 numbers, and three ways to sum.

Every bit and number drawn is computed here from Python's binary64 floats, checked in exact
fractions, or from the engine's Quantity (mathematics/core/quantity.py).
Each function returns one SVG element as text, for {{svg:inta.NAME}}.
"""

import math
import struct
from fractions import Fraction

from book_figures.ch0_marks import (
    Frame,
    arrow,
    bar,
    clipped,
    colour,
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
from mathematics.core.quantity import DIMENSIONLESS, decimal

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
    spans = ((0, 1, "sign", "truth"), (1, 12, "exponent", "range"), (12, 64, "fraction, 52 bits", "pass"))
    word = sign + exponent + fraction
    for start, stop, name, ink in spans:
        left, right = x0 + start * CELL, x0 + stop * CELL
        body.append(f'<rect x="{left:.1f}" y="{y - 14:.1f}" width="{right - left:.1f}" height="20" '
                    f'style="fill:none;stroke:var(--{ink});stroke-width:1.4"/>')  # fmt: skip
        body.append(text(left + 2, y - (32 if start == 0 else 20), name, "start", ink, 10))
    body.append(_row(x0, y, word))
    e = int(exponent, 2)
    body.append(text(16, y + 32, f"sign 0: positive.   exponent {exponent}₂ = {e}, so E = {e} − 1023 = −{1023 - e}.", ink="ink-2"))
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
    x0 = 216.0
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
        body.append(text(x0 + k * CELL * 2.6 + CELL, 44, label, "middle", "ink-3", 9))
    body.append(_spaced(x0, 66, [(lab, " ".join(bits), ink) for lab, bits, ink in rows]))
    body.append(segment(x0, 113, x0 + 7 * CELL * 2.6, 113, "ink-3", 1))
    return svg(436, 150, "Adding 3.25 and 0.6875 in a format of four significand bits", "".join(body))


def _spaced(x0, y, rows):
    out = []
    for k, (label, bits, ink) in enumerate(rows):
        out.append(text(x0 - 10, y + 20 * k, label, "end", "ink-2", 10))
        for j, bit in enumerate(bits.split(" ")):
            out.append(text(x0 + j * CELL * 2.6 + CELL, y + 20 * k, bit, "middle", ink, 12))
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
        body.append(text(x0 + k * CELL * 2.6 + CELL, 44, label, "middle", "ink-3", 9))
    body.append(_spaced(x0, 66, [(lab, " ".join(bits), ink) for lab, bits, ink in rows]))
    return svg(430, 170, "Multiplying 1.625 by 1.375 in a format of four significand bits", "".join(body))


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
    x0 = 190.0
    body = [title(16, 22, "0.1 + 0.2 in binary64, aligned")]
    body.append(text(x0 + CELL / 2, 44, "2⁻²", "middle", "ink-3", 9))
    body.append(text(x0 + 52 * CELL + CELL / 2, 44, "2⁻⁵⁴", "middle", "ink-3", 9))
    body.append(_aligned(x0, 66, rows, 53))
    body.append(segment(x0, 113, x0 + count * CELL, 113, "ink-3", 1))
    cut = ex - Fraction(math.floor(ex * 2**54), 2**54)
    assert cut == Fraction(1, 2**55) and Fraction(s) - ex == Fraction(1, 2**55)
    return svg(x0 + count * CELL + 20, 150, "0.1 plus 0.2 in binary64, aligned bit by bit", "".join(body))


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


def _box(cx, cy, lines, exact, width=170.0, height=38.0):
    """A node of a flow of operations: a box with its words; solid if the operation is exact,
    dashed and pink if it rounds."""
    ink = "range" if exact else "truth"
    dash = "" if exact else ";stroke-dasharray:5 3"
    out = [
        f'<rect x="{cx - width / 2:.1f}" y="{cy - height / 2:.1f}" width="{width:.1f}" height="{height:.1f}" '
        f'rx="4" style="fill:none;stroke:{colour(ink)};stroke-width:1.4{dash}"/>'
    ]
    if len(lines) == 1:
        out.append(text(cx, cy + 4, lines[0], "middle", "ink", 11))
    else:
        out.append(text(cx, cy - 4, lines[0], "middle", "ink", 10))
        out.append(text(cx, cy + 12, lines[1], "middle", "ink-2", 10))
    return "".join(out)


def _big(x):
    """An exact rational near 10¹⁶ written about it: 10¹⁶, 10¹⁶ + 1, 10¹⁶ − 1, or a small integer."""
    gap = x - 10**16
    if abs(x) < 10**6:
        return str(int(x)) if x == int(x) else number(float(x), 4)
    return "10¹⁶" if gap == 0 else f"10¹⁶ {'+' if gap > 0 else '−'} {abs(gap)}"


def two_sum_flow():
    """TwoSum's six operations on a = 1 and b = 10¹⁶ as a flow from the operands to e: each box
    gives the operation, its result, and, where it rounds, the exact result it rounded."""
    a, b = 1.0, 1e16
    s = a + b
    t = s - a
    a_kept = s - t
    d_a = a - a_kept
    d_b = b - t
    e = d_a + d_b
    exact = {
        "s": Fraction(s) == Fraction(a) + Fraction(b),
        "t": Fraction(t) == Fraction(s) - Fraction(a),
        "a′": Fraction(a_kept) == Fraction(s) - Fraction(t),
        "δ_a": Fraction(d_a) == Fraction(a) - Fraction(a_kept),
        "δ_b": Fraction(d_b) == Fraction(b) - Fraction(t),
        "e": Fraction(e) == Fraction(d_a) + Fraction(d_b),
    }
    assert Fraction(s) + Fraction(e) == Fraction(a) + Fraction(b)
    sums = {
        "s": Fraction(a) + Fraction(b),
        "t": Fraction(s) - Fraction(a),
    }

    def shown(name, value):
        if exact[name]:
            return f"= {_big(Fraction(value))}, exact"
        return f"= {_big(Fraction(value))}, from {_big(sums[name])}"

    body = [title(16, 22, "TwoSum on a = 1, b = 10¹⁶, operation by operation")]
    place = {"a": (90, 56), "b": (470, 56), "s": (280, 116), "t": (280, 181),
             "a′": (150, 246), "δ_b": (410, 246), "δ_a": (150, 311), "e": (280, 376)}  # fmt: skip
    edges = (
        ((90, 75), (270, 97)), ((470, 75), (290, 97)), ((280, 135), (280, 162)), ((90, 75), (195, 176)),
        ((205, 135), (140, 227)), ((250, 200), (170, 227)), ((310, 200), (390, 227)), ((480, 75), (480, 227)),
        ((150, 265), (150, 292)), ((30, 75), (65, 306)), ((150, 330), (250, 357)), ((410, 265), (310, 357)),
    )  # fmt: skip
    for (x1, y1), (x2, y2) in edges:
        body.append(arrow(x1, y1, x2 - x1, y2 - y1, "ink-3", 1.2, 6.0))
    body.append(_box(*place["a"], ["a = 1"], True))
    body.append(_box(*place["b"], ["b = 10¹⁶"], True))
    rows = (("s", "s = fl(a + b)", s), ("t", "t = fl(s − a)", t), ("a′", "a′ = fl(s − t)", a_kept),
            ("δ_b", "δ_b = fl(b − t)", d_b), ("δ_a", "δ_a = fl(a − a′)", d_a), ("e", "e = fl(δ_a + δ_b)", e))  # fmt: skip
    for name, words, value in rows:
        body.append(_box(*place[name], [words, shown(name, value)], exact[name]))
    body.append(text(16, 418, "Solid boxes: the operation is exact. Dashed: it rounds, from the exact", ink="ink-2", size=10))
    body.append(text(16, 432, "result given. e = 1 = (a + b) − s, the whole of what the sum lost.", ink="ink-2", size=10))
    return svg(560, 442, "TwoSum's six operations on 1 and 10 to the 16th, the two that round and the four that are exact", "".join(body))


# --- a range through four operations ---------------------------------------------------------

CHAIN = (("0.1", None, Fraction(1, 10)), ("0.2", "+", Fraction(3, 10)), ("3", "×", Fraction(9, 10)), ("0.9", "−", Fraction(0)))


def chain_rows():
    """The ranges of 0.1, then + 0.2, × 3, − 0.9, each operand a decimal meant exactly:
    (what was done, the quantity, its lower end − exact, its value − exact, its upper end − exact,
    whether the range holds the exact value), the offsets exact fractions as floats."""
    rows, q = [], None
    for written, op, exact in CHAIN:
        d = decimal(written, DIMENSIONLESS)
        q = d if op is None else q + d if op == "+" else q * d if op == "×" else q - d
        low, mid, high = (Fraction(x) - exact for x in (q.lower, q.value, q.upper))
        rows.append((written if op is None else f"{op} {written}", q, float(low), float(mid),
                     float(high), low <= 0 <= high))  # fmt: skip
    return rows


def interval_chain():
    """Each step's range drawn about the exact result: a bar from value − radius to value +
    radius, less the exact value, in units of 10⁻¹⁶; the exact value is the zero line."""
    rows = chain_rows()
    frame = Frame(70, 30, 330, 170, (-3.8, 4.8), (len(rows) + 0.5, 0.5))
    body = [frame.axes([(v, f"{v:g}".replace("-", "−")) for v in (-3, -2, -1, 0, 1, 2, 3, 4)], [], "(range − exact value) / 10⁻¹⁶", "")]
    body.append(segment(frame.x(0), frame.top, frame.x(0), frame.top + frame.height, "truth", 1.4, "4 3"))
    marks = []
    for k, (label, _, low, off, high, holds) in enumerate(rows, start=1):
        lo, hi = low * 1e16, high * 1e16
        y = frame.y(k)
        marks.append(segment(frame.x(lo), y, frame.x(hi), y, "range", 6, opacity=0.35))
        marks.append(dots(frame, [(off * 1e16, k)], "range", 3.4))
        body.append(text(frame.left - 8, y + 4, label, "end", "ink", 11))
        assert holds
    body.append(clipped(frame, "inta-chain", "".join(marks)))
    body.append(key(80, 262, [("range", "the range, from its lower end to its upper", "band"), ("range", "the value held", "dot"),
                               ("truth", "the exact result", "dash")]))  # fmt: skip
    return svg(420, 320, "A range carried through four operations, drawn about the exact result", "".join(body))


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
    body.append(text(frame.x(1.0) - 6, frame.y(math.ulp(1.0)) - 6, "ulp(1) = 2⁻⁵² = 2.2 × 10⁻¹⁶", "end", "range", 10))
    body.append(key(90, 46, [("range", "ulp(x), the spacing"), ("truth", "2u|x|", "dash"), ("truth", "u|x|, u = 2⁻⁵³", "dotted")]))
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
    frame = Frame(76, 26, 420, 230, (5, 2e5), (1e-18, 1e-6), xlog=True, ylog=True)
    body = [frame.axes(decades(1, 5), decades(-18, -6, 3), "tenths added, n", "error, or radius")]
    marks = [
        line(frame, [(r[0], r[3]) for r in rows], "range", 2.0),
        line(frame, [(r[0], r[1]) for r in rows if r[1] > 0], "truth", 2.0),
        dots(frame, [(r[0], r[1]) for r in rows if r[1] > 0], "truth", 2.8),
        dots(frame, [(r[0], max(r[2], 2e-18)) for r in rows], "refuse", 3.0),
    ]
    body.append(clipped(frame, "inta-summation", "".join(marks)))
    last = rows[-1]
    body.append(key(90, 46, [("range", f"the range's radius, a proven bound ({number(last[3], 2)} at 10⁵)"),
                             ("truth", f"binary64, 0.1 added n times ({number(last[1], 2)})", "dot"),
                             ("refuse", "Kahan's compensated sum", "dot")]))  # fmt: skip
    return svg(520, 300, "Three sums of tenths and their errors", "".join(body))


def three_sevenths():
    """3 ÷ 7 as quantities of exact operands: the quotient's range, its ends moved one step out."""
    from mathematics.core.quantity import Quantity

    return Quantity(3.0) / Quantity(7.0)


def directed_rounding():
    """0.1 + 0.2 enclosed: the binary64 numbers s⁻, s and s⁺ about the computed sum, the exact
    sum 2⁻⁵⁵ below s, the interval TwoSum's sign of e gives, and the one-step interval."""
    a, b = 0.1, 0.2
    s, e = two_sum(a, b)
    below, above = math.nextafter(s, 0.0), math.nextafter(s, 1.0)
    q = s - below
    exact = Fraction(a) + Fraction(b)
    assert e < 0 and below == 0.3 and q == above - s == 2.0**-54 and exact - Fraction(s) == Fraction(e) == Fraction(-q) / 2
    frame = Frame(60, 40, 400, 80, (-1.5, 1.5), (0.0, 1.0))
    base = 86.0
    body = [title(16, 22, "The sum of a tenth and two tenths, enclosed")]
    body.append(segment(frame.x(-1.5), base, frame.x(1.5), base, "ink-3", 1.2))
    for k, name, value in ((-1, "s⁻", below), (0, "s", s), (1, "s⁺", above)):
        body.append(segment(frame.x(k), base - 12, frame.x(k), base + 12, "ink", 1.6))
        body.append(text(frame.x(k), base + 28, name, "middle", "ink", 11))
        body.append(text(frame.x(k), base + 42, repr(value), "middle", "ink-2", 9))
    place = float((exact - Fraction(s)) / Fraction(q))
    body.append(segment(frame.x(place), base - 22, frame.x(place), base, "truth", 2.2))
    body.append(text(frame.x(place), base - 28, "a + b, exact", "middle", "truth", 10))
    body.append(text(16, 152, "TwoSum, e < 0: [∇(a + b), Δ(a + b)] = [s⁻, s]", ink="range", size=10))
    body.append(segment(frame.x(-1), 162, frame.x(0), 162, "range", 4.0))
    body.append(text(16, 186, "one step outward each way: [s⁻, s⁺], twice as wide", ink="ink-2", size=10))
    body.append(segment(frame.x(-1), 196, frame.x(1), 196, "ink-3", 4.0))
    body.append(text(16, 222, "The spacing here is 2⁻⁵⁴; e = −2⁻⁵⁵, so s lies above the exact sum:", ink="ink-2", size=10))
    body.append(text(16, 236, "Δ(a + b) = s, and ∇(a + b) is the number below it, the stored 0.3.", ink="ink-2", size=10))
    return svg(520, 246, "The binary64 numbers about 0.1 plus 0.2, the exact sum between two of them, and the two enclosures", "".join(body))


# --- a step that vanishes, far from the origin -------------------------------------------------

AU = 149597870700.0  # the astronomical unit in metres, exact by IAU 2012 Resolution B2
STEP = 1e-3 * 0.01  # 1 mm/s for 0.01 s: the crawling ball's step, in metres
STEPS = 10**5  # a thousand seconds of steps, a metre of crawling


def vanishing_step():
    """The binary64 numbers near 1 au, 2⁻¹⁵ m apart, the exact place 1 au + 10 μm, and the
    midpoint between 1 au and its upper neighbour: the step falls short of the midpoint, and the
    sum rounds back to 1 au."""
    q = math.ulp(AU)
    assert AU + STEP == AU and q == 2.0**-15
    frame = Frame(60, 58, 440, 70, (-2.6, 2.6), (0.0, 1.0))
    base = frame.y(0.3)
    body = [title(16, 22, "The binary64 numbers near 1 au")]
    body.append(segment(frame.left, base, frame.left + frame.width, base, "ink-3", 1.2))
    names = {-2: "− 2q", -1: "1 au − q", 0: "1 au", 1: "1 au + q", 2: "+ 2q"}
    for k in range(-2, 3):
        x = frame.x(k)
        body.append(segment(x, base - 14, x, base + 14, "ink", 1.6))
        body.append(text(x, base + 30, names[k], "middle", "ink-2", 10))
    exact = STEP / q
    body.append(segment(frame.x(0.5), base - 10, frame.x(0.5), base + 10, "ink-3", 1.2, "3 3"))
    body.append(text(frame.x(0.5) + 6, base - 30, "midpoint, 15.26 μm", "start", "ink-2", 10))
    body.append(segment(frame.x(exact), base - 20, frame.x(exact), base, "truth", 2.2))
    body.append(text(frame.x(exact) - 6, base - 24, "1 au + 10 μm", "end", "truth", 10))
    body.append(text(16, 162, f"q = 2⁻¹⁵ m = {number(q * 1e6, 4)} μm; the step of 10 μm is {number(exact, 3)} q,", ink="ink-2", size=10))
    body.append(text(16, 178, "short of the midpoint, so fl(1 au + 10 μm) = 1 au: the step is lost.", ink="ink-2", size=10))
    return svg(520, 192, "The binary64 numbers near one astronomical unit, and a step of 10 micrometres between two of them", "".join(body))


def crawler_rows(every=10**4):
    """The ball crawling 10 μm a step for 10⁵ steps, its place held four ways. At every `every`
    steps: (n, the exact distance moved, the distance from an origin on the table, from 1 au in
    plain binary64, from 1 au by the compensated sum, the range's lower and upper ends less 1 au),
    each worked in exact fractions and given in metres."""
    from mathematics.core.quantity import METRE, Quantity

    far = comp = AU
    near = carry = 0.0
    ranged, step = Quantity(AU, METRE), Quantity(STEP, METRE)
    rows = [(0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)]
    for n in range(1, STEPS + 1):
        far = far + STEP
        near = near + STEP
        y = STEP - carry
        t = comp + y
        carry = (t - comp) - y
        comp = t
        ranged = ranged + step
        if n % every == 0:
            exact = n * Fraction(STEP)
            lo, hi = Fraction(ranged.lower) - Fraction(AU), Fraction(ranged.upper) - Fraction(AU)
            assert lo <= exact <= hi
            rows.append((n, float(exact), near, float(Fraction(far) - Fraction(AU)),
                         float(Fraction(comp) - Fraction(AU)), float(lo), float(hi)))  # fmt: skip
    return rows


def crawler():
    """The distance moved against the number of steps, for the four ways of holding the place."""
    rows = crawler_rows(2000)
    frame = Frame(70, 30, 420, 200, (0, STEPS), (-0.15, 3.3))
    xt = [(k * 20000, f"{k * 20000:,}".replace(",", " ")) for k in range(6)]
    yt = [(v, f"{v:g}") for v in (0, 1, 2, 3)]
    body = [frame.axes(xt, yt, "steps of 10 μm, n", "distance moved (m)")]
    upper = " ".join(f"{frame.x(r[0]):.1f},{frame.y(r[6]):.1f}" for r in rows)
    lower = " ".join(f"{frame.x(r[0]):.1f},{frame.y(r[5]):.1f}" for r in reversed(rows))
    marks = [
        f'<polygon points="{upper} {lower}" style="fill:var(--range);fill-opacity:0.16;'
        f'stroke:var(--range);stroke-width:0.8"/>',
        line(frame, [(r[0], r[1]) for r in rows], "truth", 1.4, "5 4"),
        line(frame, [(r[0], r[4]) for r in rows], "pass", 2.0),
        line(frame, [(r[0], r[3]) for r in rows], "refuse", 2.4),
    ]
    body.append(clipped(frame, "inta-crawler", "".join(marks)))
    last = rows[-1]
    body.append(key(84, 280, [
        ("truth", "exact, n × 10 μm, and from the table's origin", "dash"),
        ("pass", f"from 1 au, the lost part carried: {number(last[4], 6)} m at the end"),
        ("refuse", "from 1 au, plain sums: 0 m at every step"),
        ("range", f"from 1 au, the range: [0, {number(last[6], 4)}] m at the end", "band"),
    ], size=10))  # fmt: skip
    return svg(540, 350, "A ball crawling a metre, its place held four ways", "".join(body))


# --- Sterbenz's lemma on a ruler of four bits ---------------------------------------------------


def sterbenz():
    """A format of four significand bits from 0 to 4. b = 1.375 and a = 2.5 lie within a factor
    of two, and a − b = 1.125 is a whole number of b's quantum no larger than b, a mark; a = 3.5
    lies beyond 2b, and a − b = 2.125 falls between two marks."""
    marks = sorted({toy_round(Fraction(k, 64)) for k in range(16, 256)})
    frame = Frame(30, 40, 480, 160, (0.0, 4.0), (0.0, 3.0))
    body = [title(16, 22, "Sterbenz's lemma on a ruler of four bits")]
    b = Fraction(11, 8)
    for y, words, a in ((2.4, "b = 1.375, a = 2.5: a ≤ 2b", Fraction(5, 2)),
                        (0.9, "b = 1.375, a = 3.5: a > 2b", Fraction(7, 2))):  # fmt: skip
        base = frame.y(y)
        body.append(segment(frame.x(0), base, frame.x(4), base, "ink-3", 1.0))
        for m in marks:
            body.append(segment(frame.x(float(m)), base - 5, frame.x(float(m)), base + 5, "ink-3", 1.0))
        diff = a - b
        on = toy_round(diff) == diff
        ink = "pass" if on else "fail"
        body.append(text(frame.x(0), base - 30, words, "start", "ink", 11))
        body.append(dots(frame, [(float(b), y), (float(a), y)], "range", 3.6))
        body.append(text(frame.x(float(b)), base + 20, "b", "middle", "range", 11))
        body.append(text(frame.x(float(a)), base + 20, "a", "middle", "range", 11))
        body.append(segment(frame.x(0), base - 12, frame.x(float(diff)), base - 12, ink, 2.4))
        body.append(text(frame.x(float(diff)) + 6, base - 14, f"a − b = {float(diff):g}, {'a mark' if on else 'between two marks'}", "start", ink, 10))
    for v in (0, 1, 2, 3, 4):
        body.append(text(frame.x(v), frame.y(0.0) + 4, str(v), "middle", "ink-2", 10))
    body.append(text(16, frame.y(0.0) + 24, "Marks: the format's numbers, 1/8 apart from 1 to 2 and 1/4 apart from 2 to 4.", "start", "ink-2", 10))
    return svg(560, 250, "Sterbenz's lemma on a ruler of four significand bits", "".join(body))


# --- a turned displacement, and its length ------------------------------------------------------


def turned_rows():
    """(degrees, the binary64 length less 5 m, the range's lower and upper ends less 5 m), in units
    of ulp(5) = 2⁻⁵⁰ m, for (5, 0) m turned through each whole degree from 0° to 90°. The range is
    the magnitude of the vector of the stored components; it holds their exact length and 5 m."""
    from mathematics.core.quantity import METRE, Quantity
    from mathematics.geometry.vector import Vector2

    q = math.ulp(5.0)
    rows = []
    for deg in range(91):
        angle = math.radians(deg)
        x, y = 5.0 * math.cos(angle), 5.0 * math.sin(angle)
        m = Vector2(Quantity(x, METRE), Quantity(y, METRE)).magnitude()
        squared = Fraction(x) ** 2 + Fraction(y) ** 2
        assert Fraction(m.lower) ** 2 <= squared <= Fraction(m.upper) ** 2 and m.lower <= 5.0 <= m.upper
        rows.append((deg, (math.sqrt(x * x + y * y) - 5.0) / q, (m.lower - 5.0) / q, (m.upper - 5.0) / q))
    return rows


def turned_lengths():
    """The binary64 length of (5, 0) m turned through each whole degree, less 5 m, in units of
    2⁻⁵⁰ m, with the range of the length."""
    rows = turned_rows()
    frame = Frame(70, 30, 430, 170, (-2, 92), (-2.6, 2.6))
    xt = [(v, f"{v}°") for v in (0, 15, 30, 45, 60, 75, 90)]
    yt = [(v, f"{v:+d}".replace("-", "−").replace("+0", "0")) for v in (-2, -1, 0, 1, 2)]
    body = [frame.axes(xt, yt, "angle turned", "length − 5 m, in units of 2⁻⁵⁰ m")]
    marks = [bar(frame, r[0], r[2], r[3], "range", 1.4, 2.0) for r in rows]
    marks.append(dots(frame, [(r[0], r[1]) for r in rows], "truth", 2.6))
    body.append(clipped(frame, "inta-turned", "".join(marks)))
    off = sum(1 for r in rows if r[1] != 0)
    body.append(key(84, 256, [("truth", f"√(x² + y²) in binary64: {off} of 91 angles miss 5 m", "dot"),
                              ("range", "the range of the length, which holds 5 m at every angle")], size=10))  # fmt: skip
    return svg(520, 300, "The length of a turned displacement, computed in binary64, against 5 m", "".join(body))


# --- a dot product that cancels -------------------------------------------------------------


def binary64_nearest(q):
    """The binary64 number nearest the exact nonzero dyadic rational q, ties to the even significand
    (IEEE 754-2019, 4.3.1): q = n/d lies in [2^e, 2^(e+1)), its quantum is 2^k with
    k = max(e − 52, −1074) (the subnormals' quantum below 2^−1022), and the significand
    m = n/(d 2^k) is rounded to an integer, half to even. m ≤ 2^53 after the carry, so m 2^k is a
    binary64 number unless it reaches 2^1024: OverflowError, as math.fma raises."""
    n, d = abs(q.numerator), q.denominator
    e = n.bit_length() - d.bit_length()  # 2^(e−1) < n/d < 2^(e+1)
    if n << max(0, -e) < d << max(0, e):  # n/d < 2^e
        e -= 1
    k = max(e - 52, -1074)
    m, r = divmod(n << max(0, -k), d << max(0, k))  # n/(d 2^k) = m + r/den
    den = d << max(0, k)
    if 2 * r > den or (2 * r == den and m & 1):
        m += 1
    if k >= 0 and m << k >= 1 << 1024:
        raise OverflowError("overflow in fma")
    return math.copysign(math.ldexp(m, k), q)


def fma(x, y, z):
    """x × y + z with one rounding, the fused multiply-add of IEEE 754-2019, 5.4.1: the exact value
    in fractions.Fraction, rounded once by binary64_nearest. math.fma (Python 3.13) gives the same
    bits; this one runs on 3.11. An exact zero takes the sign of x × y + z with the product exact:
    the common sign of x × y and z when both are zeros of one sign, else +0 (6.3); a nonzero value
    too small to round to a subnormal keeps its sign. A NaN in gives NaN; an invalid operation
    (∞ × 0, ∞ − ∞) raises ValueError and an overflow from finite operands OverflowError, as
    math.fma does."""
    if any(math.isnan(v) for v in (x, y, z)):
        return math.nan
    if not all(math.isfinite(v) for v in (x, y, z)):
        if math.isfinite(x) and math.isfinite(y):
            return z  # a finite product is exact, and ∞ absorbs it
        product = x * y  # ∞ × a nonzero number is ∞ exactly; ∞ × 0 is invalid
        result = product + z
        if math.isnan(result):
            raise ValueError("invalid operation in fma")
        return result
    exact = Fraction(x) * Fraction(y) + Fraction(z)
    if exact == 0:
        product_sign = math.copysign(1.0, x) * math.copysign(1.0, y)
        if z == 0 and product_sign == math.copysign(1.0, z):  # exact 0 with z = 0: x × y = 0
            return math.copysign(0.0, z)
        return 0.0
    return binary64_nearest(exact)


def dot2(xs, ys):
    """Ogita, Rump and Oishi's Dot2: a dot product as if computed in twice the working precision,
    from TwoProduct (by the fused multiply-add) and TwoSum, then rounded once."""
    p = xs[0] * ys[0]
    s = fma(xs[0], ys[0], -p)
    for a, b in zip(xs[1:], ys[1:]):
        h = a * b
        r = fma(a, b, -h)
        p, q = two_sum(p, h)
        s = s + (q + r)
    return p + s


APPROACH = ((1.0 + 2.0**-52, -1.0), (1.0 - 2.0**-53, 1.0))  # r in metres, v in metres a second


SQUARED = ((1.0 + 2.0**-52, 1.0), (1.0 + 2.0**-52, -1.0 - 2.0**-51))  # the pair of the problem on the sign of r · v


def approach(pair=APPROACH):
    """r · v for a pair (r, v): (plain binary64, Dot2, the exact value, the engine's ranged dot)."""
    from mathematics.core.quantity import METRE, METRE_PER_SECOND, Quantity
    from mathematics.geometry.vector import Vector2

    r, v = pair
    plain = r[0] * v[0] + r[1] * v[1]
    exact = sum(Fraction(a) * Fraction(b) for a, b in zip(r, v))
    ranged = Vector2(*(Quantity(a, METRE) for a in r)).dot(Vector2(*(Quantity(b, METRE_PER_SECOND) for b in v)))
    assert Fraction(dot2(r, v)) == exact and Fraction(ranged.lower) <= exact <= Fraction(ranged.upper)
    return plain, dot2(r, v), float(exact), ranged


def approach_bits():
    """The first product of r · v exact, rounded, and its error, bit by bit from 2⁰ to 2⁻¹⁰⁵:
    the rounding drops the part that decides the sign of the sum."""
    r, v = APPROACH
    first = Fraction(r[0]) * Fraction(v[0])
    count, cell, x0 = 106, 4.2, 120.0
    body = [title(16, 22, "The first product of r · v, bit by bit")]
    y = 52
    for label, value, ink in (("rₓvₓ, exact", first, "truth"), ("fl(rₓvₓ)", Fraction(r[0] * v[0]), "range"),
                              ("its error e", first - Fraction(r[0] * v[0]), "pass")):  # fmt: skip
        body.append(text(x0 - 8, y, label, "end", ink, 10))
        for k, bit in enumerate(bits_of(value, 0, count)):
            style = f"fill:var(--{ink})" if bit == "1" else "fill:none;stroke:var(--ink-3);stroke-width:0.3"
            body.append(f'<rect x="{x0 + k * cell:.1f}" y="{y - 9:.1f}" width="{cell - 0.6:.1f}" height="11" style="{style}"/>')
        y += 22
    for place, name in ((0, "2⁰"), (53, "2⁻⁵³"), (105, "2⁻¹⁰⁵")):
        body.append(text(x0 + place * cell + cell / 2, y, name, "middle", "ink-2", 9))
    plain, exact_dot, _, _ = approach()
    body.append(text(16, y + 22, f"plain: fl(rₓvₓ) + r_y v_y = 1 − 1 = {plain:g};  with e kept: r · v = {number(exact_dot, 4)} m²/s, exactly", ink="ink-2", size=10))
    return svg(x0 + count * cell + 16, y + 36, "The first product of a dot product that cancels, bit by bit", "".join(body))


# --- the answers to the problems ----------------------------------------------------------------


def answers():
    """The numerical answers of the interlude's problems, worked as the book is built."""
    out = {}
    # the least power of two from which a step of 10 μm is lost: half an ulp there exceeds the step
    e = 0
    while 0.5 * math.ulp(2.0**e) <= STEP:
        e += 1
    out["lost_from"] = e
    out["ulp_lost_from"] = math.ulp(2.0**e)
    a, b = -0.3, 1.0
    s = a + b
    t = s - a
    out["two_sum_case"] = (s, t, s - t, a - (s - t), b - t, two_sum(a, b)[1])
    third = 1.0 / 3.0
    c = 134217729.0 * third
    high = c - (c - third)
    out["split_third"] = (c, c - third, high, third - high)
    out["tenth_pair"] = (0.1 + 0.2, math.nextafter(0.1 + 0.2, 0.0))
    total = 0.0
    for _ in range(STEPS):
        total += STEP
    out["table_drift"] = float(Fraction(total) - STEPS * Fraction(STEP))
    return out


# --- Interlude A of the rewrite, "Numbers in a machine": the stepped fall ---------------------
#
# Chapter 5's recipe for a uniformly accelerated fall, followed beat by beat: add the gain g dt to the speed, add
# the mean of the old and new speeds times dt to the distance. Run three ways: in binary64; in exact fractions of
# the decimals g = 9.80665 m/s² and dt (the true recipe); and as engine Quantities whose two ends are rounded
# outward (mathematics/core/quantity.py). The world STEPPED_FALL runs the same fall in the planet's real pull on the
# general solver; its answers are read from inta_runs.json, which inta_runs.py writes.

G_TEXT = "9.80665"  # standard gravity, m/s², exact by definition (CGPM 1901)


def recipe_rows(dt_text="0.1", seconds=4):
    """The recipe at the end of each whole second: (second, binary64 distance, exact distance as a Fraction,
    the Quantity's lower and upper ends, the Quantity's value), distances in metres. Asserts that every
    Quantity holds the exact distance and that its value is the binary64 distance."""
    from mathematics.core.quantity import (
        METRE,
        METRE_PER_SECOND,
        METRE_PER_SECOND_SQUARED,
        SECOND,
        Quantity,
    )

    g, dt = float(G_TEXT), float(dt_text)
    g_exact, dt_exact = Fraction(G_TEXT), Fraction(dt_text)
    per_second = round(1 / dt_exact)
    gq, dq, half = decimal(G_TEXT, METRE_PER_SECOND_SQUARED), decimal(dt_text, SECOND), decimal("0.5", DIMENSIONLESS)
    v = x = 0.0
    ve = xe = Fraction(0)
    vq, xq = Quantity(0.0, METRE_PER_SECOND), Quantity(0.0, METRE)
    rows = []
    for n in range(1, per_second * seconds + 1):
        v_new = v + g * dt
        x = x + (v + v_new) / 2 * dt
        v = v_new
        ve_new = ve + g_exact * dt_exact
        xe = xe + (ve + ve_new) / 2 * dt_exact
        ve = ve_new
        vq_new = vq + gq * dq
        xq = xq + (vq + vq_new) * half * dq
        vq = vq_new
        if n % per_second == 0:
            assert Fraction(xq.lower) <= xe <= Fraction(xq.upper) and xq.value == x
            rows.append((n // per_second, x, xe, xq.lower, xq.upper, xq.value))
    return rows


def recipe_errors(dt_text="0.001", seconds=4, every=40):
    """Every `every` beats: (beat, |binary64 − exact| in metres, the Quantity's half-width, half the spacing at the
    binary64 distance)."""
    from mathematics.core.quantity import (
        METRE,
        METRE_PER_SECOND,
        METRE_PER_SECOND_SQUARED,
        SECOND,
        Quantity,
    )

    g, dt = float(G_TEXT), float(dt_text)
    g_exact, dt_exact = Fraction(G_TEXT), Fraction(dt_text)
    gq, dq, half = decimal(G_TEXT, METRE_PER_SECOND_SQUARED), decimal(dt_text, SECOND), decimal("0.5", DIMENSIONLESS)
    v = x = 0.0
    ve = xe = Fraction(0)
    vq, xq = Quantity(0.0, METRE_PER_SECOND), Quantity(0.0, METRE)
    rows = []
    for n in range(1, round(seconds / dt_exact) + 1):
        v_new = v + g * dt
        x = x + (v + v_new) / 2 * dt
        v = v_new
        ve_new = ve + g_exact * dt_exact
        xe = xe + (ve + ve_new) / 2 * dt_exact
        ve = ve_new
        vq_new = vq + gq * dq
        xq = xq + (vq + vq_new) * half * dq
        vq = vq_new
        if n % every == 0:
            rows.append((n, abs(float(Fraction(x) - xe)), (xq.upper - xq.lower) / 2, math.ulp(x) / 2))
    return rows


def recipe_ratios(dt_text="0.1"):
    """The distance in each of the first four seconds over the distance in the first, from the binary64 recipe."""
    xs = [r[1] for r in recipe_rows(dt_text)]
    gains = [xs[0]] + [xs[i] - xs[i - 1] for i in range(1, 4)]
    return [gain / gains[0] for gain in gains]


def run_record():
    """The answers of worlds/book/STEPPED_FALL.scene as inta_runs.py recorded them."""
    import json
    from pathlib import Path

    return json.loads(Path(__file__).with_name("inta_runs.json").read_text())


def run_answer(name):
    """(value, lower, upper) of one answer of the stepped fall's run."""
    a = run_record()["answers"][name]
    return a["value"], a["lower"], a["upper"]


def planet_check():
    """The first-order effect of a pull that grows with descent, for the check of the run against the odd numbers.

    With g₀ = GM/r₀² at the start, r₀ = R + 100 m, the pull after a descent d is g₀(1 + 2d/r₀) to first order, and
    the distance fallen in time t is ½ g₀ t² (1 + k t²), k = g₀/(6 r₀) per second squared. The distance in the
    n-th second over the first is then (2n − 1) + k (n⁴ − (n − 1)⁴ − (2n − 1)) to first order in k.
    Returns (g₀, k, [the three predicted ratios for n = 2, 3, 4], the predicted fall in the first second)."""
    rec = run_record()
    r0 = rec["R"] + rec["height_m"]
    g0 = rec["GM"] / r0**2
    k = g0 / (6 * r0)
    ratios = [(2 * n - 1) + k * (n**4 - (n - 1) ** 4 - (2 * n - 1)) for n in (2, 3, 4)]
    return g0, k, ratios, 0.5 * g0 * (1 + k)


def stepped_fall_rounding():
    """The recipe's rounding against its enclosure and the run's: on logarithmic scales against the beat, the
    error of the binary64 recipe at a step of 1 ms, half the spacing at its distance, the half-width of the
    Quantity that encloses the exact recipe, and, at the four whole seconds, the half-width of the range the
    world's run proves for the distance fallen."""
    rows = recipe_errors("0.001", 4, 20)
    frame = Frame(78, 26, 420, 240, (0, 4000), (1e-17, 1e-5), ylog=True)
    xt = [(k * 1000, f"{k * 1000:,}".replace(",", " ")) for k in range(5)]
    body = [frame.axes(xt, decades(-17, -5, 2), "beats of 1 ms, n", "metres")]
    marks = [
        line(frame, [(r[0], r[3]) for r in rows], "ink-3", 1.2, "2 3"),
        line(frame, [(r[0], r[2]) for r in rows], "range", 2.0),
        dots(frame, [(r[0], r[1]) for r in rows if r[1] > 0], "truth", 1.6),
    ]
    world = [(1000 * s, (run_answer(f"fall_{s}")[2] - run_answer(f"fall_{s}")[1]) / 2) for s in (1, 2, 3, 4)]
    marks.append(dots(frame, world, "pass", 4.0, hollow=True))
    body.append(clipped(frame, "inta-stepped", "".join(marks)))
    last = rows[-1]
    body.append(key(92, 322, [
        ("pass", f"half-width of the run's enclosure, the planet's pull ({number(world[-1][1], 2)} m at 4 s)", "dot"),
        ("range", f"half-width of the recipe's enclosure ({number(last[2], 2)} m at 4 s)"),
        ("truth", f"the binary64 recipe's error ({number(last[1], 2)} m at 4 s)", "dot"),
        ("ink-3", "half the spacing at the distance", "dotted"),
    ], size=10))  # fmt: skip
    return svg(540, 394, "The rounding of a stepped fall against its enclosure", "".join(body))


def recipe_compensated(dt_text="0.001", seconds=4, speed_too=True):
    """The recipe in binary64 with Kahan's compensated summation of the distance, and of the speed when speed_too:
    (the distance at the end, its error against the exact recipe in metres)."""
    g, dt = float(G_TEXT), float(dt_text)
    g_exact, dt_exact = Fraction(G_TEXT), Fraction(dt_text)
    v = x = carry_x = carry_v = 0.0
    ve = xe = Fraction(0)
    for _ in range(round(seconds / dt_exact)):
        if speed_too:
            y = g * dt - carry_v
            t = v + y
            carry_v = (t - v) - y
            v_new = t
        else:
            v_new = v + g * dt
        y = (v + v_new) / 2 * dt - carry_x
        t = x + y
        carry_x = (t - x) - y
        x, v = t, v_new
        ve_new = ve + g_exact * dt_exact
        xe = xe + (ve + ve_new) / 2 * dt_exact
        ve = ve_new
    return x, float(Fraction(x) - xe)
