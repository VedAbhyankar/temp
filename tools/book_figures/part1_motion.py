"""The motion of Chapters 7 and 8, "Collisions and the quantity of motion" and "Circular motion and
the pendulum": the figures drawn from the runs of their worlds and from the constructions of their sources.

The runs are reduced by part1_motion_runs.py into part1_motion_runs.json; a figure that shows a run reads
that file and computes nothing of the physics. A figure that shows a construction (Huygens's boat, his
centre of gravity, his cycloid) computes the construction's geometry from the numbers in the caption.

ch07.py and ch08.py name these functions for {{svg:ch07.NAME}} and {{svg:ch08.NAME}}.
"""

import functools
import json
import math
from pathlib import Path

from book_figures.ch0_marks import SERIES, Frame, arrow, colour, dots, key, line, segment, svg, text, ticks

RUNS = Path(__file__).with_name("part1_motion_runs.json")
BLUE, PINK, GREEN, AMBER = SERIES[0], SERIES[1], SERIES[2], SERIES[3]


@functools.lru_cache(maxsize=None)
def runs():
    return json.loads(RUNS.read_text())


def _square(frame, x, y, ink, size=4.2):
    px, py = frame.x(x), frame.y(y)
    return (
        f'<rect x="{px - size:.1f}" y="{py - size:.1f}" width="{2 * size:.1f}" height="{2 * size:.1f}" '
        f'style="fill:none;stroke:{colour(ink)};stroke-width:1.6"/>'
    )


def _circle(x, y, r, ink="ink-2", fill=None, width=1.4):
    filled = "var(--paper, #fff)" if fill == "paper" else (colour(fill) if fill else "none")
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" style="fill:{filled};stroke:{colour(ink)};stroke-width:{width}"/>'


def _path(points, ink="ink-2", width=1.4, dash=None, fill="none"):
    drawn = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    style = f"fill:{fill};stroke:{colour(ink)};stroke-width:{width};stroke-linejoin:round"
    if dash:
        style += f";stroke-dasharray:{dash}"
    return f'<polyline points="{drawn}" style="{style}"/>'


# --- Chapter 7 ----------------------------------------------------------------------------------------------


def descartes_rules():
    """Descartes's seven rules against the run: velocities before, Descartes's after, the run's after."""
    rules = runs()["DESCARTES_RULES_BY_CONTACT"]["rules"]
    frame = Frame(96, 30, 470, 300, (-7, 7), (7.6, 0.4))
    body = [frame.axes(ticks(-6, 6, 2), [], "velocity (m/s), negative to the left", "")]
    for r in rules:
        y = r["rule"]
        body.append(text(frame.left - 10, frame.y(y) + 4, f"rule {y}", "end", "ink-2", 11))
        body.append(segment(frame.left, frame.y(y), frame.left + frame.width, frame.y(y), "ink-3", 0.5, "2 3"))
        offsets = (-0.17, 0.17)
        for k, (before, desc, ran, ink) in enumerate(
            zip((r["uC"], r["uB"]), r["descartes"], r["run"], (BLUE, PINK))
        ):
            yy = y + offsets[k]
            body.append(dots(frame, [(before, yy)], ink, 3.4, hollow=True))
            body.append(_square(frame, desc, yy, ink))
            body.append(dots(frame, [(ran, yy)], ink, 3.6))
    yk = frame.top + frame.height + 58
    x0 = 40
    body.append(_circle(x0, yk - 4, 3.6, BLUE, BLUE))
    body.append(text(x0 + 10, yk, "C, from the left", ink="ink-2", size=10.5))
    body.append(_circle(x0 + 130, yk - 4, 3.6, PINK, PINK))
    body.append(text(x0 + 140, yk, "B, from the right", ink="ink-2", size=10.5))
    body.append(_circle(x0 + 280, yk - 4, 3.4, "ink-2"))
    body.append(text(x0 + 290, yk, "before", ink="ink-2", size=10.5))
    body.append(
        f'<rect x="{x0 + 350:.1f}" y="{yk - 8.2:.1f}" width="8.4" height="8.4" '
        f'style="fill:none;stroke:{colour("ink-2")};stroke-width:1.6"/>'
    )
    body.append(text(x0 + 364, yk, "Descartes after", ink="ink-2", size=10.5))
    body.append(_circle(x0 + 488, yk - 4, 3.6, "ink-2", "ink-2"))
    body.append(text(x0 + 498, yk, "run after", ink="ink-2", size=10.5))
    return svg(620, 410, "Descartes's seven rules of impact against a run of the bodies", "".join(body))


def wallis_run():
    """Wallis's soft collision: the two velocities through the meeting, and the signed sum."""
    w = runs()["WALLIS_SOFT_BODIES"]
    s = w["series"]
    frame = Frame(70, 26, 460, 210, (0, 0.8), (-0.5, 3.5))
    body = [frame.axes(ticks(0, 0.8, 0.1, digits=1), ticks(0, 3, 1), "time in seconds", "velocity (m/s)")]
    body.append(line(frame, list(zip(s["t"], s["P.x"])), BLUE, 2.0))
    body.append(line(frame, list(zip(s["t"], s["Q.x"])), PINK, 2.0))
    total = [1.0 * p + 2.0 * q for p, q in zip(s["P.x"], s["Q.x"])]
    body.append(line(frame, list(zip(s["t"], total)), "ink-2", 1.4, "5 4"))
    body.append(text(frame.x(0.02), frame.y(3.0) - 6, "P, 1 kg", ink=BLUE, size=10.5))
    body.append(text(frame.x(0.02), frame.y(0.0) - 6, "Q, 2 kg", ink=PINK, size=10.5))
    body.append(text(frame.x(0.55), frame.y(1.0) - 8, "both 1 m/s", ink="ink-2", size=10.5))
    body.append(text(frame.x(0.8), frame.y(3.0) - 6, "sum of mass × velocity, 3 kg m/s", "end", "ink-2", 10.5))
    return svg(560, 290, "Wallis's soft collision run from its laws", "".join(body))


def boat():
    """Huygens's Figure 1 for Proposition I: the boat and the bank, before and after."""
    parts = []
    width, gap = 560, 168

    def scene(y0, title, e_v, f_v, boat_v, after):
        out = [text(20, y0 - 44, title, ink="ink", size=11.5)]
        # water line and bank
        if boat_v is not None:
            hull = [(150, y0 + 38), (170, y0 + 58), (390, y0 + 58), (410, y0 + 38)]
            out.append(_path(hull + [hull[0]], "ink-2", 1.4))
            out.append(arrow(400, y0 + 74, -60, 0, "ink-2", 1.6))
            out.append(text(330, y0 + 90, "boat, speed GE to the left", "end", "ink-2", 10))
        else:
            out.append(segment(120, y0 + 58, 440, y0 + 58, "ink-2", 1.4))
            out.append(text(440, y0 + 74, "bank", "end", "ink-2", 10))
        # threads and hands
        xe, xf, xg = 240, 320, 280
        if after:
            xe, xf = 222, 338
        for x, name, v in ((xe, "E", e_v), (xf, "F", f_v)):
            out.append(segment(x, y0 - 18, x, y0 + 18, "ink-3", 1.0))
            out.append(_circle(x, y0 + 24, 7, "ink", "paper"))
            out.append(text(x, y0 + 50, name, "middle", "ink", 11))
            if v:
                out.append(arrow(x, y0 + 4, 28 * v, 0, PINK if name == "F" else BLUE, 2.0, 6))
        out.append(text(xe, y0 - 22, "A" if boat_v is not None else "C", "middle", "ink-2", 10.5))
        out.append(text(xf, y0 - 22, "B" if boat_v is not None else "D", "middle", "ink-2", 10.5))
        out.append(segment(xg, y0 + 20, xg, y0 + 28, "ink-3", 1.0))
        out.append(text(xg, y0 + 50, "G", "middle", "ink-3", 10))
        return "".join(out)

    parts.append(scene(84, "In the boat: E and F meet at equal speeds", 1, -1, True, False))
    parts.append(scene(84 + gap, "On the bank: F strikes E at rest", 0, -2, None, False))
    parts.append(segment(20, 84 + 2 * gap - 70, width - 20, 84 + 2 * gap - 70, "ink-3", 0.6, "3 3"))
    parts.append(scene(84 + 2 * gap, "After, in the boat: each rebounds with its own speed", -1, 1, True, True))
    parts.append(scene(84 + 3 * gap, "After, on the bank: F at rest, E goes on at FE", -2, 0, None, True))
    return svg(width, 84 + 3 * gap + 100, "Huygens's boat for Proposition I", "".join(parts))


def prop_viii():
    """Proposition VIII for A = 3, B = 1, speeds 1 and 3: the heights, and the centre of gravity's height for
    every rebound that keeps the relative speed."""
    mA, mB, uA, uB = 3.0, 1.0, 1.0, 3.0
    fall = lambda v: v * v / 2  # noqa: E731  height in units of 1/g: h = v²/2g
    hA, hB = fall(uA), fall(uB)
    centre = (mA * hA + mB * hB) / (mA + mB)
    a = 0.75
    b = uA + uB - a
    lA, lB = fall(a), fall(b)
    rise = (mA * lA + mB * lB) / (mA + mB)
    left = Frame(70, 30, 210, 230, (0, 3), (0, 5.6))
    body = [left.axes([], ticks(0, 5, 1), "", "height × g (m²/s²)")]
    for x, h, name, ink in ((0.8, hA, "HA", BLUE), (2.2, hB, "KB", PINK)):
        body.append(segment(left.x(x), left.y(0), left.x(x), left.y(h), ink, 7))
        body.append(text(left.x(x), left.y(h) - 6, name, "middle", ink, 10.5))
    for x, h, name, ink in ((1.05, lA, "AL", BLUE), (2.45, lB, "BM", PINK)):
        body.append(segment(left.x(x), left.y(0), left.x(x), left.y(h), ink, 7, None, 0.45))
        body.append(text(left.x(x) + 2, left.y(h) - 6, name, "start", ink, 10.5))
    body.append(segment(left.x(0.1), left.y(centre), left.x(2.9), left.y(centre), "ink-2", 1.0, "4 3"))
    body.append(text(left.x(0.05), left.y(centre) + 14, "N", "start", "ink", 11))
    body.append(segment(left.x(0.1), left.y(rise), left.x(2.9), left.y(rise), "refuse", 1.0, "4 3"))
    body.append(text(left.x(2.95), left.y(rise) - 3, "O", "start", "refuse", 11))
    right = Frame(370, 30, 200, 230, (0, 2), (1.5, 2.6))
    body.append(right.axes(ticks(0, 2, 0.5, digits=1), ticks(1.5, 2.5, 0.25, digits=2), "A's speed of rebound", "centre's height × g (m²/s²)"))
    pts = []
    for k in range(201):
        aa = 2.0 * k / 200
        bb = uA + uB - aa
        pts.append((aa, (mA * fall(aa) + mB * fall(bb)) / (mA + mB)))
    body.append(line(right, pts, GREEN, 2.0))
    body.append(dots(right, [(uA, centre)], "ink", 3.6))
    body.append(dots(right, [(a, rise)], "refuse", 3.6))
    body.append(text(right.x(uA), right.y(centre) - 10, "N", "middle", "ink", 10.5))
    body.append(text(right.x(a) - 6, right.y(rise) - 8, "O", "end", "refuse", 10.5))
    return svg(620, 310, "Huygens's Proposition VIII: the centre of gravity cannot rise", "".join(body))


def construction():
    """Proposition IX for A = 2 at +3 and B = 1 at −3, drawn on the line of motion one second before."""
    mA, mB, uA, uB = 2.0, 1.0, 3.0, -3.0
    A, B = -3.0, 3.0  # places one second before meeting at D = 0
    D = 0.0
    C = (mA * A + mB * B) / (mA + mB)
    E = 2 * C - D
    frame = Frame(30, 40, 330, 60, (-4, 6), (0, 1))
    y = frame.y(0.5)
    body = [segment(frame.x(-4), y, frame.x(6), y, "ink-3", 1.0)]
    for x, name, ink in ((A, "A", BLUE), (B, "B", PINK), (C, "C", "ink"), (D, "D", "ink"), (E, "E", GREEN)):
        body.append(segment(frame.x(x), y - 6, frame.x(x), y + 6, colour(ink), 1.6))
        body.append(text(frame.x(x), y - 12, name, "middle", ink, 11.5))
    rows = [
        (y + 36, A, D, BLUE, "AD = +3, A's velocity before"),
        (y + 58, B, D, PINK, "BD = −3, B's velocity before"),
        (y + 80, C, D, "ink-2", "CD = +1, the centre's velocity"),
        (y + 112, E, A, BLUE, "EA = −1, A's velocity after"),
        (y + 134, E, B, PINK, "EB = +5, B's velocity after"),
    ]
    for yy, x0, x1, ink, words in rows:
        body.append(arrow(frame.x(x0), yy, frame.x(x1) - frame.x(x0), 0, ink, 2.0, 6))
        body.append(text(frame.x(6) + 24, yy + 4, words, "start", "ink-2", 10.5))
    return svg(620, 250, "Huygens's construction of Proposition IX", "".join(body))


# --- Chapter 8 ----------------------------------------------------------------------------------------------


def _plane(x0, y0, scale):
    """A pixel map with equal scales: the point (x, y) of a construction to its place on the page."""
    return lambda x, y: (x0 + scale * x, y0 - scale * y)


def wheel():
    """De vi centrifuga: the ball leaves B along the tangent; the recessions measured along the radii."""
    r, step = 1.0, math.radians(12)
    to = _plane(150, 225, 170)
    body = []
    ring = [to(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(20, 161)]
    body.append(_path(ring, "ink-2", 1.4))
    ax, ay = to(0, 0)
    body.append(_circle(ax, ay, 2.6, "ink", "ink"))
    body.append(text(ax, ay + 16, "A", "middle", "ink", 11))
    bx, by = to(0, r)
    body.append(segment(ax, ay, bx, by, "ink-3", 0.8, "3 3"))
    names = (("E", "C"), ("F", "D"), ("G", "K"), ("H", "L"))
    end = to(4.4 * step * r, r)
    body.append(segment(bx, by, end[0], end[1], "ink-2", 1.2))
    for k, (arc_name, tangent_name) in enumerate(names, start=1):
        s = k * step * r
        cx, cy = to(s, r)
        d = math.hypot(s, r)
        ex, ey = to(s * r / d, r * r / d)
        body.append(segment(ax, ay, ex, ey, "ink-3", 0.7, "3 3"))
        body.append(segment(ex, ey, cx, cy, PINK, 2.4))
        body.append(_circle(cx, cy, 2.4, BLUE, BLUE))
        body.append(text(cx + 2, cy - 8, tangent_name, "middle", BLUE, 10.5))
        body.append(text(ex - 6, ey + 14, arc_name, "end", "ink-2", 10.5))
    body.append(_circle(bx, by, 3.2, "ink", "ink"))
    body.append(text(bx - 6, by - 8, "B", "end", "ink", 11))
    right = Frame(400, 40, 190, 200, (0.5, 4.5), (0, 20))
    body.append(right.axes([(k, str(k)) for k in range(1, 5)], ticks(0, 20, 4), "interval", "recession ÷ first recession"))
    body.append(line(right, [(x / 20, (x / 20) ** 2) for x in range(10, 91)], "ink-2", 1.2, "4 3"))
    for degrees, ink in ((12, PINK), (2, BLUE)):
        th = math.radians(degrees)
        first = math.hypot(th, 1) - 1
        pts = [(k, (math.hypot(k * th, 1) - 1) / first) for k in range(1, 5)]
        body.append(dots(right, pts, ink, 3.6))
    body.append(key(402, 290, [(PINK, "arcs of 12 degrees, as drawn", "dot"), (BLUE, "arcs of 2 degrees", "dot"),
                               ("ink-2", "1, 4, 9, 16", "dash")], step=16, size=10.5))
    return svg(620, 350, "Huygens's wheel: the recessions from the tangent grow as the squares of the times", "".join(body))


def _elliptic_k(k):
    a, b = 1.0, math.sqrt(1 - k * k)
    for _ in range(40):  # the arithmetic-geometric mean converges quadratically
        a, b = (a + b) / 2, math.sqrt(a * b)
    return math.pi / (2 * a)


def circle_cycloid():
    """Time from release to the lowest point against the swing: the eight runs and the two closed forms."""
    rows = runs()["CYCLOID_AND_CIRCLE"]["rows"]
    length = 0.99369
    frame = Frame(78, 24, 470, 250, (0, 90), (0.49, 0.59))
    body = [frame.axes(ticks(0, 90, 15), ticks(0.49, 0.59, 0.02, digits=2), "swing at release (degrees)",
                       "time to the lowest point, in seconds")]
    g_circle = rows["c05"]["g"]
    g_cycloid = rows["p05"]["g"]
    curve = [(d, _elliptic_k(math.sin(math.radians(d) / 2)) * math.sqrt(length / g_circle)) for d in range(0, 90)]
    body.append(line(frame, curve, PINK, 1.6))
    flat = math.pi / 2 * math.sqrt(length / g_cycloid)
    body.append(line(frame, [(0, flat), (90, flat)], BLUE, 1.6))
    body.append(dots(frame, [(r["release_deg"], r["first_bottom"]) for n, r in rows.items() if n.startswith("c")], PINK, 4))
    body.append(dots(frame, [(r["release_deg"], r["first_bottom"]) for n, r in rows.items() if n.startswith("p")], BLUE, 4))
    body.append(text(frame.x(60), frame.y(0.555), "circle", "end", PINK, 11))
    body.append(text(frame.x(60), frame.y(flat) - 9, "cycloid", "middle", BLUE, 11))
    return svg(580, 320, "Time of descent on the circle and on the cycloid, runs and closed forms", "".join(body))


def cycloid_tangent():
    """Part II of the Horologium: the overturned cycloid, its generating circle on the axis AD, and the
    point B with E and F on its horizontal."""
    a, phi = 1.0, 1.9
    to = _plane(310, 262, 80)
    body = []
    curve = [to(a * (p + math.sin(p)), a * (1 - math.cos(p))) for p in [math.pi * (k / 120 - 1) for k in range(241)]]
    body.append(_path(curve, "ink-2", 1.6))
    arc = [to(a * (p + math.sin(p)), a * (1 - math.cos(p))) for p in [phi * k / 60 for k in range(61)]]
    body.append(_path(arc, PINK, 3.0))
    cx, cy = to(0, a)
    body.append(_circle(cx, cy, 80 * a, BLUE, None, 1.4))
    A, D = to(0, 0), to(0, 2 * a)
    body.append(segment(A[0], A[1], D[0], D[1], "ink-3", 1.0))
    bx, by = a * (phi + math.sin(phi)), a * (1 - math.cos(phi))
    ex, ey = a * math.sin(phi), by
    B, E, F = to(bx, by), to(ex, ey), to(0, by)
    body.append(segment(F[0], F[1], B[0], B[1], "ink-3", 1.0, "4 3"))
    body.append(segment(A[0], A[1], E[0], E[1], BLUE, 2.0))
    ux, uy = math.cos(phi / 2), math.sin(phi / 2)
    t0, t1 = to(bx - 0.9 * ux, by - 0.9 * uy), to(bx + 0.7 * ux, by + 0.7 * uy)
    body.append(segment(t0[0], t0[1], t1[0], t1[1], GREEN, 2.0))
    for (x, y), name, dx, dy, ink in ((A, "A", 0, 16, "ink"), (D, "D", 0, -8, "ink"), (B, "B", 10, 4, "ink"),
                                      (E, "E", 8, -6, BLUE), (F, "F", -8, 4, "ink")):
        body.append(_circle(x, y, 2.6, ink, ink))
        body.append(text(x + dx, y + dy, name, "start" if dx > 0 else ("end" if dx < 0 else "middle"), ink, 11))
    body.append(text(20, 30, "tangent at B", "start", GREEN, 10.5))
    body.append(text(20, 46, "chord AE, parallel to it", "start", BLUE, 10.5))
    body.append(text(20, 62, "arc AB = 2 AE", "start", PINK, 10.5))
    return svg(620, 290, "The overturned cycloid, its generating circle on the axis, the tangent parallel to the chord", "".join(body))


def cheeks():
    """Part III of the Horologium: the thread of length 4a between two half cycloids, five positions."""
    a = 1.0
    to = _plane(250, 30, 62)
    body = []
    for side in (-1, 1):
        cheek = [to(a * (p - math.sin(p)), -a * (1 - math.cos(p))) for p in [side * math.pi * k / 80 for k in range(81)]]
        body.append(_path(cheek, BLUE, 2.6))
    path = [to(a * (p + math.sin(p)), -4 * a + a * (1 - math.cos(p))) for p in [math.pi * (k / 80 - 1) for k in range(161)]]
    body.append(_path(path, PINK, 1.8))
    for phi in (-2.4, -1.2, 0.0, 1.2, 2.4):
        wrapped = [to(a * (p - math.sin(p)), -a * (1 - math.cos(p))) for p in [phi * k / 40 for k in range(41)]]
        px, py = a * (phi + math.sin(phi)), -4 * a + a * (1 - math.cos(phi))
        thread = wrapped + [to(px, py)]
        body.append(_path(thread, "ink", 1.1))
        x, y = to(px, py)
        body.append(_circle(x, y, 5, "ink", "paper"))
    sx, sy = to(0, 0)
    body.append(_circle(sx, sy, 3, "ink", "ink"))
    body.append(text(sx + 8, sy + 2, "S", "start", "ink", 11))
    vx, vy = to(0, -4 * a)
    body.append(text(vx + 10, vy + 20, "the bob's path, a cycloid, its vertex 4a below S", "middle", PINK, 10.5))
    body.append(text(to(-math.pi, -1)[0], to(0, -1.2)[1], "cheek", "start", BLUE, 10.5))
    body.append(text(to(math.pi, -1)[0], to(0, -1.2)[1], "cheek", "end", BLUE, 10.5))
    return svg(500, 320, "Huygens's cheeks: a thread unwinding from a half cycloid carries its bob on a cycloid", "".join(body))


def richer():
    """Paris less Cayenne, in lines: Richer, the two runs, normal gravity."""
    data = runs()["RICHER"]
    sigma = data["RICHER"]["least_count_lines"] / math.sqrt(12)
    rows = [
        ("Richer, 1672–73", data["RICHER"]["lines"], "ink"),
        ("run, round turning Earth", data["SPHERE"]["lines"], AMBER),
        ("run, flattened turning Earth", data["OBLATE"]["lines"], BLUE),
        ("normal gravity of 1980", data["SOMIGLIANA"]["lines"], GREEN),
    ]
    frame = Frame(200, 34, 370, 160, (0.6, 1.6), (4.6, 0.4))
    body = [frame.axes(ticks(0.6, 1.6, 0.2, digits=1), [], "Paris less Cayenne (Paris lines)", "")]
    lines = data["RICHER"]["lines"]
    body.append(f'<rect x="{frame.x(lines - 3 * sigma):.1f}" y="{frame.top:.1f}" width="{frame.x(lines + 3 * sigma) - frame.x(lines - 3 * sigma):.1f}" height="{frame.height:.1f}" style="fill:{colour("ink-3")};fill-opacity:0.10"/>')
    for k, (name, value, ink) in enumerate(rows, start=1):
        body.append(text(frame.left - 10, frame.y(k) + 4, name, "end", "ink-2", 10.5))
        if k == 1:
            y = frame.y(k)
            body.append(segment(frame.x(lines - sigma), y, frame.x(lines + sigma), y, ink, 1.8))
        body.append(dots(frame, [(value, k)], ink, 4.2))
        body.append(text(frame.x(value) + 8, frame.y(k) - 7, f"{value:.2f}", "start", ink, 10))
    body.append(text(frame.x(lines), frame.top - 8, "shaded: Richer ± 3 standard uncertainties", "middle", "ink-3", 10))
    return svg(600, 250, "Richer's shortening of the seconds pendulum against two runs and normal gravity", "".join(body))
