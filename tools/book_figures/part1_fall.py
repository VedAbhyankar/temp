"""Part I, Chapters 5 and 6: the figures and numbers of falling and of projectiles.

Every figure is drawn from the numbers it shows: folio 107v's distances, Riccioli's table of p. 387, the
proportions of the Third and Fourth Days, folio 116v's heights and distances, Descartes' coordinates.
Nothing here computes physics a world computes; the closed forms here are the checks the chapters
print beside the runs. Imported by ch05.py and ch06.py, so that the chapters name their figures
ch05.NAME and ch06.NAME.
"""

import html
import math
from fractions import Fraction

from book_figures.ch0_marks import SERIES, Frame, colour, dots, key, line, segment, svg, text, ticks
from simulation.datasets import galileo, timed_falls

# --- shared marks ----------------------------------------------------------------------------------


def _circle(cx, cy, r, ink="ink-3", width=1.2, dash=None, fill=None, opacity=None):
    style = f"fill:{colour(fill) if fill else 'none'};stroke:{colour(ink)};stroke-width:{width}"
    if dash:
        style += f";stroke-dasharray:{dash}"
    if opacity is not None:
        style += f";fill-opacity:{opacity}"
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" style="{style}"/>'


def _path(points, ink="ink-2", width=1.4, dash=None, close=False, fill=None, opacity=0.15):
    drawn = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    style = f"fill:{colour(fill) if fill else 'none'};stroke:{colour(ink)};stroke-width:{width};stroke-linejoin:round"
    if fill:
        style += f";fill-opacity:{opacity}"
    if dash:
        style += f";stroke-dasharray:{dash}"
    tag = "polygon" if close else "polyline"
    return f'<{tag} points="{drawn}" style="{style}"/>'


def _dot(x, y, ink="ink", r=3.0):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" style="fill:{colour(ink)};stroke:var(--paper, #fff);stroke-width:1"/>'


def _label(x, y, name, anchor="middle", ink="ink", size=12):
    """A point's name, italic as the text sets it."""
    return text(x, y, name, anchor, ink, size, italic=True)


def _arc(cx, cy, r, a0, a1, steps=60):
    """Points of a circle about (cx, cy), from angle a0 to a1 in radians, measured from the
    downward vertical, positive toward +x (pixel y grows downward)."""
    return [(cx + r * math.sin(a0 + (a1 - a0) * k / steps), cy + r * math.cos(a0 + (a1 - a0) * k / steps))
            for k in range(steps + 1)]


# --- Chapter 5: the folio's numbers -----------------------------------------------------------------

FOLIO = [int(d) for d in galileo.DISTANCES_107V]  # the electronic edition's reading, 32 first
DRAKE_FIRST = 33


def folio(first=DRAKE_FIRST):
    """The eight distances, the first as `first` (Drake 33, the edition 32)."""
    return [first] + FOLIO[1:]


def folio_quotients(first=DRAKE_FIRST):
    """d/n² for each row, exact."""
    return [Fraction(d, n * n) for n, d in enumerate(folio(first), 1)]


def mean_and_spread(values):
    """The mean, the experimental standard deviation s and the standard uncertainty of the
    mean s/√n of a list of numbers (Prologue 2, Type A)."""
    values = [float(v) for v in values]
    n = len(values)
    m = sum(values) / n
    s = math.sqrt(sum((v - m) ** 2 for v in values) / (n - 1))
    return m, s, s / math.sqrt(n)


def folio_halves(first=DRAKE_FIRST):
    """The two halves of the quotients d/n², rows 1-4 and 5-8: each half's mean and standard
    uncertainty, the difference in units of their combined uncertainty, and the power b − 2 the
    ratio of the two means implies, with its standard uncertainty: d/n² grows as n^(b−2), so
    ln(m₂/m₁) = (b − 2)(mean ln n over 5..8 − mean ln n over 1..4)."""
    q = folio_quotients(first)
    a, b = mean_and_spread(q[:4]), mean_and_spread(q[4:])
    z = (b[0] - a[0]) / math.hypot(a[2], b[2])
    lever = sum(math.log(n) for n in range(5, 9)) / 4 - sum(math.log(n) for n in range(1, 5)) / 4
    power = math.log(b[0] / a[0]) / lever
    sigma = math.hypot(a[2] / a[0], b[2] / b[0]) / lever
    return a, b, z, power, sigma


def first_differences(values):
    return [values[0]] + [values[k] - values[k - 1] for k in range(1, len(values))]


def second_differences(values):
    first = first_differences(values)
    return [first[k] - first[k - 1] for k in range(1, len(first))]


def folio_figure():
    """The eight distances against the count of beats, with the curve 32.94 n², and beside them
    the quotients d/n² with the least count's reach, the mean and its spread."""
    d = folio()
    m, s, _ = mean_and_spread(folio_quotients())
    left = Frame(62, 34, 250, 220, (0, 8.5), (0, 2200))
    body = [left.axes(ticks(0, 8, 1), ticks(0, 2000, 500), "beats, n", "distance, punti")]
    body.append(line(left, [(k / 20, m * (k / 20) ** 2) for k in range(0, 171)], "truth", 1.6))
    body.append(dots(left, list(enumerate(d, 1)), "range", 3.4))
    body.append(text(left.x(3.2), left.y(1450), f"{m:.2f} n²", "start", "truth", 12))
    right = Frame(400, 34, 250, 220, (0.4, 8.6), (31.6, 33.8))
    body.append(right.axes(ticks(1, 8, 1), ticks(32, 33.5, 0.5, digits=1), "beats, n", "d/n², punti per beat²"))
    body.append(f'<rect x="{right.x(0.4):.1f}" y="{right.y(m + s):.1f}" width="{right.x(8.6) - right.x(0.4):.1f}" '
                f'height="{right.y(m - s) - right.y(m + s):.1f}" style="fill:{colour("truth")};fill-opacity:0.10"/>')
    body.append(segment(right.x(0.4), right.y(m), right.x(8.6), right.y(m), "truth", 1.4, "5 3"))
    for n, q in enumerate(folio_quotients(), 1):
        reach = 0.5 / n**2
        x = right.x(n)
        body.append(segment(x, right.y(float(q) + reach), x, right.y(float(q) - reach), "range", 1.4))
        body.append(segment(x - 3, right.y(float(q) + reach), x + 3, right.y(float(q) + reach), "range", 1.4))
        body.append(segment(x - 3, right.y(float(q) - reach), x + 3, right.y(float(q) - reach), "range", 1.4))
    body.append(dots(right, [(n, float(q)) for n, q in enumerate(folio_quotients(), 1)], "range", 3.4))
    body.append(dots(right, [(1, 32.0)], "range", 3.4, hollow=True))
    body.append(text(right.x(1.25), right.y(32.0) + 4, "32, the edition's reading", "start", "ink-3", 10))
    body.append(text(right.x(8.55), right.y(m + s) - 5, "mean ± s", "end", "truth", 11))
    return svg(680, 300, "Folio 107v: distances against beats, and the distances divided by the squares", "".join(body))


# --- Chapter 5: Oresme's configuration and Galileo's Theorem I ---------------------------------------


def configuration():
    """A uniformly accelerated motion from rest as Oresme drew a uniformly difform quality and
    Galileo his Theorem I: the time AB along the base, the speeds as parallels rising to EB, the
    rectangle AGFB at half the last speed. The triangles AGI and IEF are equal."""
    ax, ay, bx, ey = 70.0, 250.0, 430.0, 50.0
    fy = (ay + ey) / 2
    ix = (ax + bx) / 2
    body = []
    for k in range(1, 12):
        x = ax + (bx - ax) * k / 12
        top = ay - (ay - ey) * k / 12
        body.append(segment(x, ay, x, top, "ink-3", 0.8))
    body.append(_path([(ax, ay), (ax, fy), (ix, fy)], close=True, ink="ink-3", width=0.6, fill=SERIES[1], opacity=0.18))
    body.append(_path([(ix, fy), (bx, ey), (bx, fy)], close=True, ink="ink-3", width=0.6, fill=SERIES[1], opacity=0.18))
    body.append(_path([(ax, ay), (bx, ay), (bx, ey)], ink="ink", width=1.6, close=True))
    body.append(_path([(ax, ay), (ax, fy), (bx, fy)], ink=SERIES[0], width=1.6))
    for name, x, y, anchor in (("A", ax - 8, ay + 16, "middle"), ("B", bx + 8, ay + 16, "middle"),
                               ("E", bx + 10, ey + 4, "start"), ("F", bx + 10, fy + 4, "start"),
                               ("G", ax - 10, fy + 4, "end"), ("I", ix - 2, fy - 8, "middle")):
        body.append(_label(x, y, name, anchor))
    body.append(text((ax + bx) / 2, ay + 34, "time", "middle", "ink-2", 12))
    body.append(text(bx + 26, (ey + fy) / 2 + 4, "speed", "start", "ink-2", 12))
    return svg(520, 300, "The triangle of a uniformly accelerated motion and the rectangle of its mean speed", "".join(body))


def odd_steps(beats=8):
    """Distances built by additions alone: the speed gains one unit each beat, the distance gains
    the mean of the speeds at the beat's two ends. Returns (beat, speed, gain, distance) rows,
    exact."""
    rows, speed, distance = [], Fraction(0), Fraction(0)
    for n in range(1, beats + 1):
        gain = speed + Fraction(1, 2)
        speed += 1
        distance += gain
        rows.append((n, speed, gain, distance))
    return rows


def gnomon(size=7):
    """The square of n × n dots split into L-shaped gnomons of 1, 3, 5, … dots."""
    step, left, top = 34.0, 60.0, 30.0
    body = []
    for k in range(size):
        ink = SERIES[k % 2]
        for i in range(k + 1):
            for j in range(k + 1):
                if max(i, j) == k:
                    body.append(_dot(left + i * step, top + (size - 1 - j) * step, ink, 6.0))
        corner_x, corner_y = left + k * step, top + (size - 1 - k) * step
        body.append(text(corner_x + 16, corner_y - 12, str(2 * k + 1), "start", ink, 12))
    body.append(text(left + size * step + 30, top + 40, "1 + 3 + 5 + … + 13 = 49 = 7²", "start", "ink-2", 12))
    body.append(text(left + size * step + 30, top + 62, "each gnomon adds 2 more than the last", "start", "ink-3", 11))
    return svg(560, top + size * step + 10, "The odd numbers as gnomons of a square", "".join(body))


# --- Chapter 5: the nail pendulum (Third Day, Fig. 46) ---------------------------------------------


def nail_pendulum():
    """The thread AB from the nail A, released from C; it swings to D on the horizontal CD, and
    with a second nail at E or F it rises along the arcs BG and BI to the same line."""
    ax, ay, length = 260.0, 40.0, 230.0
    theta = math.radians(52.0)
    bx, by = ax, ay + length
    cy = ay + length * math.cos(theta)
    cx, dx = ax - length * math.sin(theta), ax + length * math.sin(theta)
    body = [segment(cx - 30, cy, dx + 60, cy, "ink-3", 1.0, "5 3")]
    body.append(_path(_arc(ax, ay, length, -theta, theta), ink="ink", width=1.6))
    body.append(segment(ax, ay, bx, by, "ink-2", 1.0))
    body.append(segment(ax, ay, cx, cy, "ink-3", 0.8, "2 3"))
    for name, depth, ink in (("E", 0.40, SERIES[0]), ("F", 0.62, SERIES[2])):
        ny = ay + depth * length
        r = by - ny
        rise = by - cy
        top = math.acos(1 - rise / r)  # the arc's angle from the vertical where it meets CD
        body.append(_path(_arc(ax, ny, r, 0, top), ink=ink, width=1.6))
        gx = ax + r * math.sin(top)
        body.append(_dot(ax, ny, ink, 3.2))
        body.append(_label(ax - 9, ny + 4, name, "end"))
        body.append(_dot(gx, cy, ink, 3.2))
        body.append(_label(gx + 2, cy - 8, "G" if name == "E" else "I", "middle"))
    body.append(_dot(ax, ay, "ink", 3.5))
    body.append(_circle(bx, by, 6.0, "ink", 1.2, fill="ink-3", opacity=0.6))
    for name, x, y, anchor in (("A", ax, ay - 10, "middle"), ("B", bx, by + 22, "middle"),
                               ("C", cx - 8, cy + 4, "end"), ("D", dx, cy - 8, "middle")):
        body.append(_label(x, y, name, anchor))
    return svg(520, 310, "Galileo's pendulum with a nail: the bob rises to the line CD whatever arc it takes", "".join(body))


# --- Chapter 5: chords of a vertical circle (Third Day, Theorem VI) ---------------------------------


def chords():
    """A vertical circle with its top A and bottom F, chords AB and AC, and the perpendiculars BD and
    CE to the diameter: by Theorem III and Corollary II the times along AB, AC and AF are equal."""
    cx, cy, r = 240.0, 160.0, 120.0
    ax, ay, fx, fy = cx, cy - r, cx, cy + r
    body = [_circle(cx, cy, r, "ink-2", 1.4)]
    body.append(segment(cx - 1.6 * r, fy, cx + 1.6 * r, fy, "ink-3", 1.0))
    body.append(segment(ax, ay, fx, fy, "ink", 1.4))
    for name, foot, angle, ink in (("B", "D", 38.0, SERIES[0]), ("C", "E", 64.0, SERIES[1])):
        a = math.radians(angle)
        # the chord from the top at angle a from the vertical ends at distance 2r cos a
        px, py = ax + 2 * r * math.cos(a) * math.sin(a), ay + 2 * r * math.cos(a) ** 2
        body.append(segment(ax, ay, px, py, ink, 1.8))
        body.append(segment(px, py, ax, py, ink, 0.9, "4 3"))
        body.append(_dot(px, py, ink, 3.2))
        body.append(_label(px + 10, py + 4, name, "start"))
        body.append(_label(ax - 8, py + 4, foot, "end"))
    body.append(_label(ax, ay - 10, "A"))
    body.append(_label(fx - 8, fy + 18, "F", "end"))
    body.append(text(cx - 1.55 * r, fy - 6, "horizontal", "start", "ink-3", 10))
    return svg(480, 310, "Chords from the top of a vertical circle", "".join(body))


# --- Chapter 5: Riccioli's table of p. 387 ----------------------------------------------------------


def riccioli_rows():
    """(experiment, strokes, Roman feet) as printed, p. 387."""
    return [(e, float(n), float(h)) for e, n, _, _, _, h in timed_falls.TABLE_387]


def riccioli_g():
    """g in Roman feet per second squared from the four independent drops, by h = ½ g t² with
    t = n/6 s: the first row of each experiment and the Asinelli's 280 feet in 26 strokes.
    Returns the four, their mean, s and s/√4."""
    drops = [(5, 10), (6, 15), (6.5, 18), (26, 280)]
    gs = [2 * h / (n / 6) ** 2 for n, h in drops]
    return gs, *mean_and_spread(gs)


def class_iv_share():
    """The air's share of the 280-foot drop for a solid clay ball of 8 ounces, from class IV of
    p. 387 (timed_falls.CLASS_IV_LAG): 15 (20/8)^(1/3) feet of 280."""
    return timed_falls.CLASS_IV_LAG * (20 / 8) ** (1 / 3) / timed_falls.CLASS_IV_HEIGHT


def grs80_gravity(latitude_degrees):
    """The normal gravity of the GRS80 ellipsoid at a latitude, at the ellipsoid's surface, by
    Somigliana's closed formula with the constants of Moritz (2000): γ = γₑ (1 + k sin²φ) / √(1 − e² sin²φ)."""
    gamma_e, k, e2 = 9.7803267715, 0.001931851353, 0.00669438002290
    s2 = math.sin(math.radians(latitude_degrees)) ** 2
    return gamma_e * (1 + k * s2) / math.sqrt(1 - e2 * s2)


def riccioli_figure():
    """Riccioli's heights against the squares of the strokes, each experiment a line through the
    origin, the time's reach of one stroke drawn as a bar along the axis of squares."""
    frame = Frame(70, 30, 470, 240, (0, 720), (0, 300))
    body = [frame.axes(ticks(0, 700, 100), ticks(0, 300, 50), "strokes squared, n²", "height, Roman feet")]
    marks = {"I": SERIES[0], "II": SERIES[1], "III": SERIES[2]}
    for e, ink in marks.items():
        rows = [(n, h) for x, n, h in riccioli_rows() if x == e]
        slope = rows[0][1] / rows[0][0] ** 2
        body.append(line(frame, [(0, 0), (700, 700 * slope)], ink, 1.0, "4 3"))
        for n, h in rows:
            low, high = (n - 1 / math.sqrt(3)) ** 2, (n + 1 / math.sqrt(3)) ** 2
            body.append(segment(frame.x(low), frame.y(h), frame.x(high), frame.y(h), ink, 1.2))
        body.append(dots(frame, [(n * n, h) for n, h in rows], ink, 3.4))
    body.append(key(90, 60, [(SERIES[0], "experiment I: 5, 10, … 25 strokes", "dot"),
                             (SERIES[1], "experiment II: 6, 12, 18, 24, 26", "dot"),
                             (SERIES[2], "experiment III: 6½, 13, 19½, 26", "dot")]))
    body.append(text(frame.x(676) - 6, frame.y(280) - 12, "the Asinelli, 280 ft", "end", "ink-3", 10))
    return svg(580, 320, "Riccioli's drops: heights against the squares of the strokes", "".join(body))


# --- Chapter 6: folio 116v ----------------------------------------------------------------------------

TABLE_HEIGHT = int(galileo.TABLE_116V)  # 828 punti, Drake's reading, quoted and unverified
HEIGHTS = [int(h) for h in reversed(galileo.HEIGHTS_116V)]  # 300, 600, 800, 828, 1000
LANDINGS = [int(d) for d in reversed(galileo.DISTANCES_116V)]  # 800, 1172, 1328, 1340, 1500
WRITTEN_ROOTS = {600: 1131, 800: 1306, 828: 1329, 1000: 1460}  # blocks C01, C06, C07, C08


def folio_116v_rows():
    """(h, d, Galileo's square, its exact root, the root he wrote, d - written) for the four throws
    he predicted from the first: d(h) = 800 sqrt(h/300) = sqrt(800 x 800h/300). The square for 1000
    is written 2667 x 800 on the folio, 800 x 1000/300 rounded up."""
    rows = []
    for h, d in zip(HEIGHTS[1:], LANDINGS[1:]):
        factor = Fraction(800 * h, 300)
        if h == 1000:
            factor = Fraction(2667)
        exact = math.sqrt(800 * factor)
        rows.append((h, d, factor, exact, WRITTEN_ROOTS[h], d - WRITTEN_ROOTS[h]))
    return rows


def rolling_landing(h, table=TABLE_HEIGHT):
    """The closed form for a solid ball that rolls from height h and leaves a table of height H
    horizontally: v^2 = (10/7) g h, the fall takes sqrt(2H/g), d = sqrt(20 h H / 7). In the unit of
    h and H; g cancels."""
    return math.sqrt(20 * h * table / 7)


def root_fit():
    """c of d = c sqrt(h), fitted in logarithms to the five throws, and the scatter s of
    ln(d / c sqrt h) in per cent."""
    logs = [math.log(d) - 0.5 * math.log(h) for h, d in zip(HEIGHTS, LANDINGS)]
    c = math.exp(sum(logs) / len(logs))
    r = [math.log(d / (c * math.sqrt(h))) for h, d in zip(HEIGHTS, LANDINGS)]
    s = math.sqrt(sum(x * x for x in r) / (len(r) - 1))
    return c, 100 * s


def folio_116v_figure():
    """Landing distance against release height: the five throws, Galileo's predictions from the
    first (rings), the fitted c sqrt h, and the rolling ball's closed form with the table at 828."""
    c, _ = root_fit()
    f = Frame(70, 30, 520, 250, (0, 1100), (0, 1700))
    body = [f.axes(ticks(0, 1000, 200), ticks(0, 1600, 400), "height of release h, punti", "landing distance d, punti")]
    body.append(line(f, [(k * 5, c * math.sqrt(k * 5)) for k in range(0, 221)], "truth", 1.6))
    body.append(line(f, [(k * 5, rolling_landing(k * 5)) for k in range(0, 221)], "ink-3", 1.3, "5 4"))
    body.append(dots(f, [(h, w) for h, _, _, _, w, _ in folio_116v_rows()] + [(300, 800)], "ink-2", 3.6, hollow=True))
    body.append(dots(f, list(zip(HEIGHTS, LANDINGS)), "range", 3.6))
    body.append(key(f.x(40), f.y(1600), [("range", "Galileo's five throws", "dot"),
                                          ("ink-2", "the roots he wrote, from the first throw: 800 √(h/300)", "dot"),
                                          ("truth", f"{c:.2f} √h, fitted to the five"),
                                          ("ink-3", "a rolling ball off a table of 828: √(20 h H / 7)", "dash")]))
    return svg(640, 330, "Folio 116v: landing distance against height of release", "".join(body))


def semi_parabola():
    """The Fourth Day's figure 108: equal times bc, cd, de along the horizontal, falls ci, df, eh
    as 1, 4, 9, and the points i, f, h on one parabola."""
    bx, by, step, unit = 90.0, 50.0, 110.0, 22.0
    body = [segment(bx - 60, by, bx, by, "ink", 1.6), segment(bx, by, bx + 3.4 * step, by, "ink-3", 1.0, "4 3")]
    body.append(segment(bx, by, bx, by + 220, "ink-3", 1.0, "4 3"))
    pts = [(bx, by)]
    names = (("c", "i"), ("d", "f"), ("e", "h"))
    for k, (top, low) in enumerate(names, 1):
        x, y = bx + k * step, by + unit * k * k
        body.append(segment(x, by, x, y, SERIES[1], 1.4))
        body.append(segment(bx, y, x, y, "ink-3", 0.8, "3 3"))
        body.append(_label(x, by - 8, top))
        body.append(_label(x + 10, y + 4, low, "start"))
        body.append(text(x - 6, (by + y) / 2 + 4, f"{k * k}", "end", SERIES[1], 11))
        pts.append((x, y))
    body.append(_path([(bx + t * step / 10, by + unit * (t / 10) ** 2) for t in range(0, 34)], SERIES[0], 1.8))
    for x, y in pts[1:]:
        body.append(_dot(x, y, SERIES[0], 3.4))
    body.append(_label(bx - 8, by - 8, "b"))
    body.append(_label(bx - 64, by - 8, "a"))
    body.append(_label(bx - 8, by + 230, "n"))
    for (x, y), name in zip(pts[1:], ("o", "g", "l")):
        body.append(_label(bx - 8, y + 4, name, "end"))
    body.append(text(bx + 1.5 * step, by - 26, "equal times along the horizontal", "middle", "ink-2", 11))
    return svg(520, 300, "Galileo's semi-parabola: uniform across, falls as the squares of the times", "".join(body))


def cone_lemma():
    """The first lemma in the plane of the section: a parabola with vertex a and axis ad, the base
    bd and an ordinate fe; bd^2 : fe^2 = ad : ae."""
    ax, ay, depth, half = 260.0, 40.0, 220.0, 150.0
    k = half**2 / depth
    curve = [(ax + s, ay + s * s / k) for s in [-half + 3 * i for i in range(0, 101)]]
    body = [_path(curve, SERIES[0], 1.8), segment(ax, ay, ax, ay + depth, "ink", 1.2)]
    body.append(segment(ax - half, ay + depth, ax + half, ay + depth, "ink", 1.2))
    ey = ay + 0.4 * depth
    fx = ax + math.sqrt(k * 0.4 * depth)
    body.append(segment(ax, ey, fx, ey, SERIES[1], 1.6))
    body.append(segment(ax, ay + depth, ax + half, ay + depth, SERIES[1], 1.6))
    for name, x, y, anchor in (("a", ax, ay - 8, "middle"), ("e", ax - 8, ey + 4, "end"), ("f", fx + 8, ey + 4, "start"),
                               ("d", ax, ay + depth + 18, "middle"), ("b", ax + half + 8, ay + depth + 4, "start")):
        body.append(_label(x, y, name, anchor))
    body.append(text(ax + half + 20, ay + 70, "bd² : fe² = ad : ae", "start", "ink-2", 12))
    return svg(560, 290, "The parabola's first property: the squares of the ordinates as the lengths of the axis", "".join(body))


def path_and_clock():
    """One horizontal throw drawn three ways: x against t (a straight line), y against t (a
    parabola from its vertex), and y against x (the semi-parabola). Unit throw: 3 m/s from 10 m in
    the planet's surface pull 9.8202 m/s²."""
    g, u, h = 9.8202, 3.0, 10.0
    T = math.sqrt(2 * h / g)
    ts = [T * k / 60 for k in range(61)]
    a = Frame(50, 48, 170, 170, (0, 1.5), (0, 4.5))
    b = Frame(280, 48, 170, 170, (0, 1.5), (0, 10.5))
    c = Frame(510, 48, 170, 170, (0, 4.5), (0, 10.5))
    body = [a.axes(ticks(0, 1.5, 0.5, digits=1), ticks(0, 4, 1), "t, s", "x, m"),
            b.axes(ticks(0, 1.5, 0.5, digits=1), ticks(0, 10, 2), "t, s", "y, m"),
            c.axes(ticks(0, 4, 1), ticks(0, 10, 2), "x, m", "y, m")]
    body.append(line(a, [(t, u * t) for t in ts], "range", 1.8))
    body.append(line(b, [(t, h - g * t * t / 2) for t in ts], "range", 1.8))
    body.append(line(c, [(u * t, h - g * t * t / 2) for t in ts], "truth", 1.8))
    for k in range(1, 5):
        t = T * k / 4
        body.append(dots(a, [(t, u * t)], "ink-2", 2.6))
        body.append(dots(b, [(t, h - g * t * t / 2)], "ink-2", 2.6))
        body.append(dots(c, [(u * t, h - g * t * t / 2)], "ink-2", 2.6))
    body.append(text(a.x(0.75), 18, "the clock against x", "middle", "ink-2", 11))
    body.append(text(b.x(0.75), 18, "the clock against y", "middle", "ink-2", 11))
    body.append(text(c.x(2.25), 18, "the path: y against x", "middle", "ink-2", 11))
    return svg(720, 268, "One throw: x against t, y against t, and the path y against x", "".join(body))


def descartes_axis():
    """Descartes' choice: a line AB to which every point of the curve is referred, a start A, and
    for a point C of the curve the line CB drawn in a fixed direction: x = AB, y = CB."""
    ax, ay = 70.0, 230.0
    body = [segment(ax - 20, ay, ax + 420, ay, "ink", 1.4)]
    curve = [(ax + 20 + 4 * i, ay - 30 - 170 * math.sin(math.pi * i / 100) ** 1.5) for i in range(0, 101)]
    body.append(_path(curve, SERIES[0], 1.8))
    cx, cy = curve[62]
    bx = cx - (ay - cy) * 0.35
    body.append(segment(cx, cy, bx, ay, SERIES[1], 1.6))
    body.append(segment(ax, ay + 18, bx, ay + 18, "ink-2", 1.0))
    body.append(text((ax + bx) / 2, ay + 32, "x", "middle", "ink-2", 12, italic=True))
    body.append(text((cx + bx) / 2 + 10, (cy + ay) / 2, "y", "start", SERIES[1], 12, italic=True))
    body.append(_dot(cx, cy, SERIES[0], 3.4))
    for name, x, y, anchor in (("A", ax, ay + 16, "middle"), ("B", bx, ay + 16, "middle"), ("C", cx + 8, cy - 6, "start")):
        body.append(_label(x, y, name, anchor))
    body.append(text(ax + 420, ay + 34, "the line to which all points are referred", "end", "ink-3", 10))
    return svg(520, 280, "Descartes' coordinates: a line AB, a start A, and for each point C the pair AB, CB", "".join(body))


def wreath():
    """Stevin's wreath of fourteen equal balls on a triangle whose sides AB : BC are 2 : 1, the
    base horizontal: four balls on AB, two on BC, eight hanging below."""
    A, B, C = (60.0, 240.0), (348.0, 96.0), (420.0, 240.0)  # AB = 2 BC, right-angled at B
    body = [_path([A, B, C], "ink", 1.6, close=True)]
    def along(p, q, n, offset=10):
        dx, dy = q[0] - p[0], q[1] - p[1]
        length = math.hypot(dx, dy)
        nx, ny = dy / length, -dx / length
        return [(p[0] + dx * (k + 0.5) / n - nx * offset * (1 if p is A else -1), p[1] + dy * (k + 0.5) / n - ny * offset * (1 if p is A else -1)) for k in range(n)]
    upper = along(A, B, 4) + along(B, C, 2)
    lower = [(A[0] + 10 + (C[0] - A[0] - 20) * (k + 0.5) / 8, 270 + 22 * math.sin(math.pi * (k + 0.5) / 8)) for k in range(8)]
    string = [A] + upper[:4] + [B] + upper[4:] + [C] + lower[::-1] + [A]
    body.append(_path(string, "ink-3", 0.8))
    for x, y in upper:
        body.append(_circle(x, y, 9, "ink", 1.2, fill=SERIES[0], opacity=0.35))
    for x, y in lower:
        body.append(_circle(x, y, 9, "ink", 1.2, fill=SERIES[1], opacity=0.35))
    for name, (x, y), dy in (("A", A, 18), ("B", B, -10), ("C", C, 18)):
        body.append(_label(x, y + dy, name))
    body.append(text(470, 150, "AB : BC = 2 : 1", "start", "ink-2", 12))
    body.append(text(470, 168, "4 balls against 2", "start", "ink-2", 11))
    return svg(620, 320, "Stevin's wreath of spheres on a triangle", "".join(body))


def steps_and_balls():
    """Two steps a and b from one start, their parallelogram and the sum a + b; beside it the
    points at length 1 from a centre by Pythagoras (a circle) and by the taxicab rule (a square on
    its corner)."""
    f = Frame(40, 30, 260, 230, (0, 6), (0, 5))
    a, b = (4.0, 1.0), (1.0, 3.0)
    s = (a[0] + b[0], a[1] + b[1])
    body = [f.axes(ticks(0, 6, 1), ticks(0, 5, 1), "x, m", "y, m")]
    for p, q, ink, dash in (((0, 0), a, SERIES[0], None), ((0, 0), b, SERIES[1], None), (b, s, SERIES[0], "4 3"),
                            (a, s, SERIES[1], "4 3"), ((0, 0), s, "ink", None)):
        body.append(segment(f.x(p[0]), f.y(p[1]), f.x(q[0]), f.y(q[1]), ink, 1.8, dash))
    body.append(text(f.x(2.2), f.y(0.3), "𝐚", "start", SERIES[0], 13))
    body.append(text(f.x(0.2), f.y(1.8), "𝐛", "start", SERIES[1], 13))
    body.append(text(f.x(2.8), f.y(2.6), "𝐚 + 𝐛", "end", "ink", 13))
    g = Frame(380, 30, 230, 230, (-1.4, 1.4), (-1.4, 1.4))
    body.append(g.axes(ticks(-1, 1, 1), ticks(-1, 1, 1), "x", "y"))
    body.append(line(g, [(math.cos(2 * math.pi * k / 120), math.sin(2 * math.pi * k / 120)) for k in range(121)], "truth", 1.8))
    body.append(line(g, [(1, 0), (0, 1), (-1, 0), (0, -1), (1, 0)], "range", 1.8, "5 3"))
    body.append(text(g.x(0.75), g.y(0.95), "√(x² + y²) = 1", "start", "truth", 11))
    body.append(text(g.x(0), g.y(0.08), "|x| + |y| = 1", "middle", "range", 11))
    return svg(640, 300, "Two steps and their sum; the points at length 1 by Pythagoras and by the taxicab rule", "".join(body))
