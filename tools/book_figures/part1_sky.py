"""The sky of Chapters 3 and 4, "The heavens before the telescope" and "Kepler's orbits and
Galileo's telescope": the geometry their figures draw, worked as the book is built.

Every place of a planet comes from JPL's mean elements (Standish and Williams, Table 2a,
3000 BC to 3000 AD, as simulation/datasets/tycho.py holds them for Mars and the Earth), solved by
Kepler's equation; the older models (Ptolemy's equant and epicycle, Copernicus's circles) are
computed from their own constructions. Recorded figures are those of the sources: Tycho's
oppositions as Kepler tabled them (simulation/datasets/tycho.py), Kepler's periods and distances
of 1619 (simulation/datasets/third_law.py), Galileo's minutes of January 1610 (GALILEO_1610
below, from the Sidereus nuncius in Carlos's translation of 1880).

ch03.py and ch04.py name these functions for {{svg:ch03.NAME}} and {{svg:ch04.NAME}}.
"""

import functools
import html
import math

from book_figures.ch0_marks import SERIES, Frame, arrow, colour, dots, key, line, segment, svg, text, ticks
from simulation.datasets import third_law, tycho

DEG = math.pi / 180.0
ARCMIN = DEG / 60.0

# --- elements and places ----------------------------------------------------------------------

# JPL Table 2a as printed: a (au), e, I, L, longitude of perihelion, of the node (deg), and each
# rate per Julian century. Mars and the Earth-Moon barycentre as tycho.py holds them.
ELEMENTS = {
    "mars": tycho.MARS_2A,
    "earth": tycho.EARTH_2A,
    "jupiter": (
        ("5.20288700", "0.04838624", "1.30439695", "34.39644051", "14.72847983", "100.47390909"),
        ("-0.00011607", "-0.00013253", "-0.00183714", "3034.74612775", "0.21252668", "0.20469106"),
    ),
}


def _kepler(mean, e):
    """The eccentric anomaly E of E − e sin E = M, by Newton's method."""
    E = mean
    for _ in range(40):
        E -= (E - e * math.sin(E) - mean) / (1.0 - e * math.cos(E))
    return E


def place(body, t):
    """The heliocentric ecliptic place (x, y, z) in au of `body` at t Julian centuries from J2000,
    in the frame of J2000."""
    a, e, inc, mean_longitude, perihelion, node = [float(v) + float(r) * t for v, r in zip(*ELEMENTS[body])]
    E = _kepler(math.remainder((mean_longitude - perihelion) * DEG, 2.0 * math.pi), e)
    xp, yp = a * (math.cos(E) - e), a * math.sqrt(1.0 - e * e) * math.sin(E)
    w, n, i = (perihelion - node) * DEG, node * DEG, inc * DEG
    cw, sw, cn, sn, ci, si = math.cos(w), math.sin(w), math.cos(n), math.sin(n), math.cos(i), math.sin(i)
    x = (cw * cn - sw * sn * ci) * xp + (-sw * cn - cw * sn * ci) * yp
    y = (cw * sn + sw * cn * ci) * xp + (-sw * sn + cw * cn * ci) * yp
    z = sw * si * xp + cw * si * yp
    return x, y, z


def julian_calendar(year, month, day):
    """Julian centuries from J2000 at 0 h UT of a date of the Julian calendar (Tycho's, Kepler's)."""
    return (tycho.julian_day(year, month, day) - 0.5 - 2451545.0) / 36525.0


def gregorian(year, month, day):
    """Julian centuries from J2000 at 0 h UT of a date of the Gregorian calendar (Galileo's)."""
    y, m = (year - 1, month + 12) if month <= 2 else (year, month)
    b = 2 - y // 100 + y // 400
    jd = math.floor(365.25 * (y + 4716)) + math.floor(30.6001 * (m + 1)) + day + b - 1524.5
    return (jd - 2451545.0) / 36525.0


def seen_from_earth(body, t):
    """(longitude, latitude, distance) of `body` seen from the Earth at t: radians from the
    equinox of date (the general precession added), and au."""
    X, Y, Z = place(body, t)
    x, y, z = place("earth", t)
    dx, dy, dz = X - x, Y - y, Z - z
    longitude = math.atan2(dy, dx) + tycho.PRECESSION * t / 3600.0 * DEG
    return longitude, math.atan2(dz, math.hypot(dx, dy)), math.sqrt(dx * dx + dy * dy + dz * dz)


def _circle(cx, cy, r, ink="ink-3", width=1.2, dash=None, fill=None):
    style = f"fill:{colour(fill) if fill else 'none'};stroke:{colour(ink)};stroke-width:{width}"
    if dash:
        style += f";stroke-dasharray:{dash}"
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" style="{style}"/>'


def _path(points, ink="ink-2", width=1.4, dash=None, close=False):
    drawn = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    style = f"fill:none;stroke:{colour(ink)};stroke-width:{width};stroke-linejoin:round"
    if dash:
        style += f";stroke-dasharray:{dash}"
    tag = "polygon" if close else "polyline"
    return f'<{tag} points="{drawn}" style="{style}"/>'


def _dot(x, y, ink="ink", r=3.0):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" style="fill:{colour(ink)};stroke:var(--paper, #fff);stroke-width:1"/>'


def sexagesimal(value, places=2):
    """A positive number in Ptolemy's sexagesimal form, 1;2,50 for 1.04722."""
    whole = int(value)
    rest, digits = value - whole, []
    for k in range(places):
        rest *= 60.0
        if k == places - 1:
            digits.append(int(round(rest)))
        else:
            digits.append(int(rest))
            rest -= int(rest)
    for k in range(places - 1, 0, -1):  # a carry out of the last place
        if digits[k] == 60:
            digits[k] = 0
            digits[k - 1] += 1
    if digits and digits[0] == 60:
        digits[0], whole = 0, whole + 1
    return f"{whole};" + ",".join(str(d) for d in digits)


# --- Chapter 3: the retrograde loop ----------------------------------------------------------

OPPOSITION_1580 = (1580, 11, 18)  # Kepler's table, opposition I, Julian calendar


@functools.lru_cache(maxsize=None)
def loop_1580():
    """Mars seen from the Earth each day from 1 August 1580 to 28 February 1581 (Julian):
    [(day from the opposition, longitude °, latitude °)], and the two stations
    [(day, longitude °)]."""
    t0 = julian_calendar(*OPPOSITION_1580)
    rows = []
    for k in range(-109, 103):
        lon, lat, _ = seen_from_earth("mars", t0 + k / 36525.0)
        rows.append((k, (lon / DEG) % 360.0, lat / DEG))
    stations = []
    for before, here, after in zip(rows, rows[1:], rows[2:]):
        if (here[1] - before[1]) * (after[1] - here[1]) < 0:
            stations.append((here[0], here[1]))
    return rows, stations


def loop_numbers():
    """(first station day, second station day, the arc between them °, days between, the
    distance at opposition in au)."""
    rows, stations = loop_1580()
    (d1, l1), (d2, l2) = stations
    _, _, distance = seen_from_earth("mars", julian_calendar(*OPPOSITION_1580))
    return d1, d2, l1 - l2, d2 - d1, distance


def retrograde_loop():
    """Mars against the stars round the opposition of November 1580, east to the left."""
    rows, stations = loop_1580()
    frame = Frame(70, 30, 470, 220, (80, 48), (-2, 3))
    xt = [(v, f"{v}°") for v in range(80, 49, -5)]
    body = [frame.axes(xt, ticks(-2, 3, 1, "°"), "ecliptic longitude, equinox of 1580 (east to the left)", "latitude")]
    body.append(line(frame, [(lon, lat) for _, lon, lat in rows], "ink-2", 1.6))
    every = [(lon, lat) for k, lon, lat in rows if k % 10 == 0]
    body.append(dots(frame, every, "ink-2", 2.4))
    names = {-100: "10 Aug", -50: "29 Sep", 50: "7 Jan", 100: "26 Feb"}
    for k, lon, lat in rows:
        if k in names:
            body.append(text(frame.x(lon), frame.y(lat) + (18 if k == -50 else -10), names[k], "middle", "ink-2", 10))
    for k0 in (-80, 75):  # the direction of travel, an arrowhead on the path
        (_, la, ba), (_, lb, bb) = [r for r in rows if r[0] in (k0, k0 + 1)]
        xa, ya, xb, yb = frame.x(la), frame.y(ba), frame.x(lb), frame.y(bb)
        d = math.hypot(xb - xa, yb - ya)
        ux, uy = (xb - xa) / d, (yb - ya) / d
        tip = (xb + 4 * ux, yb + 4 * uy)
        body.append(f'<polygon points="{tip[0]:.1f},{tip[1]:.1f} {tip[0] - 9 * ux - 4 * uy:.1f},{tip[1] - 9 * uy + 4 * ux:.1f} '
                    f'{tip[0] - 9 * ux + 4 * uy:.1f},{tip[1] - 9 * uy - 4 * ux:.1f}" style="fill:var(--ink-2)"/>')
    for d, l in stations:
        lat = next(b for k, _, b in rows if k == d)
        body.append(dots(frame, [(l, lat)], SERIES[1], 4.2))
        if lat < 1:
            body.append(text(frame.x(l) + 9, frame.y(lat) + 4, "station, 11 Oct", "start", SERIES[1], 10))
        else:
            body.append(text(frame.x(l) + 9, frame.y(lat) + 4, "station, 24 Dec", "start", SERIES[1], 10))
    lon0, lat0 = next((l, b) for k, l, b in rows if k == 0)
    body.append(dots(frame, [(lon0, lat0)], SERIES[0], 4.2))
    body.append(text(frame.x(lon0) + 8, frame.y(lat0) + 18, "opposition, 18 Nov", "start", SERIES[0], 10))
    return svg(570, 300, "Mars's retrograde loop of 1580", "".join(body))


# --- Chapter 3: chords ---------------------------------------------------------------------------


def chord(arc_degrees):
    """Ptolemy's chord of an arc in a circle of radius 60: 120 sin(arc / 2)."""
    return 120.0 * math.sin(arc_degrees * DEG / 2.0)


def chord_figure():
    """The chord of an arc in Ptolemy's circle of radius 60 parts, and the half-chord of the
    Indian tables, R sin of the half arc, on the half angle MOB."""
    cx, cy, R = 170.0, 162.0, 128.0
    arc = 80.0
    body = [_circle(cx, cy, R, "ink-3", 1.3)]
    a1, a2 = (90 + arc / 2) * DEG, (90 - arc / 2) * DEG
    A = (cx + R * math.cos(a1), cy - R * math.sin(a1))
    B = (cx + R * math.cos(a2), cy - R * math.sin(a2))
    pts = [(cx + R * math.cos(a), cy - R * math.sin(a)) for a in [a2 + (a1 - a2) * k / 40 for k in range(41)]]
    body.append(_path(pts, SERIES[0], 3.0))
    body.append(segment(*A, *B, SERIES[1], 2.2))
    M = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
    body.append(segment(cx, cy, *A, "ink-3", 1.0))
    body.append(segment(cx, cy, *B, "ink-3", 1.0))
    body.append(segment(cx, cy, cx, cy - R, "ink-3", 1.0, "4 3"))
    # MB as a dimension line just below the chord, so that AB is seen whole
    low = M[1] + 9
    body.append(segment(M[0], low, B[0], low, SERIES[2], 2.6))
    body.append(segment(M[0], low - 4, M[0], low + 4, SERIES[2], 1.2))
    body.append(segment(B[0], low - 4, B[0], low + 4, SERIES[2], 1.2))
    # the half angle MOB, 40°
    ar = 34.0
    body.append(f'<path d="M{cx:.1f},{cy - ar:.1f} A{ar},{ar} 0 0 1 {cx + ar * math.cos(a2):.1f},{cy - ar * math.sin(a2):.1f}" '
                f'style="fill:none;stroke:{colour("ink")};stroke-width:1"/>')
    body.append(text(cx + 10, cy - ar - 6, f"{arc / 2:g}°", "start", "ink-2", 10))
    for p, name, dx, dy in ((A, "A", -14, -4), (B, "B", 8, -4), ((cx, cy), "O", -14, 14), (M, "M", -16, -6)):
        body.append(_dot(*p, "ink", 2.6))
        body.append(text(p[0] + dx, p[1] + dy, name, "start", "ink", 12))
    body.append(text(cx, cy - R - 10, f"arc AB = {arc:g}°", "middle", SERIES[0], 11))
    body.append(text(cx + 50, cy - 44, "radius 60 parts", "start", "ink-2", 10))
    x0 = 340
    lines = [
        ("Ptolemy (Almagest I.11):", "ink"),
        (f"crd {arc:g}° = AB = {sexagesimal(chord(arc))}", SERIES[1]),
        ("in parts of which the diameter is 120", "ink-2"),
        ("", "ink"),
        ("Āryabhaṭa (499):", "ink"),
        (f"jyā {arc / 2:g}° = MB = {3438 * math.sin(arc / 2 * DEG):.0f}′", SERIES[2]),
        ("radius 3438′, so arc and radius", "ink-2"),
        ("are counted in one unit, the minute", "ink-2"),
        ("", "ink"),
        ("today: AB = 120 sin(arc/2)", "ink-2"),
        ("MB = R sin(arc/2), half of AB", "ink-2"),
    ]
    y = 60
    for words, ink in lines:
        body.append(text(x0, y, words, "start", ink, 11))
        y += 18
    return svg(580, 300, "Ptolemy's chord and the Indian half-chord", "".join(body))


# --- Chapter 3: Ptolemy's model of Mars --------------------------------------------------------

PTOLEMY_MARS = {"R": 60.0, "e": 6.0, "r": 39.5}  # Almagest X.7: radius, eccentricity, epicycle


def equant_point(mean, e, R=1.0):
    """The point of a circle of radius R, centred e from the observer toward the apogee (the
    x axis), that is seen from the equant, 2e from the observer, at the angle `mean` from the
    apogee: (x, y)."""
    u = (math.cos(mean), math.sin(mean))
    du = e * u[0]
    rho = -du + math.sqrt(du * du + R * R - e * e)
    return 2.0 * e + rho * u[0], rho * u[1]


def ptolemy_model():
    """Ptolemy's model of Mars drawn to his numbers: the deferent, its centre, the equant, the
    epicycle, and the lines of one moment."""
    R, e, r = PTOLEMY_MARS["R"], PTOLEMY_MARS["e"], PTOLEMY_MARS["r"]
    s = 2.1  # pixels per part
    ox, oy = 216.0, 200.0
    apogee = 115.5 * DEG  # Ptolemy's apogee of Mars, Cancer 25;30, drawn as a direction on the page
    ca, sa = math.cos(apogee), math.sin(apogee)

    def page(x, y):  # model coordinates (apogee along x) to pixels, the apogee up and to the left
        X, Y = x * ca - y * sa, x * sa + y * ca
        return ox + s * X, oy - s * Y

    body = []
    circle = [page(*(e + R * math.cos(k * math.pi / 60), R * math.sin(k * math.pi / 60))) for k in range(121)]
    body.append(_path(circle, "ink-3", 1.3))
    mean = 200.0 * DEG
    K = equant_point(mean, e, R)
    sun_direction = mean + 80.0 * DEG  # the mean Sun's direction from the Earth at this moment
    P = (K[0] + r * math.cos(sun_direction), K[1] + r * math.sin(sun_direction))
    epicycle = [page(K[0] + r * math.cos(k * math.pi / 40), K[1] + r * math.sin(k * math.pi / 40)) for k in range(81)]
    body.append(_path(epicycle, SERIES[0], 1.4))
    E, C, Q = page(0, 0), page(e, 0), page(2 * e, 0)
    body.append(segment(*E, *page(R + e + 8, 0), "ink-3", 0.9, "4 3"))
    body.append(segment(*Q, *page(*K), SERIES[2], 1.4))
    body.append(segment(*page(*K), *page(*P), SERIES[0], 1.4))
    body.append(segment(*E, *page(*P), SERIES[1], 1.6))
    sun_end = page(r * 1.3 * math.cos(sun_direction), r * 1.3 * math.sin(sun_direction))
    body.append(segment(*E, *sun_end, "ink-3", 1.0, "2 3"))
    body.append(text(sun_end[0] + 4, sun_end[1] - 4, "to the mean Sun", "start", "ink-3", 10))
    # the three points 6 parts apart, named at the left on leader lines
    for p, name, y in ((Q, "equant", Q[1] - 26), (C, "deferent's centre", C[1] + 2), (E, "Earth", E[1] + 30)):
        body.append(_dot(*p, "ink", 2.6))
        body.append(segment(p[0] - 4, p[1], 120, y - 4, "ink-3", 0.6))
        body.append(text(116, y, name, "end", "ink-2", 10))
    for p, name, dx, dy in ((page(*K), "epicycle's centre", 8, 16), (page(*P), "Mars", 8, -6)):
        body.append(_dot(*p, "ink", 2.8))
        body.append(text(p[0] + dx, p[1] + dy, name, "start", "ink-2", 10))
    tip = page(R + e + 8, 0)
    body.append(text(tip[0] - 4, tip[1] - 6, "apogee", "end", "ink-3", 10))
    body.append(text(10, 20, "R = 60, e = 6 and 6, r = 39;30 (Almagest X.7)", "start", "ink-2", 10))
    return svg(466, 380, "Ptolemy's model of Mars", "".join(body))


def ptolemy_path():
    """The path Ptolemy's model gives Mars round the Earth over fifteen years, with the mean
    motions of Almagest IX.3: 42 revolutions in longitude and 37 of anomaly in 79 years."""
    R, e, r = PTOLEMY_MARS["R"], PTOLEMY_MARS["e"], PTOLEMY_MARS["r"]
    apogee = 115.5 * DEG
    ca, sa = math.cos(apogee), math.sin(apogee)
    px, py, ps = 180.0, 204.0, 1.6
    body = [_dot(px, py, "ink", 3.0), text(px, py + 18, "Earth", "middle", "ink-2", 10)]
    track = []
    years = 79.0
    for k in range(0, 15 * 73 + 1):
        t = k / 73.0  # years, every five days
        mean_k = 2.0 * math.pi * 42.0 / years * t
        anomaly = 2.0 * math.pi * 37.0 / years * t
        Kk = equant_point(mean_k, e, R)
        angle = mean_k + anomaly  # the epicycle's radius parallel to the line to the mean Sun
        X, Y = Kk[0] + r * math.cos(angle), Kk[1] + r * math.sin(angle)
        Xr, Yr = X * ca - Y * sa, X * sa + Y * ca
        track.append((px + ps * Xr, py - ps * Yr))
    body.append(_path(track, SERIES[1], 0.8))
    body.append(text(10, 20, "the path it gives Mars, 15 years", "start", "ink-2", 10))
    return svg(360, 384, "The path of Ptolemy's Mars round the Earth", "".join(body))


# --- Chapter 3: the best Ptolemaic Mars against the true sky ----------------------------------


def _mean_sun(t):
    a, e, inc, L, w, n = [float(v) + float(r) * t for v, r in zip(*tycho.EARTH_2A)]
    return (L + 180.0) * DEG


def _ptolemy_longitude(p, t):
    e, apogee, r, L0, rate = p
    K = equant_point(L0 + rate * t - apogee, e)
    ca, sa = math.cos(apogee), math.sin(apogee)
    X, Y = K[0] * ca - K[1] * sa, K[0] * sa + K[1] * ca
    s = _mean_sun(t)
    return math.atan2(Y + r * math.sin(s), X + r * math.cos(s))


def _solve(matrix, rhs):
    n = len(rhs)
    m = [row[:] + [rhs[i]] for i, row in enumerate(matrix)]
    for i in range(n):
        pivot = max(range(i, n), key=lambda k: abs(m[k][i]))
        m[i], m[pivot] = m[pivot], m[i]
        for k in range(n):
            if k != i:
                f = m[k][i] / m[i][i]
                m[k] = [a - f * b for a, b in zip(m[k], m[i])]
    return [m[i][n] / m[i][i] for i in range(n)]


@functools.lru_cache(maxsize=None)
def ptolemy_fit():
    """The circle with an equant and an epicycle that best fits Mars's true longitude seen from
    the Earth every 5 days, 1580 to 1600, by least squares (Gauss-Newton) on five numbers: the
    eccentricity e and epicycle r in units of the deferent's radius, the apogee, the mean
    longitude at the start and its rate. Returns (e, apogee °, r, period in years, the residuals
    [(year, model less sky, °)], rms °, largest °)."""
    t0 = julian_calendar(1580, 1, 1)
    times = [t0 + 5.0 * k / 36525.0 for k in range(int(20 * 365.25 / 5))]
    sky = []
    for t in times:
        X, Y, _ = place("mars", t)
        x, y, _ = place("earth", t)
        sky.append(math.atan2(Y - y, X - x))
    a, e, inc, L, w, n = [float(v) for v in tycho.MARS_2A[0]]
    p = [0.1, (w + 180.0) * DEG, 1.0 / 1.5237, L * DEG, float(tycho.MARS_2A[1][3]) * DEG]

    def residuals(q):
        return [math.remainder(_ptolemy_longitude(q, t) - s, 2.0 * math.pi) for t, s in zip(times, sky)]

    for _ in range(12):
        r0 = residuals(p)
        jac = []
        for j in range(5):
            q = p[:]
            h = 1e-7 * (1.0 + abs(p[j]))
            q[j] += h
            jac.append([(a1 - b1) / h for a1, b1 in zip(residuals(q), r0)])
        normal = [[sum(x * y for x, y in zip(jac[i], jac[j])) for j in range(5)] for i in range(5)]
        rhs = [-sum(x * y for x, y in zip(jac[i], r0)) for i in range(5)]
        p = [x + d for x, d in zip(p, _solve(normal, rhs))]
    res = residuals(p)
    rows = [(1580.0 + 5.0 * k / 365.25, v / DEG) for k, v in enumerate(res)]
    rms = math.sqrt(sum(v * v for v in res) / len(res)) / DEG
    return p[0], (p[1] / DEG) % 360.0, p[2], 36525.0 / 365.25 * 2.0 * math.pi / p[4], rows, rms, max(abs(v) for v in res) / DEG


def ptolemy_error():
    """The best circle with an equant and an epicycle less the true Mars, 1580 to 1600."""
    e, apogee, r, period, rows, rms, largest = ptolemy_fit()
    frame = Frame(70, 26, 480, 200, (1580, 1600), (-1.5, 1.5))
    body = [frame.axes(ticks(1580, 1600, 4), ticks(-1.5, 1.5, 0.5, "°"), "year", "model less sky, degrees")]
    body.append(segment(frame.left, frame.y(0), frame.left + frame.width, frame.y(0), "ink-3", 1.0))
    body.append(line(frame, rows, SERIES[1], 1.3))
    years = []
    for row in tycho.OPPOSITIONS:
        year = int(row[0]) + (int(row[1]) - 1 + int(row[2]) / 31.0) / 12.0
        if year < 1600:
            years.append(year)
    for y in years:
        body.append(segment(frame.x(y), frame.y(1.5), frame.x(y), frame.y(1.35), SERIES[0], 2.0))
    body.append(text(frame.x(1580.2), frame.y(1.08), "Tycho's oppositions", "start", SERIES[0], 10))
    return svg(580, 280, "Ptolemy's best Mars against the sky", "".join(body))


# --- Chapter 3: Copernicus's explanation of the loop --------------------------------------------


def copernicus_loop():
    """The Earth overtaking Mars, both on circles about the Sun: the line of sight every 20 days
    from 60 days before opposition to 60 after, and the direction of each among the stars."""
    a_mars, t_mars = 1.5237, 1.8809
    cx, cy, s = 300.0, 300.0, 92.0
    body = []
    for radius in (s, s * a_mars):  # the upper parts of the two orbits, where the overtaking happens
        arc = [(cx + radius * math.cos(a * DEG), cy - radius * math.sin(a * DEG)) for a in range(-15, 196, 3)]
        body.append(_path(arc, "ink-3", 1.0))
    body.append(_dot(cx, cy, SERIES[3], 4.5))
    body.append(text(cx, cy - 10, "Sun", "middle", "ink-2", 10))
    scale_y, per_degree = 46.0, 22.0
    body.append(segment(cx - 10 * per_degree, scale_y, cx + 10 * per_degree, scale_y, "ink-3", 1.0))
    for d in range(-10, 11, 5):
        X = cx - d * per_degree
        body.append(segment(X, scale_y - 4, X, scale_y + 4, "ink-3", 1.0))
        body.append(text(X, scale_y - 9, f"{d:+d}°".replace("+0", "0").replace("-", "−"), "middle", "ink-3", 9))
    body.append(text(cx, scale_y + 42, "direction among the stars, from the direction at opposition", "middle", "ink-3", 10))
    body.append(text(cx - 10 * per_degree - 8, scale_y + 4, "east", "end", "ink-3", 10))
    hits = copernicus_hits()
    for k in range(-3, 4):
        days = 20.0 * k
        ae = 2 * math.pi * days / 365.25 + math.pi / 2
        am = 2 * math.pi * days / (365.25 * t_mars) + math.pi / 2
        E = (cx + s * math.cos(ae), cy - s * math.sin(ae))
        M = (cx + s * a_mars * math.cos(am), cy - s * a_mars * math.sin(am))
        length = math.hypot(M[0] - E[0], M[1] - E[1])
        far = (E[0] + (M[0] - E[0]) * (length + 54) / length, E[1] + (M[1] - E[1]) * (length + 54) / length)
        ink = SERIES[1] if k == 0 else SERIES[0]
        body.append(segment(*E, *far, ink, 0.9, None if k == 0 else "3 3"))
        body.append(_dot(*E, SERIES[0], 3.0))
        body.append(_dot(*M, SERIES[1], 3.0))
        body.append(text(E[0], E[1] + 15, str(k + 4), "middle", SERIES[0], 9))
        rad_m = math.hypot(M[0] - cx, M[1] - cy)
        body.append(text(cx + (M[0] - cx) * (rad_m + 14) / rad_m, cy + (M[1] - cy) * (rad_m + 14) / rad_m + 3,
                         str(k + 4), "middle", SERIES[1], 9))
        X = cx - hits[k + 3] * per_degree
        body.append(_dot(X, scale_y, "ink", 3.2))
        dy_hit = 27 if k in (-1, 1) else 15
        body.append(text(X, scale_y + dy_hit, str(k + 4), "middle", "ink", 9.5))
    for radius, name, ink, at, anchor, dx in ((s, "the Earth's orbit", SERIES[0], 195, "start", 4),
                                              (s * a_mars, "Mars's orbit", SERIES[1], -15, "start", 8)):
        end = (cx + radius * math.cos(at * DEG), cy - radius * math.sin(at * DEG))
        body.append(text(end[0] + dx, end[1] + (22 if radius == s else 4), name, anchor, ink, 10))
    return svg(600, 366, "The Earth overtaking Mars", "".join(body))


def copernicus_hits():
    """Where the seven lines of sight of copernicus_loop meet a line far off, as longitudes
    seen from the Earth (°), for the text."""
    a_mars, t_mars = 1.5237, 1.8809
    out = []
    for k in range(-3, 4):
        days = 20.0 * k
        ae = 2 * math.pi * days / 365.25
        am = 2 * math.pi * days / (365.25 * t_mars)
        out.append(math.atan2(a_mars * math.sin(am) - math.sin(ae), a_mars * math.cos(am) - math.cos(ae)) / DEG)
    return out


# --- Chapter 3: Tycho's transversal scale -------------------------------------------------------

MURAL_RADIUS_MM = 194.0 * 10.0  # the mural quadrant's radius, about 194 cm


def transversals():
    """A stretch of 30 arcminutes of a quadrant's limb read by transversal dots, at the
    radius of Tycho's mural quadrant."""
    mm_per_arcmin = MURAL_RADIUS_MM * ARCMIN
    s = 16.0  # pixels per millimetre on the page
    left, top, height = 40.0, 62.0, 200.0
    body = []
    width_mm = 30 * mm_per_arcmin
    x = lambda minutes: left + minutes * mm_per_arcmin * s
    right = x(30)
    body.append(segment(left, top, right, top, "ink-2", 1.2))
    body.append(segment(left, top + height, right, top + height, "ink-2", 1.2))
    for m in range(0, 31, 10):
        body.append(segment(x(m), top - 8, x(m), top + height + 8, "ink-2", 1.2))
        body.append(text(x(m), top + height + 24, f"{m}′", "middle", "ink-2", 11))
    for m in range(0, 30, 10):
        body.append(segment(x(m), top + height, x(m + 10), top, SERIES[0], 1.0))
        for k in range(11):
            f = k / 10.0
            body.append(_dot(x(m) + f * (x(m + 10) - x(m)), top + height - f * height, SERIES[0], 2.2))
    reading = 13.0
    rx = x(reading)
    body.append(segment(rx, top - 22, rx, top + height + 8, SERIES[1], 1.6))
    k = 3
    body.append(_circle(x(10) + k / 10 * (x(20) - x(10)), top + height - k / 10 * height, 6.0, SERIES[1], 1.4))
    body.append(text(rx + 6, top - 12, "the alidade's edge: 13′", "start", SERIES[1], 11))
    body.append(text(right + 14, top + 4, "outer arc", "start", "ink-3", 10))
    body.append(text(right + 14, top + height + 4, "inner arc", "start", "ink-3", 10))
    body.append(text(left, 18, f"10′ of arc at radius 194 cm = {10 * mm_per_arcmin:.2f} mm along the limb", "start", "ink-2", 11))
    del width_mm
    return svg(470, 310, "Reading a minute by transversal dots", "".join(body))


# --- Chapter 3: Tycho's twelve oppositions on the orbit -----------------------------------------


def upright(x, y, words, anchor="start", size=10, ink="ink"):
    """Words that are names (a Roman numeral, a run's letter), kept upright: a tspan
    keeps the build's math pass from setting them in italic."""
    return (f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" style="fill:{colour(ink)}">'
            f'<tspan>{html.escape(words)}</tspan></text>')


def oppositions_orbit():
    """The twelve places of Mars in Kepler's table, seen from the Sun, on today's orbit."""
    cx, cy, s = 270.0, 225.0, 112.0
    a, e = float(tycho.MARS_2A[0][0]), float(tycho.MARS_2A[0][1])
    t_mid = julian_calendar(1592, 1, 1)
    perihelion = (float(tycho.MARS_2A[0][4]) + float(tycho.MARS_2A[1][4]) * t_mid) * DEG + tycho.PRECESSION * t_mid / 3600 * DEG

    def radius(lon):
        nu = lon - perihelion
        return a * (1 - e * e) / (1 + e * math.cos(nu))

    def page(r, lon):  # longitude 0 to the right, counterclockwise as seen from the north
        return cx + s * r * math.cos(lon), cy - s * r * math.sin(lon)

    orbit = [page(radius(k * math.pi / 90), k * math.pi / 90) for k in range(181)]
    body = [_path(orbit, "ink-3", 1.2), _circle(cx, cy, s, "ink-3", 0.9, "3 3")]
    body.append(_dot(cx, cy, SERIES[3], 4.5))
    body.append(text(cx + 8, cy + 16, "Sun", "start", "ink-2", 10))
    for numeral, row in zip(tycho.NUMERALS, tycho.OPPOSITIONS):
        lon = tycho.longitude(row).value
        P = page(radius(lon), lon)
        Q = page(1.0, lon)
        body.append(segment(cx, cy, *P, "ink-3", 0.8))
        body.append(_dot(*P, SERIES[1], 3.2))
        body.append(_dot(*Q, SERIES[0], 2.4))
        L = page(radius(lon) + 0.22, lon)
        body.append(upright(L[0], L[1] + 4, numeral, "middle", 10))
    body.append(segment(*page(0, perihelion), *page(radius(perihelion), perihelion), SERIES[1], 1.0, "5 3"))
    pp = page(radius(perihelion) + 0.5, perihelion)
    body.append(text(pp[0], pp[1], "perihelion", "middle", SERIES[1], 10))
    body.append(text(20, 440, "longitude 0°, the equinox of date, to the right", "start", "ink-3", 10))
    body.append(key(380, 22, [(SERIES[1], "Mars at opposition", "dot"), (SERIES[0], "the Earth, between", "dot")], size=10))
    return svg(530, 450, "Tycho's twelve oppositions of Mars", "".join(body))


# Kepler's vicarious hypothesis less the observed places, chapter 18 (1609, pp. 108-109), the
# signs worked from the printed places, in arcseconds (simulation/presets/explainers/
# MARS_ELLIPSE_AND_EQUANT.md).
VICARIOUS = (9, 94, 96, 16, 132, 51, 42, 14, 3, 18, -107, -27)


def vicarious_residuals():
    """The vicarious hypothesis less Tycho's twelve places, in arcminutes, beside 2′."""
    frame = Frame(70, 24, 460, 190, (0.3, 12.7), (-3, 3))
    xt = [(k + 1, n) for k, n in enumerate(tycho.NUMERALS)]
    body = [frame.axes(xt, ticks(-3, 3, 1, "′"), "opposition (1580 to 1604)", "hypothesis less observed")]
    body.append(
        f'<rect x="{frame.left:.1f}" y="{frame.y(2):.1f}" width="{frame.width:.1f}" '
        f'height="{frame.y(-2) - frame.y(2):.1f}" style="fill:{colour(SERIES[0])};fill-opacity:0.08"/>'
    )
    for k, seconds in enumerate(VICARIOUS):
        x = frame.x(k + 1)
        body.append(segment(x, frame.y(0), x, frame.y(seconds / 60.0), SERIES[1], 6.0))
    body.append(text(frame.x(0.5), frame.y(2.3), "Kepler's two minutes", "start", SERIES[0], 10))
    return svg(560, 270, "Kepler's vicarious hypothesis against Tycho", "".join(body))


# --- Chapter 4: the equant against the ellipse ----------------------------------------------------


def equant_anomaly(mean, e):
    """The angle from perihelion, seen from the Sun, of a planet on a circle of radius 1 centred
    e from the Sun, uniform about the equant 2e from the Sun (Ptolemy's bisection)."""
    rho = e * math.cos(mean) + math.sqrt(1.0 - (e * math.sin(mean)) ** 2)
    return math.atan2(rho * math.sin(mean), -2.0 * e + rho * math.cos(mean))


def true_anomaly(mean, e):
    E = _kepler(mean, e)
    return 2.0 * math.atan2(math.sqrt(1 + e) * math.sin(E / 2), math.sqrt(1 - e) * math.cos(E / 2))


MARS_E = float(tycho.MARS_2A[0][1])


@functools.lru_cache(maxsize=None)
def equant_gap():
    """[(mean anomaly °, equant less ellipse ′)] over a turn for Mars, the largest gap and its
    place, and the gaps at Tycho's twelve oppositions."""
    rows = []
    for k in range(721):
        M = k * 0.5 * DEG
        rows.append((k * 0.5, math.remainder(equant_anomaly(M, MARS_E) - true_anomaly(M, MARS_E), 2 * math.pi) / ARCMIN))
    worst = max(rows, key=lambda r: abs(r[1]))
    at = []
    for row in tycho.OPPOSITIONS:
        t = tycho.moment(row)
        e, mean, *_ = tycho._anomalies(t)
        m = mean % (2 * math.pi)
        at.append((m / DEG, math.remainder(equant_anomaly(m, MARS_E) - true_anomaly(m, MARS_E), 2 * math.pi) / ARCMIN))
    return rows, worst, at


def equant_minus_ellipse():
    """Ptolemy's bisected equant less Kepler's ellipse for Mars over a turn, Tycho's twelve
    oppositions marked, beside a band of 2′."""
    rows, worst, at = equant_gap()
    frame = Frame(70, 24, 470, 200, (0, 360), (-10, 10))
    body = [frame.axes(ticks(0, 360, 45, "°"), ticks(-10, 10, 5, "′"), "mean anomaly, from perihelion", "equant less ellipse")]
    body.append(
        f'<rect x="{frame.left:.1f}" y="{frame.y(2):.1f}" width="{frame.width:.1f}" '
        f'height="{frame.y(-2) - frame.y(2):.1f}" style="fill:{colour(SERIES[0])};fill-opacity:0.08"/>'
    )
    body.append(line(frame, rows, SERIES[1], 1.8))
    body.append(dots(frame, at, "ink", 3.4))
    for (m, g), n in zip(at, tycho.NUMERALS):
        body.append(text(frame.x(m), frame.y(g) + (14 if g < 0 else -8), n, "middle", "ink-2", 9))
    body.append(text(frame.x(4), frame.y(2.6), "±2′, Tycho's precision", "start", SERIES[0], 10))
    return svg(580, 280, "Ptolemy's equant against Kepler's ellipse", "".join(body))


# --- Chapter 4: the area law ----------------------------------------------------------------------


def area_construction():
    """Kepler's area of a sector of the ellipse from the Sun, by the circle on its long axis:
    drawn for e = 0.5 so that the parts can be seen."""
    e, s = 0.5, 150.0
    b = math.sqrt(1 - e * e)
    cx, cy = 230.0, 200.0
    E = 112.0 * DEG
    body = [_circle(cx, cy, s, "ink-3", 1.0, "4 3")]
    ell = [(cx + s * math.cos(k * math.pi / 90), cy - s * b * math.sin(k * math.pi / 90)) for k in range(181)]
    body.append(_path(ell, "ink-2", 1.5))
    S = (cx + s * e, cy)
    Qp = (cx + s * math.cos(E), cy - s * math.sin(E))
    Pp = (cx + s * math.cos(E), cy - s * b * math.sin(E))
    A = (cx + s, cy)
    circ_sector = [S, A] + [(cx + s * math.cos(E * k / 30), cy - s * math.sin(E * k / 30)) for k in range(31)]
    ell_sector = [S, A] + [(cx + s * math.cos(E * k / 30), cy - s * b * math.sin(E * k / 30)) for k in range(31)]
    body.append(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in circ_sector)}" style="fill:{colour(SERIES[0])};fill-opacity:0.10;stroke:none"/>')
    body.append(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in ell_sector)}" style="fill:{colour(SERIES[1])};fill-opacity:0.18;stroke:none"/>')
    body.append(segment(cx - s - 10, cy, cx + s + 10, cy, "ink-3", 0.9))
    body.append(segment(cx, cy, *Qp, "ink-3", 1.0))
    body.append(segment(*S, *Qp, SERIES[0], 1.2))
    body.append(segment(*S, *Pp, SERIES[1], 1.6))
    body.append(segment(Qp[0], cy, *Qp, "ink-3", 1.0, "3 3"))
    for p, name, dx, dy in (((cx, cy), "C", -6, 16), (S, "S", 2, 16), (Qp, "Q", 6, -6), (Pp, "P", 8, 12), (A, "A", 6, 16), ((Qp[0], cy), "H", -12, 16)):
        body.append(_dot(*p, "ink", 2.6))
        body.append(text(p[0] + dx, p[1] + dy, name, "start", "ink", 12))
    arc = [(cx + 24 * math.cos(E * k / 20), cy - 24 * math.sin(E * k / 20)) for k in range(21)]
    body.append(_path(arc, "ink-2", 1.0))
    body.append(text(cx + 30, cy - 12, "E", "start", "ink-2", 11))
    x0, y = 420, 70
    for words, ink in (
        ("HP : HQ = b : a at every point,", "ink"),
        ("so every area of the ellipse is", "ink"),
        ("b/a of the circle's above it.", "ink"),
        ("", "ink"),
        ("circle: SAQ = CAQ − CSQ", SERIES[0]),
        ("  = ½a²E − ½(ae)(a sin E)", SERIES[0]),
        ("ellipse: SAP = (b/a) SAQ", SERIES[1]),
        ("  = ½ab(E − e sin E)", SERIES[1]),
    ):
        body.append(text(x0, y, words, "start", ink, 11))
        y += 19
    return svg(680, 380, "Kepler's sector by the circle", "".join(body))


def equal_areas():
    """Mars's orbit drawn to scale, the Sun at a focus, in twelve sectors of equal time."""
    a, e = 1.0, MARS_E
    b = math.sqrt(1 - e * e)
    cx, cy, s = 250.0, 200.0, 165.0
    S = (cx + s * a * e, cy)
    body = []
    pts = []
    for k in range(13):
        M = 2 * math.pi * k / 12
        E = _kepler(M, e)
        pts.append(E)
    for k in range(12):
        E0, E1 = pts[k], pts[k + 1] if k < 11 else 2 * math.pi
        arc = [(cx + s * math.cos(E0 + (E1 - E0) * j / 20), cy - s * b * math.sin(E0 + (E1 - E0) * j / 20)) for j in range(21)]
        ink = SERIES[0] if k % 2 == 0 else SERIES[2]
        body.append(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in [S] + arc)}" style="fill:{colour(ink)};fill-opacity:0.14;stroke:{colour(ink)};stroke-width:0.8"/>')
    body.append(_circle(cx, cy, s, "ink-3", 0.8, "3 3"))
    body.append(_dot(*S, SERIES[3], 4.5))
    body.append(text(S[0] + 8, S[1] + 16, "Sun", "start", "ink-2", 10))
    body.append(_dot(cx, cy, "ink-3", 2.0))
    body.append(text(cx - 6, cy - 8, "centre", "end", "ink-3", 10))
    body.append(text(cx + s + 6, cy - 6, "perihelion", "start", "ink-2", 10))
    body.append(text(cx - s - 6, cy - 6, "aphelion", "end", "ink-2", 10))
    return svg(560, 400, "Mars's orbit in twelve equal times", "".join(body))


def lunula():
    """The circle on Mars's long axis and the ellipse inside it, at the mean distance: the gap
    a − b, and the angle at P whose secant is a / b; drawn with Kepler's greatest optical
    equation, 5° 18′, so that e = sin 5° 18′."""
    e = math.sin(5.3 * DEG)
    b = math.sqrt(1 - e * e)
    cx, cy, s = 200.0, 230.0, 180.0
    S = (cx + s * e, cy)
    Q = (cx, cy - s)
    P = (cx, cy - s * b)
    body = [_path([(cx + s * math.cos(k * math.pi / 90), cy - s * math.sin(k * math.pi / 90)) for k in range(91)], "ink-3", 1.0, "4 3")]
    body.append(_path([(cx + s * math.cos(k * math.pi / 90), cy - s * b * math.sin(k * math.pi / 90)) for k in range(91)], "ink-2", 1.5))
    body.append(segment(cx - 10, cy, cx + s + 10, cy, "ink-3", 0.9))
    body.append(segment(cx, cy, *Q, "ink-3", 0.9))
    body.append(segment(*S, *P, SERIES[1], 1.6))
    for p, name, dx, dy in (((cx, cy), "C", -14, 14), (S, "S", 2, 16), (P, "P", -14, 14)):
        body.append(_dot(*p, "ink", 2.6))
        body.append(text(p[0] + dx, p[1] + dy, name, "start", "ink", 12))
    angle = math.asin(e)
    arc = [(P[0] + 40 * math.sin(angle * k / 10), P[1] + 40 * math.cos(angle * k / 10)) for k in range(11)]
    body.append(_path(arc, SERIES[1], 1.0))
    body.append(text(P[0] + 8, P[1] + 56, "5° 18′", "start", SERIES[1], 10))
    # the gap at P magnified a hundred times
    zx, zy, zs = 470.0, 150.0, 100.0
    gap = (1 - b) * s * zs
    body.append(segment(zx - 60, zy, zx + 60, zy, "ink-3", 1.2, "4 3"))
    body.append(segment(zx - 60, zy + gap, zx + 60, zy + gap, "ink-2", 1.5))
    body.append(segment(zx + 70, zy, zx + 70, zy + gap, SERIES[1], 1.4))
    body.append(text(zx + 76, zy + gap / 2 + 4, f"a − b = {1 / b - 1:.5f} b", "start", SERIES[1], 10))
    body.append(text(zx - 60, zy - 8, "circle", "start", "ink-3", 10))
    body.append(text(zx - 60, zy + gap + 16, "ellipse", "start", "ink-2", 10))
    body.append(text(zx, zy - 30, "above C, magnified 100 times", "middle", "ink-2", 10))
    body.append(text(30, 26, f"e = sin 5° 18′ = {e:.5f}: CS = ae, SP = a, CP = b", "start", "ink-2", 10))
    return svg(660, 280, "The lunula of Mars's orbit", "".join(body))


# --- Chapter 4: the third law -------------------------------------------------------------------


def kepler_1619_rows():
    """[(planet, Kepler's mean distance, his period in years, a^(3/2))] from Harmonices mundi."""
    earth = third_law.kepler_period("Earth").value
    out = []
    for p in third_law.PLANETS:
        a = third_law.kepler_distance(p).value
        out.append((p, a, third_law.kepler_period(p).value / earth, a**1.5))
    return out


def third_law_figure():
    """Kepler's six periods against his mean distances, on logarithmic axes, and the line of
    slope 3/2 through the Earth."""
    rows = kepler_1619_rows()
    frame = Frame(80, 24, 420, 280, (0.3, 12.0), (0.2, 40.0), xlog=True, ylog=True)
    xt = [(v, f"{v:g}") for v in (0.3, 0.5, 1, 2, 5, 10)]
    yt = [(v, f"{v:g}") for v in (0.2, 0.5, 1, 2, 5, 10, 20)]
    body = [frame.axes(xt, yt, "mean distance, the Earth's = 1", "period, years")]
    body.append(line(frame, [(x, x**1.5) for x in (0.3, 12.0)], SERIES[1], 1.4))
    for name, a, T, _ in rows:
        body.append(dots(frame, [(a, T)], SERIES[0], 4.0))
        body.append(text(frame.x(a) + 8, frame.y(T) + 14, name, "start", "ink-2", 10))
    body.append(text(frame.x(0.6), frame.y(12), "T = a^(3/2)", "start", SERIES[1], 11))
    return svg(540, 360, "Kepler's periods and distances, 1619", "".join(body))


# --- Chapter 4: Galileo's moons of Jupiter --------------------------------------------------------

# Galileo's distances, January and February 1610, from the Sidereus nuncius (Carlos's
# translation, 1880): (day of January, hours after sunset, [arcminutes, east positive]). Where he
# gives intervals, the distance is their sum.
GALILEO_1610 = (
    (12, 1.0, [2.0, -2.0]),
    (13, 1.0, [2.0, -1.0, -2.0, -3.0]),
    (15, 3.0, [-2.0, -4.0, -6.0, -10.0]),
    (16, 1.0, [40 / 60, -40 / 60, -8.0]),
    (17, 0.5, [3.0, -11.0]),
    (18, 1 / 3, [8.0, -10.0]),
    (19, 2.0, [6.0, -5.0, -9.0]),
    (21, 0.5, [50 / 60, 100 / 60, 150 / 60, -4.0]),
    (22, 2.0, [5.0, -1.0, -100 / 60, -7.0]),
    (23, 2 / 3, [160 / 60, 160 / 60 + 7.0, -200 / 60]),
    (24, 1.0, [2.0, 2.5, 11.5]),
    (25, 5 / 3, [6.0, 11.0]),
    (26, 2 / 3, [-3.0, 16 / 3, 16 / 3 + 6.0]),
    (27, 1.0, [7.0]),
    (30, 1.0, [2.5, -3.0, -4.0]),
    (31, 2.0, [140 / 60, 140 / 60 + 0.5, -10.0]),
    (32, 2.0, [6.0, 20 / 60, -8.0]),
    (33, 1.0, [6.0, -4.0, -12.0]),
)

# Each moon at 16 h 48 min UT on 7 January 1610 (Gregorian), the Earth straight down the page and
# east to the left, from JPL's Horizons as the preset GALILEOS_MOONS_1610 starts them
# (worlds/tier5/GALILEOS_MOONS_1610.scene): place (m) and velocity (m/s).
MOONS_1610 = {
    "Io": ((-416162941.72, -68728785.36), (2825.1602, -17106.7623)),
    "Europa": ((-429884521.03, -515339217.00), (10553.2569, -8803.2924)),
    "Ganymede": ((1005422443.59, -367262671.58), (3733.0208, 10219.5600)),
    "Callisto": ((-1685006218.09, 839829348.73), (-3659.5393, -7342.3803)),
}
AU = 149597870700.0


@functools.lru_cache(maxsize=None)
def moon_tracks():
    """{moon: [(east offset ′, day of January as a number)]}: each moon on its circle at its
    sidereal rate, projected across the line of sight from the Earth, which turns and lengthens
    as the Earth and Jupiter move; from 7 January to 2 February 1610, every hour."""
    t0 = gregorian(1610, 1, 7) + 16.8 / 24.0 / 36525.0

    def jupiter(t):
        X, Y, _ = place("jupiter", t)
        x, y, _ = place("earth", t)
        return math.atan2(Y - y, X - x), math.hypot(X - x, Y - y)

    lam0, _ = jupiter(t0)
    out = {}
    for name, ((x, y), (vx, vy)) in MOONS_1610.items():
        r = math.hypot(x, y)
        n = (x * vy - y * vx) / (r * r)
        th = math.atan2(y, x)
        rows = []
        for h in range(0, 26 * 24 + 1):
            days = h / 24.0
            lam, delta = jupiter(t0 + days / 36525.0)
            d = lam - lam0
            u = th + n * days * 86400.0
            east = (-r * math.cos(u) * math.cos(d) - r * math.sin(u) * math.sin(d)) / (delta * AU) / ARCMIN
            rows.append((east, 7.0 + (16.8 - 15.8) / 24.0 + days))
        out[name] = rows
    return out


def galileo_moons():
    """Galileo's distances of the moons from Jupiter, night by night, beside the four moons'
    places computed for those nights."""
    tracks = moon_tracks()
    frame = Frame(80, 30, 480, 520, (13.5, -13.5), (33.6, 11.5))
    xt = [(v, f"{abs(v)}′") for v in (12, 8, 4, 0, -4, -8, -12)]
    yt = [(d, f"{d if d <= 31 else d - 31} {'Jan' if d <= 31 else 'Feb'}") for d in range(12, 34, 2)]
    body = [frame.axes(xt, yt, "", "")]
    body.append(text(frame.x(7), frame.top + frame.height + 36, "east of Jupiter", "middle", "ink-2", 11))
    body.append(text(frame.x(-7), frame.top + frame.height + 36, "west of Jupiter", "middle", "ink-2", 11))
    body.append(segment(frame.x(0), frame.top, frame.x(0), frame.top + frame.height, "ink-3", 1.0))
    for k, (name, rows) in enumerate(tracks.items()):
        pts = [(x, y) for x, y in rows if 11.5 <= y <= 33.6]
        body.append(line(frame, pts, SERIES[k], 1.0, opacity=0.75))
    for day, hours, places in GALILEO_1610:
        y = day + hours / 24.0
        body.append(dots(frame, [(x, y) for x in places], "ink", 3.2))
    entries = [(SERIES[0], "Io"), (SERIES[1], "Europa"), (SERIES[2], "Ganymede"), (SERIES[3], "Callisto"), ("ink", "Galileo's places", "dot")]
    x = 84
    for ink, words, *kind in entries:
        body.append(key(x, 612, [(ink, words, *kind)]))
        x += 108
    return svg(620, 628, "Galileo's moons of Jupiter, January 1610", "".join(body))


# --- Chapter 4: the phases of Venus ---------------------------------------------------------------

VENUS_A = 0.72333566
VENUS_RADIUS_KM = 6051.8


def _phase_disc(cx, cy, r, lit, bright_right=True):
    """A disc of radius r with the fraction `lit` of its face lit, the lit limb on one side: the
    lit part bounded by the bright limb and the terminator, x = −side r cos θ (2 lit − 1)."""
    side = 1.0 if bright_right else -1.0
    limb = [(cx + side * r * math.cos(t), cy + r * math.sin(t)) for t in [(-90 + 6 * k) * DEG for k in range(31)]]
    term = [(cx - side * r * math.cos(t) * (2 * lit - 1), cy + r * math.sin(t)) for t in [(90 - 6 * k) * DEG for k in range(31)]]
    drawn = " ".join(f"{x:.2f},{y:.2f}" for x, y in limb + term)
    return (
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" style="fill:var(--paper, #fff);stroke:{colour("ink-3")};stroke-width:0.8"/>'
        f'<polygon points="{drawn}" style="fill:{colour(SERIES[3])};fill-opacity:0.6;stroke:none"/>'
    )


def venus_phases_numbers():
    """[(days after superior conjunction, elongation °, lit fraction, angular diameter ″)] over a
    synodic period, Venus and the Earth on circles."""
    out = []
    synodic = 583.92
    for k in range(0, 9):
        days = synodic * k / 8.0 * 0.999 + (2.0 if k == 0 else 0.0)
        angle = 2 * math.pi * days / synodic
        venus = (-VENUS_A * math.cos(angle), -VENUS_A * math.sin(angle))  # the Sun at the origin, the Earth at (1, 0)
        to_v = (venus[0] - 1.0, venus[1])
        dist = math.hypot(*to_v)
        to_sun = (-1.0, 0.0)
        elong = math.acos((to_v[0] * to_sun[0] + to_v[1] * to_sun[1]) / dist)
        sun_v = (-venus[0], -venus[1])
        earth_v = (-to_v[0], -to_v[1])
        phase = math.acos((sun_v[0] * earth_v[0] + sun_v[1] * earth_v[1]) / (math.hypot(*sun_v) * dist))
        lit = (1 + math.cos(phase)) / 2
        size = 2 * VENUS_RADIUS_KM / (dist * AU / 1000.0) / DEG * 3600
        out.append((days, elong / DEG, lit, size, venus[1] > 0))
    return out


PTOLEMY_VENUS = {"D": 622.5, "r_over_D": 43 / 60 + 10 / 3600, "sun": 1210.0}  # Earth radii (Planetary Hypotheses); Almagest X


def ptolemy_venus():
    """[(lit fraction, elongation °, distance)] of Venus on Ptolemy's epicycle, its centre on the
    line to the Sun at 622.5 Earth radii, the Sun at 1210: seven places from the far point of
    the epicycle round to the near point and back up the other side."""
    D, r, sun = PTOLEMY_VENUS["D"], PTOLEMY_VENUS["r_over_D"] * PTOLEMY_VENUS["D"], PTOLEMY_VENUS["sun"]
    out = []
    for angle in (30, 70, 110, 180, 250, 290, 330):
        a = angle * DEG
        v = (D + r * math.cos(a), r * math.sin(a))
        dist = math.hypot(*v)
        to_sun = (sun - v[0], -v[1])
        to_earth = (-v[0], -v[1])
        phase = math.acos((to_sun[0] * to_earth[0] + to_sun[1] * to_earth[1]) / (math.hypot(*to_sun) * dist))
        out.append(((1 + math.cos(phase)) / 2, math.degrees(math.atan2(v[1], v[0])), dist))
    return out


def venus_phases():
    """Venus through one synodic period with the Sun at the centre, the lit fraction and the
    apparent size computed; beside it, the phases Ptolemy's arrangement allows."""
    rows = venus_phases_numbers()
    body = []
    scale = 1.4  # pixels per arcsecond
    x = 50.0
    for days, elong, lit, size, east in rows[1:-1]:
        r = max(size * scale / 2, 2.0)
        body.append(_phase_disc(x + r, 90, r, lit, bright_right=not east))
        body.append(text(x + r, 160, f"{lit * 100:.0f}%", "middle", "ink-2", 10))
        body.append(text(x + r, 175, f"{size:.0f}″", "middle", "ink-3", 10))
        x += 2 * r + 22
    body.append(text(30, 26, "Sun at the centre: Venus through one synodic period, discs to one scale", "start", "ink-2", 11))
    body.append(text(30, 215, "Ptolemy's arrangement: Venus always nearer than the Sun, always less than half lit", "start", "ink-2", 11))
    x = 50.0
    nearest = max(row[3] for row in rows)
    ptolemaic = ptolemy_venus()
    closest = min(d for _, _, d in ptolemaic)
    for lit, elong, dist in ptolemaic:
        r = nearest * closest / dist * scale / 2
        body.append(_phase_disc(x + r, 285, r, lit))
        body.append(text(x + r, 355, f"{lit * 100:.0f}%", "middle", "ink-2", 10))
        x += 2 * r + 22
    return svg(720, 370, "The phases of Venus", "".join(body))


# --- Chapter 4: the height of a lunar mountain ----------------------------------------------------


def moon_mountain():
    """Galileo's construction: a summit lit at a twentieth of the Moon's diameter beyond the
    terminator, the Moon's radius 1000 of his units."""
    body = []
    cx, cy, s = 110.0, 170.0, 0.09
    body.append(_circle(cx, cy, 1000 * s, "ink-2", 1.2))
    body.append(segment(cx, cy - 1000 * s - 10, cx, cy + 1000 * s + 10, "ink-3", 0.9, "3 3"))
    body.append(text(cx, cy + 1000 * s + 24, "the Moon, radius 1000", "middle", "ink-2", 10))
    wx, wy, ws = 250.0, 40.0, 3.2
    body.append(f'<rect x="{cx - 5:.1f}" y="{cy - 1000 * s - 4:.1f}" width="12" height="8" style="fill:none;stroke:{colour(SERIES[1])};stroke-width:1"/>')
    body.append(f'<rect x="{wx:.1f}" y="{wy:.1f}" width="380" height="110" style="fill:none;stroke:{colour(SERIES[1])};stroke-width:0.8"/>')
    body.append(segment(cx + 7, cy - 1000 * s - 4, wx, wy, SERIES[1], 0.7, "2 2"))
    C = (wx + 20, wy + 40)
    pts = []
    for k in range(0, 61):
        ang = (k / 60) * (112 / 1000)
        pts.append((C[0] + ws * 1000 * math.sin(ang), C[1] + ws * 1000 * (1 - math.cos(ang))))
    body.append(_path(pts, "ink-2", 1.5))
    body.append(segment(wx + 4, C[1], wx + 376, C[1], SERIES[3], 1.4))
    body.append(text(wx + 376, C[1] - 8, "the Sun's ray that grazes the limb at C", "end", SERIES[3], 10))
    ang = 100 / 1000
    A = (C[0] + ws * 1000 * math.sin(ang), C[1] + ws * 1000 * (1 - math.cos(ang)))
    Dp = (C[0] + ws * 100.0, C[1])
    body.append(segment(*A, *Dp, SERIES[1], 2.4))
    for p, name, dx, dy in ((C, "C", -4, 18), (A, "A", 8, 14), (Dp, "D", 6, 16)):
        body.append(_dot(*p, "ink", 2.6))
        body.append(text(p[0] + dx, p[1] + dy, name, "start", "ink", 12))
    body.append(text(wx + 230, wy + 100, "the limb, radius EC = 1000", "start", "ink-2", 10))
    y = wy + 136
    for words, ink in (
        ("CD = 100, a twentieth of the diameter CF = 2000", "ink-2"),
        ("ED² = EC² + CD² = 1 000 000 + 10 000 = 1 010 000", "ink-2"),
        ("so ED > 1004, and AD = ED − EA > 4", SERIES[1]),
        ("(√1 010 000 = 1004.99, so AD = 4.99)", "ink-3"),
        ("the window is drawn 36 times larger than the Moon at left", "ink-3"),
    ):
        body.append(text(wx, y, words, "start", ink, 10))
        y += 17
    return svg(660, 280, "Galileo's lunar mountain", "".join(body))


def _escape(words):
    return html.escape(words)
