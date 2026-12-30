"""Chapter 20's figures, "Optics": the path of least time, Huygens's construction of the
refracted wave, N-BK7's index against the wavelength, Young's two slits, Newton's rings under
his own lens, the shadow of Arago's disc, a straight edge's shadow as the wavelength shrinks,
Cherenkov's cone, and the chronology of the chapter.

Each function returns one SVG element as text, for {{svg:ch20.NAME}}. Every index, angle,
intensity and time is the engine's (physics/electromagnetism/optics: fresnel, interference, diffraction,
layers, rays; simulation.datasets.optics for SCHOTT's and IAPWS's indices), worked as the book
is built. Newton's figures are copied from the Opticks, Book II, Part I, Observation 6.
"""

import math

from book_figures.ch0_marks import (
    SERIES,
    Frame,
    arrow,
    clipped,
    dots,
    key,
    line,
    number,
    segment,
    svg,
    text,
    ticks,
    title,
)
from mathematics.core.quantity import DIMENSIONLESS, METRE, SECOND, decimal
from mathematics.core.quantity import sqrt as root
from mathematics.geometry.vector import Vector2
from physics.electromagnetism.optics import diffraction, fresnel, interference, layers
from mathematics.special import trigonometric as functions
from simulation.datasets.optics import INCH, N_BK7_INDICES, n_bk7, water
from simulation.mixins.optics import least_time_crossing


def _m(x):
    return decimal(str(x), METRE)


def _deg(x):
    return functions.PI * decimal(str(x), DIMENSIONLESS) / 180.0


# --- the path of least time ----------------------------------------------------------------

LIFEGUARD = {"start": (0.0, 20.0), "end": (30.0, -10.0), "speeds": ("7", "2")}  # m, m/s


def lifeguard():
    """The crossing and time of the quickest path, the straight line's time, and the time of
    the path through each crossing x along the waterline: (crossing, least, straight, curve)."""
    (x0, y0), (x1, y1) = LIFEGUARD["start"], LIFEGUARD["end"]
    v1, v2 = (decimal(s, METRE / SECOND) for s in LIFEGUARD["speeds"])
    record = {
        "start": Vector2(_m(x0), _m(y0)),
        "end": Vector2(_m(x1), _m(y1)),
        "point": Vector2(_m(0), _m(0)),
        "along": Vector2(_m(1), _m(0)),
        "speeds": (v1, v2),
    }
    crossing, least = least_time_crossing(record)

    def time(x):
        sand = root(_m(x - x0) * _m(x - x0) + _m(y0) * _m(y0)) / v1
        swim = root(_m(x1 - x) * _m(x1 - x) + _m(y1) * _m(y1)) / v2
        return sand + swim

    straight_x = x0 + (x1 - x0) * y0 / (y0 - y1)
    curve = [(0.3 * k, time(0.3 * k).value) for k in range(101)]
    return crossing[0].value, least, time(straight_x), curve


def least_time():
    """Left: the beach, the quickest path bent at the waterline and the straight line. Right:
    the time against the crossing point, least at the engine's crossing."""
    crossing, least, straight, curve = lifeguard()
    body = [title(20, 18, "the beach (m)"), title(350, 18, "time against the crossing x")]
    beach = Frame(40, 50, 260, 230, (-2, 34), (-14, 22))
    body.append(beach.axes(ticks(0, 30, 10), ticks(-10, 20, 10)))
    body.append(segment(beach.x(-2), beach.y(0), beach.x(34), beach.y(0), "ink-2", 1.4))
    body.append(text(beach.x(33), beach.y(0) - 5, "waterline", "end", "ink-2", 10))
    (x0, y0), (x1, y1) = LIFEGUARD["start"], LIFEGUARD["end"]
    body.append(line(beach, [(x0, y0), (crossing, 0.0), (x1, y1)], "range", 2.2))
    body.append(line(beach, [(x0, y0), (x1, y1)], "ink-3", 1.4, "5 4"))
    body.append(dots(beach, [(x0, y0), (x1, y1)], "ink-2", 3.5))
    body.append(text(beach.x(x0) + 6, beach.y(y0) + 4, "lifeguard, 7 m/s on sand", "start", None, 10))
    body.append(text(beach.x(x1) - 6, beach.y(y1) + 14, "swimmer, 2 m/s in water", "end", None, 10))
    times = Frame(370, 50, 250, 230, (0, 30), (9.5, 12.5))
    body.append(times.axes(ticks(0, 30, 10), ticks(10, 12, 1), "crossing x, m", "time, s"))
    body.append(clipped(times, "ch20-least", line(times, curve, "range", 2.0)))
    body.append(dots(times, [(crossing, least.value)], "truth", 4))
    body.append(text(times.x(crossing) - 4, times.y(least.value) + 18,
                     f"least {number(least.value, 6)} s at {number(crossing, 6)} m", "end", "truth", 10))
    sx = x0 + (x1 - x0) * y0 / (y0 - y1)
    body.append(dots(times, [(sx, straight.value)], "ink-2", 3.5))
    body.append(text(times.x(sx) - 6, times.y(straight.value) - 6,
                     f"straight line {number(straight.value, 6)} s", "end", "ink-2", 10))
    return svg(640, 314, "The quickest path from the sand to the swimmer bends at the waterline", "".join(body))


# --- Huygens's construction ------------------------------------------------------------------

HUYGENS_INCIDENCE, HUYGENS_RATIO = 45, "1.5"  # degrees; Huygens's 'less quickly by one-third'


def huygens_angles():
    """The incidence and the refraction (degrees) for the speeds in the ratio 3 to 2."""
    n = decimal(HUYGENS_RATIO, DIMENSIONLESS)
    refracted = functions.degrees(fresnel.snell(1.0, n, _deg(HUYGENS_INCIDENCE)))
    return HUYGENS_INCIDENCE, refracted


def huygens():
    """A plane front AC reaches the surface at A first; while C runs on to B the wavelets from
    each point K on AB grow to two-thirds of the distance left, and their common tangent BN is
    the refracted front."""
    incidence, refracted = huygens_angles()
    i, r = math.radians(incidence), math.radians(refracted.value)
    frame = Frame(30, 24, 580, 330, (-0.25, 1.35), (-0.62, 0.58))
    parts = [segment(frame.x(-0.25), frame.y(0), frame.x(1.35), frame.y(0), "ink-2", 1.4)]
    parts.append(text(frame.x(1.33), frame.y(0) - 6, "air", "end", "ink-2", 10))
    parts.append(text(frame.x(1.33), frame.y(0) + 14, "glass, light two-thirds as fast", "end", "ink-2", 10))
    AB = 1.0
    cb = AB * math.sin(i)  # the distance C still has to run, in the air
    # the incident front AC: from A (0, 0) at right angles to the rays
    C = (AB - cb * math.sin(i), cb * math.cos(i))
    parts.append(line(frame, [(0.0, 0.0), C], "ink", 2.0))
    parts.append(line(frame, [C, (AB, 0.0)], "ink-3", 1.2, "4 3"))
    for x, y, words, anchor in ((0.0, 0.0, "A", "end"), (AB, 0.0, "B", "start"), (C[0], C[1], "C", "start")):
        parts.append(text(frame.x(x) + (6 if anchor == "start" else -6), frame.y(y) - 6, words, anchor, None, 12))
    # wavelets from K on AB, radius (2/3) of the distance K's piece still has to run
    ratio = 1.0 / float(HUYGENS_RATIO)
    for k in range(0, 5):
        s = k / 4.0  # K = (s, 0)
        radius = ratio * (AB - s) * math.sin(i)
        if radius <= 0:
            continue
        points = [(s + radius * math.cos(t), -radius * math.sin(t)) for t in [math.pi * j / 60 for j in range(61)]]
        parts.append(line(frame, points, "range", 1.2, None, 0.7))
    # the refracted front BN, tangent to the wavelet from A at N
    radius_a = ratio * AB * math.sin(i)
    N = (radius_a * math.sin(r), -radius_a * math.cos(r))
    parts.append(line(frame, [(AB, 0.0), N], "truth", 2.2))
    parts.append(text(frame.x(N[0]) - 6, frame.y(N[1]) + 14, "N", "end", "truth", 12))
    parts.append(line(frame, [(0.0, 0.0), N], "ink-2", 1.2, "2 3"))
    # the normal at A and the incident ray DA
    parts.append(segment(frame.x(0), frame.y(0.36), frame.x(0), frame.y(-0.6), "ink-3", 1.0, "3 3"))
    d = (-0.34 * math.sin(i), 0.34 * math.cos(i))
    parts.append(arrow(frame.x(d[0]), frame.y(d[1]), frame.x(0) - frame.x(d[0]), frame.y(0) - frame.y(d[1]), "ink-2", 1.4))
    parts.append(text(frame.x(d[0]) - 4, frame.y(d[1]), "D", "end", None, 12))
    parts.append(text(frame.x(0.02), frame.y(0.2), f"{incidence}°", "start", "ink-2", 10))
    parts.append(text(frame.x(0.02), frame.y(-0.2), f"{number(refracted.value, 5)}°", "start", "truth", 10))
    return svg(640, 380, "Huygens's construction of the refracted front", "".join(parts))


# --- N-BK7's index ---------------------------------------------------------------------------


def bk7_curve(low=320, high=1000, step=10):
    """(wavelength in nm, n) by SCHOTT's Sellmeier formula, with each value's range."""
    glass = n_bk7()
    return [(nm, glass(_m(nm * 1e-9))) for nm in range(low, high + 1, step)]


def dispersion():
    """N-BK7's index by Sellmeier's formula against SCHOTT's printed indices, with water's by
    IAPWS beside it on its own scale."""
    curve = bk7_curve()
    frame = Frame(70, 30, 540, 240, (300, 1000), (1.505, 1.550))
    body = [frame.axes(ticks(300, 1000, 100), ticks(1.51, 1.55, 0.01, digits=2),
                       "vacuum wavelength, nm", "n of N-BK7")]
    body.append(line(frame, [(x, q.value) for x, q in curve], "range", 2.0))
    printed = [(float(w), float(n)) for w, n in N_BK7_INDICES if float(w) <= 1000]
    body.append(dots(frame, printed, "truth", 3.2, hollow=True))
    for nm, words in ((486.1, "F"), (587.6, "d"), (656.3, "C")):
        body.append(segment(frame.x(nm), frame.y(1.505), frame.x(nm), frame.y(1.549), "ink-3", 0.8, "2 3"))
        body.append(text(frame.x(nm) + 3, frame.y(1.547), words, "start", "ink-2", 10))
    body.append(key(380, 70, [("range", "Sellmeier's formula, SCHOTT's constants"),
                              ("truth", "the datasheet's printed indices", "dot")]))
    return svg(640, 310, "N-BK7's index falls as the wavelength rises", "".join(body))


# --- Young's two slits -----------------------------------------------------------------------

YOUNG = {"wavelength": "576.58e-9", "separation": "0.2e-3", "width": "10e-6", "distance": 1.0}


def two_slit_pattern(count=361, reach=12.0):
    """(y in mm, I/I0) on a screen 1 m behind two slits 0.2 mm apart and 10 um wide, in Young's
    yellow, by interference.double_slit; and the single slit's envelope."""
    lam, d, a = (decimal(YOUNG[k], METRE) for k in ("wavelength", "separation", "width"))
    rows = []
    for k in range(count):
        y = -reach + 2 * reach * k / (count - 1)
        theta = functions.atan(decimal(str(y * 1e-3), DIMENSIONLESS))
        both = interference.double_slit(d, a, lam, theta)
        one = interference.single_slit(a, lam, theta)
        rows.append((y, both.value, one.value))
    return rows


def two_slits():
    """The fringes and their envelope, beside the two strips of light a ray model gives."""
    rows = two_slit_pattern()
    frame = Frame(70, 30, 540, 220, (-12, 12), (0, 1.08))
    body = [frame.axes(ticks(-12, 12, 4), ticks(0, 1, 0.25, digits=2), "y on the screen, mm", "I / I₀")]
    body.append(line(frame, [(y, b) for y, b, _ in rows], "range", 1.6))
    body.append(line(frame, [(y, e) for y, _, e in rows], "truth", 1.4, "5 4"))
    spacing = 1e3 * float(YOUNG["wavelength"]) / float(YOUNG["separation"])
    body.append(text(frame.x(0.3), frame.y(1.04), f"λL/d = {number(spacing, 5)} mm", "start", "ink-2", 10))
    body.append(key(450, 60, [("range", "two slits"), ("truth", "one slit's envelope", "dash")]))
    return svg(640, 290, "Young's fringes under the single slit's envelope", "".join(body))


# --- Newton's rings --------------------------------------------------------------------------

NEWTON_SPHERE_INCHES = 182.0  # the diameter of the sphere, Obs. 6
NEWTON_DARK_FIVE = 8.0 / 79.0  # inch, the fifth dark ring's semi-diameter between the glasses


def newton_wavelength():
    """Newton's own wavelength: the gap at his fifth dark ring, exactly, is 5 half-waves at the
    rays' 4 degrees, reduced by 10000/10024 to perpendicular rays. Returns (gap, oblique, perp)."""
    radius = INCH * (NEWTON_SPHERE_INCHES / 2.0)
    gap = interference.gap_under_a_lens(radius, INCH * NEWTON_DARK_FIVE)
    oblique = gap * 2.0 / 5.0
    return gap, oblique, oblique * (10000.0 / 10024.0)


def ring_profile(count=401):
    """(r in mm, R) reflected under Newton's lens, by Airy's sum with N-BK7 at n_d chosen for
    his glass, in his perpendicular wavelength."""
    _, _, lam = newton_wavelength()
    n = 1.5168
    r12, r23 = (n - 1.0) / (n + 1.0), (1.0 - n) / (1.0 + n)  # glass to air, air to glass
    radius = INCH * (NEWTON_SPHERE_INCHES / 2.0)
    rows = []
    for k in range(count):
        r = 3.2e-3 * k / (count - 1)
        gap = interference.gap_under_a_lens(radius, _m(r)) if r > 0 else _m(0)
        phase = 2.0 * math.pi * gap.value / lam.value
        rows.append((r * 1e3, layers.airy_intensity(r12, r23, phase)))
    return rows


def rings():
    """The light reflected under Newton's lens against the distance from the contact, with his
    fifth dark ring where he measured it."""
    rows = ring_profile()
    frame = Frame(70, 30, 540, 220, (0, 3.2), (0, 0.16))
    body = [frame.axes(ticks(0, 3.2, 0.4, digits=1), ticks(0, 0.16, 0.04, digits=2),
                       "distance from the contact, mm", "reflected share")]
    body.append(line(frame, rows, "range", 1.6))
    r5 = NEWTON_DARK_FIVE * 25.4
    body.append(segment(frame.x(r5), frame.y(0), frame.x(r5), frame.y(0.155), "truth", 1.4, "4 3"))
    body.append(text(frame.x(r5) - 4, frame.y(0.145), f"Newton's fifth dark ring, 8/79 in = {number(r5, 4)} mm",
                     "end", "truth", 10))
    return svg(640, 290, "The light reflected under Newton's lens", "".join(body))


# --- the shadow of Arago's disc ----------------------------------------------------------------

ARAGO = {"radius": "1e-3", "distance": "1", "wavelength": "589.3e-9"}


def disc_shadow(count=81, reach=2.0):
    """(rho in mm, I/I0, its radius) behind Arago's disc by diffraction.round_obstacle."""
    a, z, lam = (decimal(ARAGO[k], METRE) for k in ("radius", "distance", "wavelength"))
    rows = []
    for k in range(count):
        rho = reach * k / (count - 1)
        q = diffraction.round_obstacle(a, _m(rho * 1e-3), z, lam)
        rows.append((rho, q.value, q.radius))
    return rows


def disc():
    """The intensity across the screen 1 m behind a disc 2 mm across, against the ray model's
    shadow."""
    rows = disc_shadow()
    frame = Frame(70, 30, 540, 220, (0, 2.0), (0, 1.5))
    body = [frame.axes(ticks(0, 2.0, 0.5, digits=1), ticks(0, 1.5, 0.5, digits=1),
                       "distance from the axis, mm", "I / I₀")]
    body.append(line(frame, [(r, v) for r, v, _ in rows], "range", 1.8))
    body.append(line(frame, [(0, 0), (1.0, 0), (1.0, 1.0), (2.0, 1.0)], "truth", 1.4, "5 4"))
    body.append(key(380, 50, [("range", "Fresnel's integral"), ("truth", "the ray model", "dash")]))
    body.append(text(frame.x(0.03), frame.y(rows[0][1]) - 6, f"on the axis {number(rows[0][1], 4)}", "start", "range", 10))
    return svg(640, 290, "Light at the centre of a disc's shadow", "".join(body))


# --- an edge as the wavelength shrinks -----------------------------------------------------------

EDGE_WAVELENGTHS = ("500e-9", "50e-9", "5e-9")


def edge_profiles(count=241):
    """(x in mm, I/I0) beside a straight edge 1 m away for each wavelength, by diffraction.edge."""
    z = _m(1)
    out = []
    for lam in EDGE_WAVELENGTHS:
        rows = []
        for k in range(count):
            x = -1.0 + 3.0 * k / (count - 1)
            rows.append((x, diffraction.edge(_m(x * 1e-3), decimal(lam, METRE), z).value))
        out.append((lam, rows))
    return out


def edge_limit():
    """An edge's shadow in three wavelengths: the fringes shrink as the square root of the
    wavelength toward the ray model's step."""
    frame = Frame(70, 30, 540, 220, (-1, 2), (0, 1.45))
    body = [frame.axes(ticks(-1, 2, 0.5, digits=1), ticks(0, 1.4, 0.2, digits=1),
                       "x from the geometric shadow, mm", "I / I₀")]
    entries = []
    for (lam, rows), ink in zip(edge_profiles(), SERIES):
        body.append(line(frame, rows, ink, 1.4))
        entries.append((ink, f"λ = {number(float(lam) * 1e9, 3)} nm"))
    body.append(line(frame, [(-1, 0), (0, 0), (0, 1), (2, 1)], "truth", 1.2, "5 4"))
    entries.append(("truth", "rays", "dash"))
    body.append(key(470, 160, entries))
    return svg(640, 290, "An edge's shadow sharpens as the wavelength falls", "".join(body))


# --- Cherenkov's cone ----------------------------------------------------------------------------

CHERENKOV = {"n": "2", "beta": "0.8"}


def cherenkov_numbers():
    """The light's angle to the path, acos(1/(n beta)), for the preset's n = 2 and 0.8 c, and
    for water's index at 589.3 nm with Cherenkov's effective speeds 0.869 and 0.847."""
    n, b = (decimal(CHERENKOV[k], DIMENSIONLESS) for k in ("n", "beta"))
    own = functions.degrees(interference.cherenkov_angle(n, b))
    nw = water()(_m(589.3e-9))
    found = [functions.degrees(interference.cherenkov_angle(nw, decimal(x, DIMENSIONLESS)))
             for x in ("0.869", "0.847")]
    return own, nw, found


def cherenkov():
    """Wavelets left by a charge at 0.8 c in a medium where light runs at c/2: their common
    tangent is a cone whose light leaves at the angle acos(1/(n beta)) to the path."""
    own, _, _ = cherenkov_numbers()
    theta = math.radians(own.value)
    n, b = float(CHERENKOV["n"]), float(CHERENKOV["beta"])
    frame = Frame(30, 30, 580, 260, (-0.3, 4.3), (-1.3, 1.3))
    parts = [segment(frame.x(-0.3), frame.y(0), frame.x(4.3), frame.y(0), "ink-3", 1.0, "3 3")]
    tip = 4.0  # the charge after 4 units of time at speed b, in units of c t
    for k in range(5):
        t = float(k)  # the time the charge passed x = b t; its wavelet has run (tip/b - t)/n
        x = b * t
        radius = (tip / b - t) / n
        pts = [(x + radius * math.cos(2 * math.pi * j / 80), radius * math.sin(2 * math.pi * j / 80)) for j in range(81)]
        parts.append(line(frame, pts, "range", 1.1, None, 0.75))
        parts.append(dots(frame, [(x, 0)], "ink-2", 2.2))
    reach = tip / b / n  # the wavelet from x = 0
    for sign in (1, -1):
        foot = (reach * math.cos(theta), sign * reach * math.sin(theta))
        parts.append(line(frame, [(tip, 0.0), foot], "truth", 2.0))
        parts.append(line(frame, [(0.0, 0.0), foot], "ink-2", 1.0, "2 3"))
    parts.append(dots(frame, [(tip, 0)], "truth", 4))
    parts.append(text(frame.x(tip) + 6, frame.y(0) - 6, "charge, 0.8 c", "start", "truth", 10))
    parts.append(text(frame.x(0.05), frame.y(1.15), f"light leaves at {number(own.value, 7)}° to the path", "start", "ink-2", 10))
    return svg(640, 320, "Wavelets left by a charge faster than light in its medium", "".join(parts))


# --- chronology ----------------------------------------------------------------------------------

EVENTS = (
    (1637, "Descartes: the sine law, La Dioptrique"),
    (1657, "Fermat to La Chambre: the shortest way"),
    (1662, "Fermat: least time gives Descartes's ratio"),
    (1690, "Huygens: Traité de la lumière"),
    (1704, "Newton: Opticks, the rings and the fits"),
    (1802, "Young: the Bakerian Lecture of 1801"),
    (1804, "Young: the slip of card, read 1803"),
    (1819, "Fresnel crowned; Arago reports the spot"),
    (1850, "Foucault: light slower in water"),
    (1862, "Foucault: 298 000 km/s in space"),
    (1934, "Cherenkov: light from pure liquids"),
    (1937, "Tamm and Frank: the theory of the cone"),
)


def chronology():
    """The chapter's people and papers on a line of years."""
    frame = Frame(40, 30, 560, 40, (1620, 1950), (0, 1))
    parts = [segment(frame.x(1620), 60, frame.x(1950), 60, "ink-2", 1.4)]
    for year in range(1650, 1951, 50):
        parts.append(segment(frame.x(year), 56, frame.x(year), 64, "ink-2", 1.0))
        parts.append(text(frame.x(year), 80, str(year), "middle", "ink-2", 10))
    for k, (year, words) in enumerate(EVENTS):
        y = 100 + 19 * k
        x = frame.x(year)
        parts.append(segment(x, 62, x, y - 4, "ink-3", 0.7, "2 2"))
        parts.append(f'<circle cx="{x:.1f}" cy="60" r="3" style="fill:var(--range, #1d5fc8)"/>')
        anchor = "end" if year > 1800 else "start"
        parts.append(text(x + (-4 if anchor == "end" else 4), y, f"{year} {words}", anchor, None, 10))
    return svg(640, 340, "The chapter's people and papers in order", "".join(parts))
