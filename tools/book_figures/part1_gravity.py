"""Chapter 10's figures, "Universal gravitation": the constructions of the Principia and the runs of the chapter's
worlds.

A figure that shows a run reads `part1_gravity_runs.json`, which `part1_gravity_runs.py` writes from the worlds in
`worlds/book/`, and computes nothing of the physics. A figure that shows a construction (Newton's polygon of
Proposition 1, the small arc of Proposition 6, the cones of Proposition 70) computes the construction's geometry from
the numbers given in its docstring.

ch10.py names these functions for {{svg:ch10.NAME}}.
"""

import functools
import json
import math
from pathlib import Path

from book_figures.ch0_marks import SERIES, Frame, colour, dots, key, line, segment, svg, text, ticks

RUNS = Path(__file__).with_name("part1_gravity_runs.json")
BLUE, PINK, GREEN, AMBER = SERIES[0], SERIES[1], SERIES[2], SERIES[3]


@functools.lru_cache(maxsize=None)
def runs():
    return json.loads(RUNS.read_text())


def _plane(x0, y0, scale):
    """A pixel map with equal scales: the point (x, y) of a construction to its place on the page."""
    return lambda x, y: (x0 + scale * x, y0 - scale * y)


def _path(points, ink="ink-2", width=1.4, dash=None, fill="none", opacity=None):
    drawn = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    style = f"fill:{fill};stroke:{colour(ink)};stroke-width:{width};stroke-linejoin:round"
    if dash:
        style += f";stroke-dasharray:{dash}"
    if opacity is not None:
        style += f";fill-opacity:{opacity}"
    return f'<polyline points="{drawn}" style="{style}"/>'


def _polygon(points, ink, opacity=0.18):
    drawn = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    return (f'<polygon points="{drawn}" style="fill:{colour(ink)};fill-opacity:{opacity};'
            f'stroke:{colour(ink)};stroke-width:0.8"/>')


def _dot(x, y, r=2.8, ink="ink"):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" style="fill:{colour(ink)};stroke:none"/>'


# --- Proposition 1: the polygon of impulses --------------------------------------------------------------------


def prop1_polygon():
    """Book I, Prop. 1. A body moves from A to B in the first interval; left alone it would reach c in the second,
    with Bc = AB. An impulse toward S at B, of the size an inverse-square pull of strength 0.9 (in the units of the
    drawing, SA = 1) gives in one interval of 0.32, carries it to C instead; cC is parallel to BS. The same at C, D
    and E. The triangles SAB, SBC, SCD, SDE, SEF are equal."""
    k, dt = 0.9, 0.32
    pos = [(1.0, 0.0)]
    vel = (0.0, 1.0)
    pos.append((pos[0][0] + vel[0] * dt, pos[0][1] + vel[1] * dt))
    ghosts = []
    for _ in range(4):
        (x0, y0), (x1, y1) = pos[-2], pos[-1]
        cx, cy = 2 * x1 - x0, 2 * y1 - y0  # where the body would go with no impulse
        r = math.hypot(x1, y1)
        ix, iy = -k * x1 / r ** 3 * dt * dt, -k * y1 / r ** 3 * dt * dt  # the impulse's displacement, toward S
        ghosts.append((cx, cy))
        pos.append((cx + ix, cy + iy))
    to = _plane(160, 330, 230)
    body = []
    sx, sy = to(0, 0)
    names = "ABCDEF"
    inks = [BLUE, PINK, BLUE, PINK, BLUE]
    for i in range(5):
        body.append(_polygon([to(0, 0), to(*pos[i]), to(*pos[i + 1])], inks[i], 0.13))
    body.append(_path([to(*p) for p in pos], "ink", 1.8))
    for i, (gx, gy) in enumerate(ghosts):
        b = pos[i + 1]
        body.append(segment(*to(*b), *to(gx, gy), "ink-3", 1.0, "4 3"))
        body.append(segment(*to(gx, gy), *to(*pos[i + 2]), GREEN, 1.4))
        body.append(_dot(*to(gx, gy), 2.2, "ink-3"))
        lx, ly = to(gx, gy)
        body.append(text(lx + 6, ly + 4, names[i + 2].lower(), "start", "ink-3", 11, italic=True))
    for i, p in enumerate(pos):
        px, py = to(*p)
        body.append(_dot(px, py, 3.0))
        body.append(text(px + (8 if i < 2 else -8), py + (4 if i < 2 else -6), names[i], "start" if i < 2 else "end",
                         "ink", 12))
    body.append(_dot(sx, sy, 3.6))
    body.append(text(sx - 8, sy + 5, "S", "end", "ink", 12))
    for i in range(1, 5):
        body.append(segment(sx, sy, *to(*pos[i]), "ink-3", 0.7, "2 3"))
    areas = [0.5 * abs(pos[i][0] * pos[i + 1][1] - pos[i][1] * pos[i + 1][0]) for i in range(5)]
    body.append(text(430, 60, "areas of the triangles,", "start", "ink-2", 11))
    body.append(text(430, 76, "SA = 1:", "start", "ink-2", 11))
    for i, a in enumerate(areas):
        body.append(text(430, 98 + 17 * i, f"S{names[i]}{names[i + 1]}  {a:.6f}", "start", inks[i], 11))
    return svg(620, 370, "Newton's polygon of Proposition 1: equal triangles in equal times", "".join(body))


# --- Proposition 6: the measure of a central force -------------------------------------------------------------


def prop6_measure():
    """Book I, Props. 6 and 11. An ellipse of semi-axes a = 1.6 and b = 1.0 with its focus S; the body at P, 100
    35 degrees of the eccentric angle from the perihelion, and at Q a short time later (27 degrees on). The tangent at P,
    QR drawn parallel to SP to meet it at R, QT drawn perpendicular to SP. The arc is drawn large so that the lines
    can be seen; Newton's ratios are their last ratios as Q comes to P."""
    a, b = 1.6, 1.0
    c = math.sqrt(a * a - b * b)
    to = _plane(250, 180, 130)
    pt = lambda E: (a * math.cos(E), b * math.sin(E))  # noqa: E731
    body = []
    body.append(_path([to(*pt(math.radians(t))) for t in range(0, 361, 2)], "ink-2", 1.4))
    S = (c, 0.0)
    H = (-c, 0.0)
    P = pt(math.radians(35))
    Q = pt(math.radians(62))
    tx, ty = -a * math.sin(math.radians(35)), b * math.cos(math.radians(35))  # tangent direction at P
    dx, dy = P[0] - S[0], P[1] - S[1]
    # R: on the tangent through P, with Q - R parallel to SP
    det = tx * (-dy) - ty * (-dx)
    u = ((Q[0] - P[0]) * (-dy) - (Q[1] - P[1]) * (-dx)) / det
    R = (P[0] + u * tx, P[1] + u * ty)
    # T: the foot of the perpendicular from Q to the line SP
    s = ((Q[0] - S[0]) * dx + (Q[1] - S[1]) * dy) / (dx * dx + dy * dy)
    T = (S[0] + s * dx, S[1] + s * dy)
    body.append(segment(*to(P[0] - 0.35 * tx, P[1] - 0.35 * ty), *to(P[0] + 0.75 * tx, P[1] + 0.75 * ty),
                        "ink-3", 1.0))
    body.append(segment(*to(*S), *to(*P), "ink", 1.2))
    body.append(segment(*to(*P), *to(*T), "ink-3", 0.9, "4 3"))  # SP produced to T
    body.append(segment(*to(*S), *to(*Q), "ink-3", 0.8, "3 3"))
    body.append(segment(*to(*Q), *to(*R), PINK, 2.0))
    body.append(segment(*to(*Q), *to(*T), BLUE, 2.0))
    body.append(_polygon([to(*S), to(*P), to(*Q)], BLUE, 0.10))
    for name, p, dxp, dyp, anchor in (("S", S, 4, 18, "middle"), ("H", H, 0, 18, "middle"), ("P", P, 8, 4, "start"),
                                      ("Q", Q, -2, 18, "middle"), ("R", R, 0, -9, "middle"), ("T", T, 9, 4, "start")):
        x, y = to(*p)
        body.append(_dot(x, y, 2.8))
        body.append(text(x + dxp, y + dyp, name, anchor, "ink", 12))
    body.append(key(440, 330, [(PINK, "QR, the fall from the tangent"), (BLUE, "QT, the height of triangle SPQ")],
                    step=16, size=10.5))
    return svg(660, 360, "Newton's construction for the measure of a central force", "".join(body))


# --- Proposition 70: the cones inside a shell -------------------------------------------------------------------


def prop70_cones():
    """Book I, Prop. 70. A shell of radius 1 and a point P inside it at 0.45 from the centre. Two narrow cones with
    their apex at P, opposite each other along a line through P at 30 degrees, half-angle 6 degrees, cut the shell in
    the small areas HI and KL. Their distances from P are drawn; the areas are as the squares of the distances, and
    the pulls of the two areas on P, each as its area over the square of its distance, are equal and opposite."""
    to = _plane(250, 190, 150)
    body = [_path([to(math.cos(math.radians(t)), math.sin(math.radians(t))) for t in range(0, 361, 2)], "ink-2", 1.6)]
    P = (-0.45 * math.cos(math.radians(20)), -0.45 * math.sin(math.radians(20)))
    axis = math.radians(30)
    half = math.radians(6)

    def hit(angle):
        ux, uy = math.cos(angle), math.sin(angle)
        pb = P[0] * ux + P[1] * uy
        t = -pb + math.sqrt(pb * pb - (P[0] ** 2 + P[1] ** 2 - 1))
        return (P[0] + t * ux, P[1] + t * uy), t

    ends = []
    for base, ink in ((axis, BLUE), (axis + math.pi, PINK)):
        (h, dh), (i, di) = hit(base - half), hit(base + half)
        body.append(_polygon([to(*P), to(*h), to(*i)], ink, 0.16))
        mid, dm = hit(base)
        ends.append((h, i, mid, dm, ink))
    names = (("H", "I"), ("K", "L"))
    for (h, i, mid, dm, ink), (nh, ni) in zip(ends, names):
        for p, n in ((h, nh), (i, ni)):
            x, y = to(*p)
            ox, oy = 10 * (p[0]), -10 * (p[1])
            body.append(text(x + ox, y + oy + 4, n, "middle", ink, 12))
        mx, my = to(*mid)
        body.append(_dot(mx, my, 2.2, ink))
    px, py = to(*P)
    body.append(_dot(px, py, 3.2))
    body.append(text(px - 4, py + 18, "P", "middle", "ink", 12))
    cx, cy = to(0, 0)
    body.append(_dot(cx, cy, 2.2, "ink-3"))
    d1, d2 = ends[0][3], ends[1][3]
    body.append(text(450, 70, "distances from P:", "start", "ink-2", 11))
    body.append(text(450, 88, f"to HI  {d1:.3f}", "start", BLUE, 11))
    body.append(text(450, 104, f"to KL  {d2:.3f}", "start", PINK, 11))
    body.append(text(450, 126, "areas as the squares:", "start", "ink-2", 11))
    body.append(text(450, 144, f"HI : KL = {d1 ** 2 / d2 ** 2:.3f}", "start", "ink-2", 11))
    body.append(text(450, 166, "pulls, area ÷ distance²:", "start", "ink-2", 11))
    body.append(text(450, 184, "equal and opposite", "start", "ink-2", 11))
    return svg(640, 360, "Newton's cones inside a shell: opposite areas pull equally", "".join(body))


# --- the runs -----------------------------------------------------------------------------------------------------


def moon_month():
    """MOON_MONTH: the Moon's distance and its fall in a minute through a sidereal month, with the mean fall, the
    Earth's pull alone, Newton's 15 1/12 Paris feet and Huygens's fall in a second."""
    m = runs()["MOON_MONTH"]
    s = m["series"]
    t, dist, fall = s["t_days"], s["distance_radii"], s["fall_60s_paris_feet"]
    top = Frame(80, 20, 470, 120, (0, 28), (55, 65))
    bottom = Frame(80, 190, 470, 170, (0, 28), (12, 19))
    body = [top.axes(ticks(0, 28, 4), ticks(56, 64, 2), "", "distance (Earth radii)"),
            bottom.axes(ticks(0, 28, 4), ticks(12, 19, 1), "days from 7 January 1610",
                        "fall in a minute (Paris feet)")]
    body.append(line(top, list(zip(t, dist)), BLUE, 1.6))
    body.append(line(top, [(0, 60), (28, 60)], PINK, 1.2, "5 3"))
    body.append(line(bottom, list(zip(t, fall)), BLUE, 1.6))
    mean = m["mean_fall_60s_paris_feet"]
    body.append(line(bottom, [(0, mean), (m["period_days"], mean)], BLUE, 1.2, "2 3"))
    body.append(line(bottom, [(0, 15 + 1 / 12), (28, 15 + 1 / 12)], PINK, 1.2, "5 3"))
    huygens = (15 * 144 + 12 + 1 + 7 / 9) / 144
    body.append(line(bottom, [(0, huygens), (28, huygens)], GREEN, 1.2, "1 3"))
    body.append(key(300, 122, [(BLUE, "the run"), (PINK, "Newton's 60 radii", "dash")], step=15, size=10.5))
    body.append(key(300, 230, [(BLUE, f"mean over the month, {mean:.3f} ft", "dotted"),
                               (PINK, "Newton's 15 1/12 ft", "dash"),
                               (GREEN, "Huygens's fall in a second, 15.096 ft", "dotted")], step=15, size=10.5))
    return svg(600, 400, "The Moon's distance and its fall in a minute through a month", "".join(body))


def central_orbits():
    """CENTRAL_FORCES: the paths of Kepler, Hooke and Apse, and Apse2's, with the sectors swept in equal times
    shaded on the first two."""
    data = runs()["CENTRAL_FORCES"]["bodies"]
    scale = 1e8
    panels = (("Kepler", 160, "inverse square"), ("Hooke", 450, "as the distance"), ("Apse", 160, "power 2 4/243"))
    body = []
    for name, x0, title in panels[:2]:
        p = data[name]["path"]
        to = _plane(x0, 170, 26)
        pts = [to(x / scale, y / scale) for x, y in zip(p["x"], p["y"])]
        # sectors of equal time: every 1/12 of the first turn, alternate shaded
        times = p["t"]
        near = data[name]["nearest"]
        first_turn = near[1]["t"] - near[0]["t"] if name == "Kepler" else near[2]["t"] - near[0]["t"]
        n = 12
        marks = [min(range(len(times)), key=lambda i, k=k: abs(times[i] - k * first_turn / n)) for k in range(n + 1)]
        for k in range(0, n, 2):
            seg = pts[marks[k]:marks[k + 1] + 1]
            body.append(_polygon([to(0, 0)] + seg, BLUE, 0.16))
        end = marks[-1]
        body.append(_path(pts[:end + 1], "ink", 1.4))
        cx, cy = to(0, 0)
        body.append(_dot(cx, cy, 3.0))
        body.append(text(x0, 330, f"{name}: pull {title}", "middle", "ink-2", 11))
    return svg(620, 350, "Orbits under two central forces, with sectors swept in equal times", "".join(body))


def apse_rosette():
    """CENTRAL_FORCES: Apse over the whole run, the line to each nearest point drawn."""
    data = runs()["CENTRAL_FORCES"]["bodies"]
    scale = 1e8
    body = []
    for name, x0, ink in (("Kepler", 170, "ink-3"), ("Apse", 450, BLUE)):
        p = data[name]["path"]
        to = _plane(x0, 175, 30)
        body.append(_path([to(x / scale, y / scale) for x, y in zip(p["x"], p["y"])], ink, 1.1))
        cx, cy = to(0, 0)
        body.append(_dot(cx, cy, 3.0))
        for near in data[name]["nearest"]:
            a = math.radians(near["angle_deg"])
            r = near["r"] / scale
            body.append(segment(cx, cy, *to(r * math.cos(a), r * math.sin(a)), PINK, 1.2))
        label = "inverse square" if name == "Kepler" else "power 2 4/243"
        body.append(text(x0, 335, f"{name}: pull {label}", "middle", "ink-2", 11))
    return svg(620, 350, "Four turns under the inverse square and under Newton's power for the Moon", "".join(body))
