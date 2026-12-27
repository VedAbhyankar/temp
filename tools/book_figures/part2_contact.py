"""Contact, impact and friction, Chapter 15: the figures drawn from the runs of its worlds and from geometry.

The runs are reduced by part2_contact_runs.py into part2_contact_runs.json; a figure that shows a run reads that
file and computes nothing of the physics. Coulomb's apparatus is drawn to the dimensions his memoir gives; his oak's
starts are his printed forces divided by his printed loads. The separating axis and Painlevé's region are geometry,
computed from the numbers in their captions.

ch15.py names these functions for {{svg:ch15.NAME}}.
"""

import functools
import json
import math
from pathlib import Path

from book_figures.ch0_marks import SERIES, Frame, arrow, bar, colour, dots, key, line, number, segment, svg, text, ticks

RUNS = Path(__file__).with_name("part2_contact_runs.json")
BLUE, PINK, GREEN, AMBER = SERIES[0], SERIES[1], SERIES[2], SERIES[3]
PIED = 0.3248394  # m
POUCE = PIED / 12


@functools.lru_cache(maxsize=None)
def runs():
    return json.loads(RUNS.read_text())


def _poly(points, ink="ink-2", width=1.4, fill="none", dash=None):
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    style = f"fill:{fill};stroke:{colour(ink)};stroke-width:{width}"
    if dash:
        style += f";stroke-dasharray:{dash}"
    return f'<polygon points="{pts}" style="{style}"/>'


def _circle(cx, cy, r, ink="ink-2", width=1.4, dash=None):
    style = f"fill:none;stroke:{colour(ink)};stroke-width:{width}"
    if dash:
        style += f";stroke-dasharray:{dash}"
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" style="{style}"/>'


# --- 15.1: the plane that tilts, Coulomb's apparatus, his oak, the sled ------------------------------------------


def tilting_plane():
    """Left: the bed at the slip angle with the block, its weight and the cone of the forces friction allows.
    Right: the block's distance slid down the bed against the bed's tilt, from the run."""
    d = runs()["COULOMB_TILTING_PLANE"]
    mu = d["mu"]
    phi = math.atan(mu)
    theta = math.radians(d["slip_tilt_closed_deg"])
    body = []
    # Left panel: the geometry at the slip.
    ox, oy, L = 40, 250, 250
    ex, ey = ox + L * math.cos(theta), oy - L * math.sin(theta)
    body.append(segment(ox, oy, ex, ey, "ink-1", 2.0))
    body.append(segment(ox, oy, ox + L + 10, oy, "ink-3", 1.0))
    # The block, a square 34 px on the bed, its centre at 0.62 of the bed.
    s = 34
    cx, cy = ox + 0.62 * L * math.cos(theta), oy - 0.62 * L * math.sin(theta)
    tx, ty = math.cos(theta), -math.sin(theta)  # along the bed, up, in screen axes
    nx, ny = -math.sin(theta), -math.cos(theta)  # out of the bed, in screen axes
    corners = [(cx - s / 2 * tx, cy - s / 2 * ty), (cx + s / 2 * tx, cy + s / 2 * ty),
               (cx + s / 2 * tx + s * nx, cy + s / 2 * ty + s * ny), (cx - s / 2 * tx + s * nx, cy - s / 2 * ty + s * ny)]
    body.append(_poly(corners, "ink-1", 1.4))
    # The cone of friction at the contact point, half-angle phi about the normal.
    R = 95
    for sgn in (1, -1):
        a = sgn * phi
        dx = nx * math.cos(a) - tx * math.sin(a)
        dy = ny * math.cos(a) - ty * math.sin(a)
        body.append(segment(cx, cy, cx + R * dx, cy + R * dy, PINK, 1.2, "5 3"))
    # The force the block needs, straight up, of the weight's size.
    body.append(arrow(cx, cy, 0, -80, BLUE, 2.0))
    body.append(text(cx + 6, cy - 84, "the push the block needs", "start", BLUE, 11))
    gx, gy = cx + s / 2 * nx, cy + s / 2 * ny
    body.append(arrow(gx, gy, 0, 80, "ink-1", 1.6))
    body.append(text(gx + 6, gy + 78, "weight", "start", "ink-1", 11))
    body.append(text(cx + R * (nx * math.cos(phi) - tx * math.sin(phi)) - 4,
                     cy + R * (ny * math.cos(phi) - ty * math.sin(phi)) - 6, "cone, tan φ = μ", "end", PINK, 11))
    # The tilt marked.
    arc = []
    for k in range(21):
        a = theta * k / 20
        arc.append(f"{ox + 70 * math.cos(a):.1f},{oy - 70 * math.sin(a):.1f}")
    body.append(f'<polyline points="{" ".join(arc)}" style="fill:none;stroke:{colour("ink-3")};stroke-width:1"/>')
    body.append(text(ox + 76, oy - 10, f"θ = {math.degrees(theta):.2f}°", "start", "ink-2", 11))
    # Right panel: the run.
    frame = Frame(400, 30, 250, 220, (20, 23.5), (-0.2, 5.6))
    body.append(frame.axes(ticks(20, 23, 1), ticks(0, 5, 1), "tilt of the bed, in degrees",
                           "slid down the bed, in centimetres"))
    pts = [(a, 100 * (1 - u)) for a, u in zip(d["tilt_deg"], d["up"]) if a <= 23.5]
    after = [(20 + 0.1 * t, 100 * (1 - u)) for t, u in zip(d["after_t"], d["after_up"]) if 20 + 0.1 * t <= 23.5]
    body.append(line(frame, sorted(pts + after), BLUE, 2.0))
    body.append(segment(frame.x(math.degrees(phi)), frame.y(-0.2), frame.x(math.degrees(phi)), frame.y(5.6),
                        PINK, 1.2, "5 3"))
    body.append(text(frame.x(math.degrees(phi)) - 5, frame.y(5.0), "atan(1/2.34)", "end", PINK, 11))
    return svg(680, 290, "A block of oak on a bed of oak whose tilt rises: the cone of friction at the slip, and the "
               "block's slide against the tilt, from the run", "".join(body))  # fmt: skip


def coulomb_apparatus():
    """Coulomb's apparatus at Rochefort in elevation, to the dimensions his first chapter gives: the fixed bed of oak
    8 pieds long and 3 pouces thick, the sled whose face of contact is 1 pied 4 pouces wide and 2 1/4 pieds long
    (3 square pieds), the pulley of guaiac 1 pied across, the cord and the hanging weight. One pied to 66 px."""
    k = 66.0  # px per pied
    x0, ybed = 20, 95
    body = []
    bed_len, bed_th = 8 * k, 3 / 12 * k
    body.append(_poly([(x0, ybed), (x0 + bed_len, ybed), (x0 + bed_len, ybed + bed_th), (x0, ybed + bed_th)], "ink-1"))
    body.append(text(x0 + bed_len / 2, ybed + bed_th + 15, "fixed bed of oak: 8 pieds long, 16 pouces wide, 3 pouces "
                     "thick (2.599 m, 0.433 m, 0.081 m)", "middle", "ink-2", 11))
    # The sled: the contact 2 1/4 pieds along the bed; its height is not given, drawn 4 pouces and dashed on top.
    sx, sl, sh = x0 + 1.0 * k, 2.25 * k, 4 / 12 * k
    body.append(segment(sx, ybed, sx + sl, ybed, "ink-1", 2.4))
    body.append(segment(sx, ybed, sx, ybed - sh, "ink-1", 1.4))
    body.append(segment(sx + sl, ybed, sx + sl, ybed - sh, "ink-1", 1.4))
    body.append(segment(sx, ybed - sh, sx + sl, ybed - sh, "ink-1", 1.0, "4 3"))
    body.append(text(sx + sl / 2, ybed - sh - 30, "sled: face of contact 2¼ pieds", "middle", "ink-2", 11))
    body.append(text(sx + sl / 2, ybed - sh - 16, "by 1 pied 4 pouces, 3 square pieds", "middle", "ink-2", 11))
    # The pulley at the end of the bed, its top level with the cord.
    r = 0.5 * k
    px, py = x0 + bed_len + r + 6, ybed - sh / 2 + r
    body.append(_circle(px, py, r, "ink-1", 1.4))
    body.append(text(px - r - 6, py + r + 16, "pulley of guaiac,", "end", "ink-2", 11))
    body.append(text(px - r - 6, py + r + 30, "1 pied across (0.325 m)", "end", "ink-2", 11))
    # The cord from the sled to the top of the pulley, then down to the weight.
    cy = ybed - sh / 2
    body.append(segment(sx + sl, cy, px, cy - 0 + (py - r - cy), "ink-2", 1.2))
    wx, wy = px + r, py + 70
    body.append(segment(wx, py, wx, wy, "ink-2", 1.2))
    body.append(_poly([(wx - 12, wy), (wx + 12, wy), (wx + 12, wy + 26), (wx - 12, wy + 26)], "ink-1"))
    body.append(text(wx - 18, wy + 18, "weight P", "end", "ink-2", 11))
    body.append(arrow(sx + sl + 30, cy - 14, 40, 0, BLUE, 1.8))
    body.append(text(sx + sl + 34, cy - 20, "motion", "start", BLUE, 11))
    # A scale bar of one pied.
    body.append(segment(x0, 200, x0 + k, 200, "ink-1", 1.6))
    body.append(segment(x0, 195, x0, 205, "ink-1", 1.2))
    body.append(segment(x0 + k, 195, x0 + k, 205, "ink-1", 1.2))
    body.append(text(x0 + k + 6, 204, "1 pied = 12 pouces = 0.3248 m", "start", "ink-2", 11))
    body.append(text(sx + sl / 2, ybed - sh / 2 + 4, "height not given", "middle", "ink-3", 10))
    return svg(680, 225, "Coulomb's apparatus for friction, redrawn in elevation from the dimensions of his memoir",
               "".join(body))


COULOMB_STARTS = (  # (load, start, rests in seconds): art. 9, his printed livres
    (2474, 586, (0.5,)),
    (2474, 1106, (2.0,)),
    (2474, 1116, (60.0, 7200.0)),
    (874, 406, (60.0, 3600.0)),
    (74, 30, (60.0, 600.0)),
)
COULOMB_KINETIC = (0.108, 0.006 / math.sqrt(3))  # art. 44: a little more than 1/9, and 9 1/2 to 1


def coulomb_starts():
    """[(load, start, mu, sigma, rests)] from Coulomb's forces, each force uncertain by its last printed livre."""
    out = []
    for n, f, rests in COULOMB_STARTS:
        mu = f / n
        out.append((n, f, mu, mu * math.hypot(1 / f, 1 / n), rests))
    return out


def coulomb_repose():
    """The ratio of the starting pull to the pressure for Coulomb's sleds of oak on oak, dry, against the time of
    rest on a logarithmic axis, with his sliding ratio as a band."""
    frame = Frame(80, 24, 540, 230, (0.2, 2.0e4), (0.0, 0.55), xlog=True)
    xt = [(0.5, "½ s"), (2, "2 s"), (60, "1 min"), (600, "10 min"), (3600, "1 h"), (7200, "2 h")]
    body = [frame.axes(xt, ticks(0, 0.5, 0.1, digits=1), "time of rest before the pull",
                       "starting pull ÷ pressure")]
    mk, sk = COULOMB_KINETIC
    body.append(f'<rect x="{frame.x(0.2):.1f}" y="{frame.y(mk + sk):.1f}" width="{frame.x(2e4) - frame.x(0.2):.1f}" '
                f'height="{frame.y(mk - sk) - frame.y(mk + sk):.1f}" style="fill:{colour(PINK)};opacity:0.18"/>')
    body.append(line(frame, [(0.2, mk), (2e4, mk)], PINK, 1.2, "5 3"))
    body.append(text(frame.x(1.5e4), frame.y(mk) - 7, "sliding, 1/9.5 to 1/9", "end", PINK, 11))
    inks = {2474: BLUE, 874: GREEN, 74: AMBER}
    for n, f, mu, s, rests in coulomb_starts():
        for t in rests:
            body.append(bar(frame, t, mu - s, mu + s, inks[n]))
            body.append(dots(frame, [(t, mu)], inks[n], 3.6))
    body.append(key(330, 160, [(BLUE, "2474 livres", "dot"), (GREEN, "874 livres", "dot"), (AMBER, "74 livres", "dot")]))
    return svg(680, 300, "Coulomb's oak on oak: the starting friction against the time of rest", "".join(body))


def sled_run():
    """The sled's distance along the bed against the time, from the run, with the two feet and four feet marked and
    the closed form of a uniformly accelerated motion as rings."""
    d = runs()["COULOMB_SLED"]
    foot = d["foot"]
    frame = Frame(80, 24, 540, 230, (0, 3.3), (0, 4.4))
    body = [frame.axes(ticks(0, 3, 0.5, digits=1), ticks(0, 4, 1), "time, in seconds", "distance along the bed, in pieds")]
    body.append(line(frame, [(t, x / foot) for t, x in zip(d["t"], d["x"]) if t <= 3.3], BLUE, 2.0))
    a = d["acceleration_closed"]
    body.append(dots(frame, [(t, 0.5 * a * t * t / foot) for t in [0.15 * k for k in range(1, 22)]], PINK, 2.8,
                     hollow=True))
    for t, level in ((d["t_two_feet"], 2), (d["t_four_feet"], 4)):
        body.append(segment(frame.x(0), frame.y(level), frame.x(t), frame.y(level), "ink-3", 1.0, "3 3"))
        body.append(segment(frame.x(t), frame.y(0), frame.x(t), frame.y(level), "ink-3", 1.0, "3 3"))
        body.append(text(frame.x(t) + 4, frame.y(0.15), f"{t:.3f} s", "start", "ink-2", 11))
    body.append(key(110, 50, [(BLUE, "the run"), (PINK, "½ a t², a = 0.2766 m/s²", "dot")]))
    return svg(680, 300, "Coulomb's sled pulled by a constant weight: distance against time", "".join(body))


# --- 15.2: the bouncing ball ---------------------------------------------------------------------------------


def bounce():
    """The height of the glass ball's lowest point against the time, from the run, with the tops that a constant
    ratio of parting to meeting, 15/16, predicts from the first fall as rings."""
    d = runs()["GLASS_BALL_BOUNCES"]
    frame = Frame(80, 24, 540, 230, (0, 3.5), (-0.02, 0.52))
    body = [frame.axes(ticks(0, 3.5, 0.5, digits=1), ticks(0, 0.5, 0.1, digits=1), "time, in seconds",
                       "height of the ball's lowest point, in metres")]
    body.append(line(frame, list(zip(d["t"], d["h"])), BLUE, 1.6))
    e2 = d["e_squared"]
    pred = [(top["t"], 0.5 * e2 ** (k + 1)) for k, top in enumerate(d["tops"])]
    body.append(dots(frame, pred, PINK, 3.6, hollow=True))
    for k, top in enumerate(d["tops"][:4]):
        body.append(text(frame.x(top["t"]), frame.y(top["h"]) - 9, f"{top['h']:.4f}", "middle", "ink-2", 10))
    body.append(key(440, 40, [(BLUE, "the run"), (PINK, "0.5 m × (15/16)²ⁿ", "dot")]))
    return svg(680, 300, "A glass ball bouncing on a glass floor: height against time", "".join(body))


# --- 15.3: the ladder -----------------------------------------------------------------------------------------


def ladder():
    """Left: the ladder every 0.08 s from the run, the top on the wall until it leaves. Right: the height of the top
    and its distance from the wall against the time, with two thirds of the starting height marked."""
    d = runs()["LADDER_LEAVES_THE_WALL"]
    body = []
    k = 85.0
    ox, oy = 60, 275
    body.append(segment(ox, oy, ox + 290, oy, "ink-1", 1.6))
    body.append(segment(ox, oy, ox, oy - 250, "ink-1", 1.6))
    t = d["t"]
    shown = []
    for target in [0.08 * j for j in range(12)]:
        i = min(range(len(t)), key=lambda n: abs(t[n] - target))
        if t[i] > 0.86:
            break
        shown.append(i)
    for n, i in enumerate(shown):
        x, y, a = d["x"][i], d["y"][i], d["tilt"][i]
        fx, fy = x + 1.5 * math.cos(a), y - 1.5 * math.sin(a)
        hx, hy = x - 1.5 * math.cos(a), y + 1.5 * math.sin(a)
        ink = BLUE if t[i] < d["leave_time"] else PINK
        body.append(segment(ox + k * fx, oy - k * fy, ox + k * hx, oy - k * hy, ink, 1.4))
    hl = d["closed_height"]
    body.append(segment(ox - 4, oy - k * hl, ox + 40, oy - k * hl, "ink-3", 1.0, "3 3"))
    body.append(text(ox - 8, oy - k * hl + 4, "⅔", "end", "ink-3", 11))
    frame = Frame(420, 30, 230, 220, (0, 0.9), (-4, 42))
    body.append(frame.axes(ticks(0, 0.8, 0.2, digits=1), ticks(0, 40, 10), "time, in seconds",
                           "the wall's push, in newtons"))
    body.append(line(frame, [(tt, f) for tt, f in zip(d["push_t"], d["push_on"]) if tt <= 0.88], BLUE, 1.8))
    tz = d["push_zero_time"]
    body.append(dots(frame, [(tz, 0.0)], PINK, 3.6))
    body.append(text(frame.x(tz) - 6, frame.y(0) - 10, f"{tz:.4f} s", "end", PINK, 11))
    return svg(680, 300, "A ladder sliding down a smooth wall: its positions, and the wall's push against the time", "".join(body))  # fmt: skip


# --- 15.4: where two shapes touch ------------------------------------------------------------------------------


SQUARE = [(0.0, 0.0), (2.0, 0.0), (2.0, 2.0), (0.0, 2.0)]
TRIANGLE = [(2.9, 1.2), (5.0, 0.4), (4.4, 3.0)]


def _edges_normals(poly):
    out = []
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % len(poly)]
        ex, ey = x2 - x1, y2 - y1
        n = math.hypot(ex, ey)
        out.append((ey / n, -ex / n))
    return out


def separations(a=SQUARE, b=TRIANGLE):
    """For each edge normal of either polygon, the gap between their projections on it (negative: they overlap)."""
    rows, seen = [], []
    for n in _edges_normals(a) + _edges_normals(b):
        if n[0] < -1e-12 or (abs(n[0]) <= 1e-12 and n[1] < 0):
            n = (-n[0], -n[1])
        n = (n[0] + 0.0 if abs(n[0]) > 1e-12 else 0.0, n[1] + 0.0 if abs(n[1]) > 1e-12 else 0.0)
        if any(abs(n[0] - m[0]) + abs(n[1] - m[1]) < 1e-9 for m in seen):
            continue
        seen.append(n)
        pa = [x * n[0] + y * n[1] for x, y in a]
        pb = [x * n[0] + y * n[1] for x, y in b]
        gap = max(min(pb) - max(pa), min(pa) - max(pb))
        rows.append((n, gap, (min(pa), max(pa)), (min(pb), max(pb))))
    return rows


def separating_axis():
    """A square and a triangle that do not touch, the gap of their projections along each edge normal, and the axis
    with the largest gap drawn with the two shadows on it."""
    rows = separations()
    best = max(rows, key=lambda r: r[1])
    k, ox, oy = 52.0, 70, 200
    body = []
    to = lambda p: (ox + k * p[0], oy - k * p[1])  # noqa: E731
    body.append(_poly([to(p) for p in SQUARE], BLUE, 1.6))
    body.append(_poly([to(p) for p in TRIANGLE], GREEN, 1.6))
    n, gap, (a0, a1), (b0, b1) = best
    # The axis through the origin along n, drawn offset below the shapes, with the two shadows.
    shift = (-n[1] * 1.3, n[0] * 1.3) if n[0] * 1.3 > 0 else (n[1] * 1.3, -n[0] * 1.3)
    base = (shift[0] - 1.6 * n[0], shift[1] - 1.6 * n[1])
    end = (base[0] + 8.2 * n[0], base[1] + 8.2 * n[1])
    off = -1.0
    o = (-n[1] * off, n[0] * off)
    p0, p1 = (o[0] + -0.6 * n[0], o[1] + -0.6 * n[1]), (o[0] + 6.4 * n[0], o[1] + 6.4 * n[1])
    body.append(segment(*to(p0), *to(p1), "ink-3", 1.0))
    for (s0, s1), ink in (((a0, a1), BLUE), ((b0, b1), GREEN)):
        q0 = (o[0] + s0 * n[0], o[1] + s0 * n[1])
        q1 = (o[0] + s1 * n[0], o[1] + s1 * n[1])
        body.append(segment(*to(q0), *to(q1), ink, 4.0))
    gx = (o[0] + (a1 + b0) / 2 * n[0], o[1] + (a1 + b0) / 2 * n[1])
    X, Y = to(gx)
    body.append(text(X, Y + 18, f"gap {gap:.2f}", "middle", "ink-1", 11))
    # The table of gaps.
    tx = 440
    body.append(text(tx, 40, "axis (an edge's normal)       gap", "start", "ink-1", 11))
    for i, (nn, g, _a, _b) in enumerate(rows):
        who = "square" if i < 2 else "triangle"
        body.append(text(tx, 62 + 17 * i, f"{who}, ({nn[0]:.3f}, {nn[1]:.3f})", "start", "ink-1" if g > 0 else "ink-3", 11))
        body.append(text(tx + 230, 62 + 17 * i, f"{g:+.3f}", "end", "ink-1" if g > 0 else "ink-3", 11))
    _ = base, end
    return svg(700, 300, "The separating axis between a square and a triangle", "".join(body))


def painleve_mu(theta):
    """The least μ at which a uniform rod sliding on one end, away from its centre, has no solution or two: μ with
    1 + 3 cos²θ − 3 μ sin θ cos θ = 0."""
    s, c = math.sin(theta), math.cos(theta)
    return (1 + 3 * c * c) / (3 * s * c)


def painleve():
    """The region of the angle and the coefficient of friction where a uniform rod sliding on its end, away from its
    centre, has a normal acceleration that falls as the push grows: below the curve the rod has one motion; above it,
    none or two."""
    frame = Frame(80, 24, 540, 230, (0, 90), (0, 4))
    body = [frame.axes(ticks(0, 90, 15), ticks(0, 4, 1), "angle of the rod with the floor, θ, in degrees",
                       "coefficient of friction μ")]
    pts = [(deg, painleve_mu(math.radians(deg))) for deg in [5 + 0.25 * k for k in range(340)]
           if painleve_mu(math.radians(deg)) <= 4]
    top = [(x, 4.0) for x, _ in pts[::-1]]
    poly = [(frame.x(x), frame.y(y)) for x, y in pts + top]
    body.append(_poly(poly, PINK, 0.0, fill=colour(PINK)).replace("stroke-width:0.0", "stroke-width:0;opacity:0.18"))
    body.append(line(frame, pts, PINK, 2.0))
    best = math.degrees(math.atan(2.0))
    body.append(dots(frame, [(best, 4 / 3)], "ink-1", 3.6))
    body.append(text(frame.x(best) + 8, frame.y(4 / 3) + 16, f"μ = 4/3 at θ = {best:.2f}°", "start", "ink-1", 11))
    body.append(text(frame.x(62), frame.y(3.3), "no motion, or two", "middle", "ink-1", 11))
    body.append(text(frame.x(30), frame.y(0.6), "one motion", "middle", "ink-2", 11))
    return svg(680, 300, "Painlevé's region for a uniform rod sliding on one end", "".join(body))


# --- 15.4: Hertz's impact -------------------------------------------------------------------------------------


def hertz():
    """Left: the force between the balls against the time, each scaled by its greatest value and its time of contact,
    for the three speeds, from the run, with Hertz's shape. Right: the time of contact against the speed on logarithmic
    axes: the runs, the closed form, and Hertz's rule for steel."""
    d = runs()["HERTZ_STEEL_BALLS"]
    left = Frame(70, 30, 240, 220, (0, 1.02), (0, 1.08))
    body = [left.axes(ticks(0, 1, 0.25, digits=2), ticks(0, 1, 0.25, digits=2), "time ÷ time of contact",
                      "force ÷ greatest force")]
    inks = {"slow": BLUE, "mid": GREEN, "fast": AMBER}
    for name, p in d["pairs"].items():
        T, F = p["contact_run"], max(p["curve_force"])
        pts = [(t / T, f / F) for t, f in zip(p["curve_t"], p["curve_force"]) if 0 <= t <= T]
        body.append(line(left, pts, inks[name], 1.6))
    right = Frame(420, 30, 230, 220, (0.005, 2.0), (1.0e-4, 5.0e-4), xlog=True, ylog=True)
    xt = [(0.01, "0.01"), (0.1, "0.1"), (1, "1")]
    yt = [(1e-4, "100"), (2e-4, "200"), (3e-4, "300"), (4e-4, "400"), (5e-4, "500")]
    body.append(right.axes(xt, yt, "speed of approach, m/s", "time of contact, μs"))
    vs = [0.005 * 10 ** (k / 40) for k in range(105)]
    p0 = d["pairs"]["slow"]["closed"]
    c = p0["time"] * 0.01**0.2
    body.append(line(right, [(v, c * v**-0.2) for v in vs], PINK, 1.4))
    hertz_c = p0["time_hertz_rule"] * 0.01**0.2
    body.append(line(right, [(v, hertz_c * v**-0.2) for v in vs], "ink-3", 1.0, "4 3"))
    for name, p in d["pairs"].items():
        body.append(dots(right, [(p["speed"], p["contact_run"])], inks[name], 4.0))
    body.append(text(right.x(0.3), right.y(2.2e-4), "closed form", "start", PINK, 10))
    body.append(text(right.x(0.3), right.y(1.38e-4), "Hertz's rule", "end", "ink-3", 10))
    body.append(dots(right, [(0.01, 3.8e-4)], "ink-1", 4.4, hollow=True))
    body.append(text(right.x(0.01) + 8, right.y(3.8e-4) + 16, "Hertz's 0.00038 s", "start", "ink-1", 10))
    body.append(key(560, 60, [(BLUE, "0.01 m/s", "dot"), (GREEN, "0.1 m/s", "dot"), (AMBER, "1 m/s", "dot")], 15, 10))
    return svg(680, 320, "Hertz's impact of two steel balls: the force through the contact, and the time of contact "
               "against the speed", "".join(body))  # fmt: skip
