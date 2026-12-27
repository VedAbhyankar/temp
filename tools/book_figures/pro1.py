"""Prologue 1's figures and numbers, "Number and ratio": each worked in exact fractions
(fractions.Fraction) from the figures its sources print, cited where they are held.

Each figure function returns one SVG element as text, for {{svg:pro1.NAME}}; the number
functions return what the text reads with {{eval:pro1.NAME(...)}}.
"""

import math
from fractions import Fraction

from book_figures.ch0_marks import Frame, number, segment, svg, text, ticks

# --- sexagesimal place value (Neugebauer and Sachs 1945) ------------------------------------

YBC_DIGITS = (1, 24, 51, 10)  # the diagonal's number on YBC 7289, read with one whole place
YBC_PRODUCT = (42, 25, 35)  # the number written below it


def from_places(places, whole=1):
    """The number a run of sexagesimal places stands for, the first `whole` of them whole:
    from_places((1, 24, 51, 10)) is 1;24,51,10 = 30547/21600."""
    value = Fraction(0)
    for k, digit in enumerate(places):
        value += Fraction(digit) * Fraction(60) ** (whole - 1 - k)
    return value


def to_places(x, places):
    """(whole part, [the first `places` sexagesimal places of the fraction]) of x >= 0, cut
    (not rounded) after the last."""
    x = Fraction(x)
    whole = math.floor(x)
    rest, digits = x - whole, []
    for _ in range(places):
        rest *= 60
        digit = math.floor(rest)
        digits.append(digit)
        rest -= digit
    return whole, digits


def written(x, places):
    """x in Neugebauer's notation, "1;24,51,10", cut after `places` places."""
    whole, digits = to_places(x, places)
    return f"{whole};" + ",".join(str(d) for d in digits)


def ybc():
    """1;24,51,10 as an exact fraction."""
    return from_places(YBC_DIGITS)


def ybc_short_of_two():
    """2 − (1;24,51,10)², exact."""
    return 2 - ybc() ** 2


def ybc_below_root_two():
    """√2 − 1;24,51,10, in binary64 (the root is the one float rounding of √2)."""
    return math.sqrt(2) - float(ybc())


def averaged(steps, start=Fraction(3, 2)):
    """x, (x + 2/x)/2, ... from `start`: the list of `steps` + 1 values."""
    values = [Fraction(start)]
    for _ in range(steps):
        x = values[-1]
        values.append((x + 2 / x) / 2)
    return values


def side_diagonal(count):
    """The side and diagonal numbers (s, d): (1, 1), then (s + d, 2s + d), `count` pairs."""
    pairs = [(1, 1)]
    while len(pairs) < count:
        s, d = pairs[-1]
        pairs.append((s + d, 2 * s + d))
    return pairs


def reciprocal_rows():
    """The regular numbers from 2 to 81 and their reciprocals in sexagesimal places,
    as the Old Babylonian tables list them: (n, "0;30")."""
    rows = []
    for n in range(2, 82):
        m = n
        for p in (2, 3, 5):
            while m % p == 0:
                m //= p
        if m == 1:
            whole, digits = to_places(Fraction(1, n), 6)
            while digits and digits[-1] == 0:
                digits.pop()
            rows.append((n, "0;" + ",".join(str(d) for d in digits)))
    return rows


# --- Archimedes, Measurement of a Circle, Prop. 3 (Heath 1897, 93-98, lxxxiv) --------------

# Outside: OA : AC (radius to half-side) more than these, over 153; the hypotenuse OC, OD, ...
# more than the next term. Inside: AC : CB (chord to side) less than these, over the second
# term, and AB : BC (diameter to side) less than the third. As Heath prints them.
OUTER = (  # (sides, radius-to-half-side numerator over 153)
    (6, Fraction(265)),
    (12, Fraction(571)),
    (24, Fraction(9297, 8)),  # 1162 1/8
    (48, Fraction(9337, 4)),  # 2334 1/4
    (96, Fraction(9347, 2)),  # 4673 1/2
)
INNER = (  # (sides, diameter-to-side as a fraction): 1560:780, 3013 3/4:780, 1838 9/11:240, 1009 1/6:66, 2017 1/4:66
    (6, Fraction(1560, 780)),
    (12, Fraction(12055, 4) / 780),
    (24, (Fraction(1838) + Fraction(9, 11)) / 240),
    (48, (Fraction(1009) + Fraction(1, 6)) / 66),
    (96, Fraction(8069, 4) / 66),
)
ROOTS = (  # Heath, lxxxiv: Archimedes' roots, each on the side that keeps his bound
    (Fraction(12055, 4), Fraction(9082321), ">"),
    (Fraction(1838) + Fraction(9, 11), Fraction(3380929), ">"),
    (Fraction(1009) + Fraction(1, 6), Fraction(1018405), ">"),
    (Fraction(8069, 4), Fraction(4069284) + Fraction(1, 36), ">"),
    (Fraction(4729, 8), Fraction(349450), "<"),
    (Fraction(1172) + Fraction(1, 8), Fraction(1373943) + Fraction(33, 64), "<"),
    (Fraction(2339) + Fraction(1, 4), Fraction(5472132) + Fraction(1, 16), "<"),
)


def archimedes_rows():
    """(sides, lower bound, upper bound) on circumference/diameter at each stage, in exact
    fractions from Archimedes' figures: the inner polygon's perimeter, n / (diameter:side),
    and the outer one's, n × 153 / (radius:half-side numerator)."""
    rows = []
    for (n, outer), (_, inner) in zip(OUTER, INNER):
        rows.append((n, Fraction(n) / inner, Fraction(n * 153) / outer))
    return rows


def roots_hold():
    """True if each of Archimedes' seven roots lies on the side he claims."""
    return all((a * a > b) if side == ">" else (a * a < b) for a, b, side in ROOTS)


def polygons_exact(n):
    """(n sin(π/n), n tan(π/n)): the perimeters over the diameter of the inscribed and
    circumscribed n-gons, in binary64."""
    return n * math.sin(math.pi / n), n * math.tan(math.pi / n)


# --- the figures -------------------------------------------------------------------------------


def tablet():
    """YBC 7289 as a line drawing: the square, its two diagonals and the three numbers, in
    modern digits with Neugebauer's marks (the tablet writes no semicolon and no commas)."""
    body = []
    cx, cy, half = 374.0, 134.0, 106.0
    pts = [(cx, cy - half), (cx + half, cy), (cx, cy + half), (cx - half, cy)]  # a square on its corner
    poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    body.append(f'<circle cx="{cx}" cy="{cy}" r="{half + 14}" style="fill:none;stroke:var(--ink-3);stroke-width:1"/>')
    body.append(f'<polygon points="{poly}" style="fill:none;stroke:var(--ink);stroke-width:1.6"/>')
    body.append(segment(cx - half, cy, cx + half, cy, "ink", 1.2))
    body.append(segment(cx, cy - half, cx, cy + half, "ink", 1.2))
    body.append(text(cx - half / 2 - 8, cy - half / 2 - 8, "30", "end", "truth", 12))
    body.append(text(cx - 4, cy - 6, "1 24 51 10", "end", "truth", 11))
    body.append(text(cx - 6, cy + 20, "42 25 35", "end", "truth", 11))
    body.append(text(16, 44, "side", "start", "ink-2", 11))
    body.append(text(16, 62, "30", "start", "ink", 11))
    body.append(text(16, 100, "diagonal ÷ side", "start", "ink-2", 11))
    body.append(text(16, 118, "1;24,51,10 = 30547/21600", "start", "ink", 11))
    body.append(text(16, 156, "diagonal", "start", "ink-2", 11))
    body.append(text(16, 174, "42;25,35 = 30 × 1;24,51,10", "start", "ink", 11))
    body.append(text(16, 212, "√2 = 1.414 213 56…", "start", "ink-2", 11))
    body.append(text(16, 230, "1;24,51,10 = 1.414 212 96…", "start", "ink-2", 11))
    return svg(500, 270, "YBC 7289: a square, its diagonals and three sexagesimal numbers", "".join(body))


def side_and_diagonal():
    """The square of side s and diagonal d; on the diagonal the side laid off leaves d − s,
    the side of a smaller square whose diagonal is s − (d − s) = 2s − d. Three squares of the
    sequence drawn, each from the one before, in exact proportion."""
    body = []
    x0, y0, s = 60.0, 230.0, 200.0  # the big square: corners A (x0, y0), B (x0 + s, y0), C, D upward
    root2 = math.sqrt(2)
    a, b, c, d = (x0, y0), (x0 + s, y0), (x0 + s, y0 - s), (x0, y0 - s)
    body.append(f'<polygon points="{a[0]},{a[1]} {b[0]},{b[1]} {c[0]},{c[1]} {d[0]},{d[1]}" '
                'style="fill:none;stroke:var(--ink);stroke-width:1.6"/>')
    body.append(segment(a[0], a[1], c[0], c[1], "ink", 1.2))
    # E on AC with AE = AB; the perpendicular to AC at E meets BC at F; EC = EF = FB = d − s.
    e = (a[0] + s / root2, a[1] - s / root2)
    small = s * (root2 - 1)  # d − s
    f = (b[0], b[1] - small)
    body.append(segment(e[0], e[1], f[0], f[1], "truth", 1.6))
    # the smaller square on EC: corners E, C, G, with F its fourth corner? EC = EF and the angle at E is right
    g = (c[0] + (e[0] - f[0]) + 0.0, c[1] + (e[1] - f[1]))
    body.append(f'<polygon points="{e[0]:.1f},{e[1]:.1f} {c[0]:.1f},{c[1]:.1f} {c[0] + f[0] - e[0]:.1f},'
                f'{c[1] + f[1] - e[1]:.1f} {f[0]:.1f},{f[1]:.1f}" style="fill:none;stroke:var(--truth);stroke-width:1.4"/>')
    body.append(segment(f[0], f[1], c[0], c[1], "truth", 1.0, "4 3"))
    # the step once more: the side d − s laid from F along FC leaves 3s − 2d at C, the side of the
    # third square, whose diagonal 2(d − s) − (2s − d) lies along CG
    third = s - 2 * small  # (2s − d) − (d − s) = 3s − 2d
    body.append(f'<polygon points="{c[0]:.1f},{c[1] + third:.1f} {c[0]:.1f},{c[1]:.1f} {c[0] + third:.1f},{c[1]:.1f} '
                f'{c[0] + third:.1f},{c[1] + third:.1f}" style="fill:none;stroke:var(--range);stroke-width:1.2"/>')
    body.append(segment(c[0], c[1], c[0] + third, c[1] + third, "range", 1.0, "4 3"))
    for (x, y), name, dx, dy in ((a, "A", -12, 14), (b, "B", 6, 14), (c, "C", 6, -4), (d, "D", -14, -4),
                                 (e, "E", -14, -4), (f, "F", 8, 4)):  # fmt: skip
        body.append(text(x + dx, y + dy, name, "start", "ink-2", 11))
    del g
    lines = (
        "AB = s, AC = d",
        "AE = s, so EC = d − s",
        "EF ⊥ AC: EC = EF = FB = d − s",
        "FC = s − (d − s) = 2s − d",
        "the square on EC has side d − s",
        "and diagonal 2s − d:",
        "the same figure, smaller,",
        "and so on without end",
    )
    for k, words in enumerate(lines):
        body.append(text(345, 50 + 20 * k, words, "start", "ink" if k < 4 else "ink-2", 11))
    return svg(560, 250, "The side laid off on the diagonal leaves a smaller square of the same shape", "".join(body))


def cut():
    """The fractions n/m in lowest terms with m from 1 to 30 between 1.38 and 1.45, below √2
    (n² < 2m²) or above it (n² > 2m²): two classes that leave no fraction at √2 itself. The
    fractions with m up to 12 are named."""
    frame = Frame(50, 24, 470, 150, (1.38, 1.45), (0, 31))
    body = [frame.axes(ticks(1.38, 1.45, 0.01, digits=2), [(m, str(m)) for m in (1, 10, 20, 30)], "", "m")]
    root2 = math.sqrt(2)
    for m in range(1, 31):
        for n in range(1, 50):
            if math.gcd(n, m) != 1 or not 1.38 <= n / m <= 1.45:
                continue
            below = n * n < 2 * m * m
            ink = "range" if below else "refuse"
            x, y = frame.x(n / m), frame.y(m)
            body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.6" style="fill:var(--{ink})"/>')
            if m <= 12 or (n, m) == (41, 29):
                body.append(text(x + (5 if below else -5), y + 3, f"{n}/{m}", "start" if below else "end", ink, 10))
    body.append(segment(frame.x(root2), frame.y(0), frame.x(root2), frame.y(31), "truth", 1.2, "4 3"))
    body.append(text(frame.x(root2), frame.y(0) + 30, "√2", "middle", "truth", 11))
    body.append(text(frame.x(1.45), frame.y(0) + 34, "n/m", "end", "ink-2", 11))
    body.append(text(frame.x(1.381), frame.y(30.2), "n² < 2m²", "start", "range", 10))
    body.append(text(frame.x(1.449), frame.y(30.2), "n² > 2m²", "end", "refuse", 10))
    return svg(560, 220, "Every fraction lies below the square root of 2 or above it", "".join(body))


def polygons():
    """A circle between the inscribed and circumscribed regular hexagons and dodecagons,
    Archimedes' first two stages, with the triangle of his first step: O the centre, A the
    midpoint of a side of the outer hexagon, C the end of that side, the angle AOC 30°."""
    body = []
    cx, cy, r = 150.0, 136.0, 96.0
    for n, ink, width in ((6, "range", 1.4), (12, "truth", 1.0)):
        for scale in (1.0, 1 / math.cos(math.pi / n)):
            pts = " ".join(
                f"{cx + r * scale * math.cos(2 * math.pi * k / n + math.pi / 2):.1f},"
                f"{cy - r * scale * math.sin(2 * math.pi * k / n + math.pi / 2):.1f}"
                for k in range(n)
            )
            body.append(f'<polygon points="{pts}" style="fill:none;stroke:var(--{ink});stroke-width:{width}"/>')
    body.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" style="fill:none;stroke:var(--ink);stroke-width:1.6"/>')
    c = (cx, cy - r / math.cos(math.pi / 6))  # a vertex of the outer hexagon
    a = (cx + r * math.cos(math.pi / 3), cy - r * math.sin(math.pi / 3))  # the midpoint of its side
    body.append(segment(cx, cy, c[0], c[1], "ink", 1.0))
    body.append(segment(cx, cy, a[0], a[1], "ink", 1.0))
    arc = 24.0
    body.append(f'<path d="M{cx:.1f},{cy - arc:.1f} A{arc},{arc} 0 0 1 {cx + arc * math.cos(math.pi / 3):.1f},'
                f'{cy - arc * math.sin(math.pi / 3):.1f}" style="fill:none;stroke:var(--ink);stroke-width:1"/>')
    body.append(text(cx + 9, cy - arc - 6, "30°", "start", "ink-2", 10))
    body.append(f'<circle cx="{cx}" cy="{cy}" r="2" style="fill:var(--ink)"/>')
    body.append(text(cx - 6, cy + 14, "O", "end", "ink", 11))
    body.append(text(c[0], c[1] - 7, "C", "middle", "ink", 11))
    body.append(text(a[0] + 7, a[1] - 3, "A", "start", "ink", 11))
    rows = archimedes_rows()
    body.append(text(300, 36, "perimeter ÷ diameter, from Archimedes' figures", "start", "ink-2", 10))
    for x, words in ((330, "sides"), (440, "inner polygon"), (550, "outer polygon")):
        body.append(text(x, 60, words, "end", "ink-2", 10))
    for k, (n, lo, hi) in enumerate(rows):
        y = 82 + 18 * k
        for x, words in ((330, str(n)), (440, f"{float(lo):.6f}"), (550, f"{float(hi):.6f}")):
            body.append(text(x, y, words, "end", "ink", 10))
    body.append(text(440, 82 + 18 * 5 + 6, "below π", "end", "ink-2", 10))
    body.append(text(550, 82 + 18 * 5 + 6, "above π", "end", "ink-2", 10))
    body.append(text(550, 82 + 18 * 6 + 12, f"π = {math.pi:.6f}…", "end", "ink", 10))
    body.append(segment(300, 230, 322, 230, "range", 1.4))
    body.append(text(328, 234, "hexagons", "start", "ink-2", 10))
    body.append(segment(420, 230, 442, 230, "truth", 1.0))
    body.append(text(448, 234, "dodecagons", "start", "ink-2", 10))
    return svg(570, 260, "A circle between inscribed and circumscribed polygons", "".join(body))


def narrowing():
    """The width of Archimedes' enclosure at each stage against the number of sides, on
    logarithmic axes, beside the width of the exact polygons; both fall as 1/n²."""
    frame = Frame(70, 20, 440, 190, (math.log10(5), math.log10(120)), (-3.2, 0))
    xt = [(math.log10(n), str(n)) for n in (6, 12, 24, 48, 96)]
    yt = [(k, f"10{'⁻' if k < 0 else ''}{'¹²³'[abs(k) - 1] if k else '⁰'}") for k in (-3, -2, -1, 0)]
    body = [frame.axes(xt, yt, "sides n", "width of the enclosure")]
    pts_a, pts_e = [], []
    for n, lo, hi in archimedes_rows():
        pts_a.append((math.log10(n), math.log10(float(hi - lo))))
        a, b = polygons_exact(n)
        pts_e.append((math.log10(n), math.log10(b - a)))
    # the exact polygons drawn first, as open rings, so that Archimedes' dots show inside them
    for pts, ink, words, dy in ((pts_e, "truth", "exact polygons", 22), (pts_a, "range", "Archimedes' bounds", -14)):
        path = " ".join(f"{frame.x(x):.1f},{frame.y(y):.1f}" for x, y in pts)
        body.append(f'<polyline points="{path}" style="fill:none;stroke:var(--{ink});stroke-width:1.4"/>')
        for x, y in pts:
            if ink == "truth":
                body.append(f'<circle cx="{frame.x(x):.1f}" cy="{frame.y(y):.1f}" r="5" '
                            f'style="fill:var(--paper);stroke:var(--{ink});stroke-width:1.4"/>')
            else:
                body.append(f'<circle cx="{frame.x(x):.1f}" cy="{frame.y(y):.1f}" r="2.6" style="fill:var(--{ink})"/>')
        body.append(text(frame.x(pts[3][0]) + (6 if dy < 0 else -8), frame.y(pts[3][1]) + dy, words, "start" if dy < 0 else "end", ink, 10))
    return svg(560, 250, "Archimedes' enclosure narrows as the square of the number of sides", "".join(body))


def lever():
    """Archimedes' Prop. 6 for weights 3 and 2 hung at D and E with DC : CE = 3 : 2: above,
    the two weights; below, the same weight cut into ten equal parts spread evenly over KL,
    whose middle is C."""
    frame = Frame(40, 20, 480, 200, (-2.5, 8.5), (0, 10))
    body = []
    y1, y2 = frame.y(7.5), frame.y(2.2)
    body.append(segment(frame.x(-2), y1, frame.x(8), y1, "ink-3", 1.0, "3 3"))
    body.append(segment(frame.x(0), y1, frame.x(5), y1, "ink", 2.4))
    for xv, name in ((0, "D"), (3, "C"), (5, "E"), (-2, "K"), (2, "H"), (8, "L")):
        body.append(segment(frame.x(xv), y1 - 3, frame.x(xv), y1 + 3, "ink-3", 1))
        body.append(text(frame.x(xv), y1 + 34, name, "middle", "ink-2", 11))
        body.append(text(frame.x(xv), y2 + 34, name, "middle", "ink-2", 11))
    tri = f"{frame.x(3):.1f},{y1 + 2:.1f} {frame.x(3) - 7:.1f},{y1 + 16:.1f} {frame.x(3) + 7:.1f},{y1 + 16:.1f}"
    body.append(f'<polygon points="{tri}" style="fill:none;stroke:var(--ink);stroke-width:1.2"/>')
    for xv, w, words in ((0, 2, "B = 2"), (5, 3, "A = 3")):
        side = 10 + 5 * w
        body.append(segment(frame.x(xv), y1, frame.x(xv), y1 - 18, "ink-3", 1))
        body.append(f'<rect x="{frame.x(xv) - side / 2:.1f}" y="{y1 - 18 - side:.1f}" width="{side}" height="{side}" '
                    'style="fill:none;stroke:var(--truth);stroke-width:1.4"/>')
        body.append(text(frame.x(xv), y1 - 24 - side, words, "middle", "truth", 11))
    body.append(segment(frame.x(-2), y2, frame.x(8), y2, "ink", 2.4))
    for k in range(10):
        xv = -1.5 + k
        body.append(segment(frame.x(xv), y2, frame.x(xv), y2 - 12, "ink-3", 1))
        body.append(f'<rect x="{frame.x(xv) - 6:.1f}" y="{y2 - 24:.1f}" width="12" height="12" '
                    f'style="fill:none;stroke:var(--{"range" if k < 4 else "truth"});stroke-width:1.2"/>')
    tri2 = f"{frame.x(3):.1f},{y2 + 2:.1f} {frame.x(3) - 7:.1f},{y2 + 16:.1f} {frame.x(3) + 7:.1f},{y2 + 16:.1f}"
    body.append(f'<polygon points="{tri2}" style="fill:none;stroke:var(--ink);stroke-width:1.2"/>')
    for xv in range(-2, 9):
        body.append(segment(frame.x(xv), y2 - 3, frame.x(xv), y2 + 3, "ink-3", 1))
    body.append(text(frame.x(0), y2 + 54, "B in 4 parts over KH, middle D", "middle", "range", 10))
    body.append(text(frame.x(5), y2 + 70, "A in 6 parts over HL, middle E", "middle", "truth", 10))
    return svg(560, 256, "Archimedes' lever: two weights and the same weight spread evenly", "".join(body))
