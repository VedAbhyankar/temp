"""The figures of Chapter 9, "Newton's laws": two of the lemmas of first and last ratios, drawn from their
geometry, and the runs of the chapter's worlds (the pendulums of Book III, the collisions of the Scholium to the
laws, the pucks on a turntable), read from part1_newton_runs.json, which part1_newton_runs.py writes.

A figure that shows a run computes nothing of the physics; a figure that shows a lemma computes the lemma's
geometry from the numbers in its caption. ch09.py names these functions for {{svg:ch09.NAME}}.
"""

import functools
import json
import math
from pathlib import Path

from book_figures.ch0_marks import (
    SERIES,
    Frame,
    colour,
    dots,
    key,
    line,
    segment,
    svg,
    text,
    ticks,
)

RUNS = Path(__file__).with_name("part1_newton_runs.json")
BLUE, PINK, GREEN, AMBER = SERIES[0], SERIES[1], SERIES[2], SERIES[3]


@functools.cache
def runs():
    return json.loads(RUNS.read_text())


def _rect(frame, x0, x1, y0, y1, ink, fill_opacity=0.0, width=1.0):
    left, right = frame.x(x0), frame.x(x1)
    top, bottom = frame.y(y1), frame.y(y0)
    fill = colour(ink) if fill_opacity else "none"
    return (f'<rect x="{left:.1f}" y="{top:.1f}" width="{right - left:.1f}" height="{bottom - top:.1f}" '
            f'style="fill:{fill};fill-opacity:{fill_opacity};stroke:{colour(ink)};stroke-width:{width}"/>')


def _poly(points, ink="ink-2", width=1.4, dash=None):
    drawn = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    style = f"fill:none;stroke:{colour(ink)};stroke-width:{width};stroke-linejoin:round"
    if dash:
        style += f";stroke-dasharray:{dash}"
    return f'<polyline points="{drawn}" style="{style}"/>'


# --- Lemma II: the inscribed and circumscribed parallelograms ------------------------------------------------


def lemma2():
    f = lambda x: 1.0 - 0.75 * x * x  # the curve acE: height 1 at A, 0.25 at E, falling throughout
    n = 4
    frame = Frame(40, 26, 250, 210, (0, 1), (0, 1.1))
    body = [segment(frame.x(0), frame.y(0), frame.x(1), frame.y(0), "ink", 1.2),
            segment(frame.x(0), frame.y(0), frame.x(0), frame.y(1.05), "ink", 1.2)]
    for i in range(n):
        x0, x1 = i / n, (i + 1) / n
        body.append(_rect(frame, x0, x1, 0, f(x0), PINK, 0.0, 1.2))
        body.append(_rect(frame, x0, x1, 0, f(x1), BLUE, 0.18, 1.0))
    body.append(line(frame, [(i / 200, f(i / 200)) for i in range(201)], "ink", 1.8))
    for x, name in ((0, "A"), (1, "E")):
        body.append(text(frame.x(x), frame.y(0) + 16, name, "middle", "ink", 12, italic=True))
    body.append(text(frame.x(0) - 8, frame.y(f(0)) + 4, "a", "end", "ink", 12, italic=True))
    body.append(text(frame.x(1) + 6, frame.y(f(1)) - 4, "c", "start", "ink", 12, italic=True))
    body.append(_rect(frame, 0, 0.25, f(0.25), f(0), PINK, 0.35, 0.0))
    body.append(text(frame.x(0.5), frame.y(1.08), "four parts of AE", "middle", "ink-2", 11))

    # right: the excess of the circumscribed figure over the inscribed one, against the number of parts
    right = Frame(380, 40, 210, 196, (0, 64), (0, 0.2))
    body.append(right.axes(ticks(0, 64, 16), ticks(0, 0.2, 0.05, digits=2), "number of parts n",
                           "excess (units of AE × Aa)"))
    pts = [(k, (f(0) - f(1)) / k) for k in (2, 4, 8, 16, 32, 64)]
    body.append(line(right, [(k / 4, (f(0) - f(1)) / (k / 4)) for k in range(6, 257)], PINK, 1.4))
    body.append(dots(right, pts, PINK, 3.2))
    for k, v in pts[:3]:
        body.append(text(right.x(k) + 6, right.y(v) - 4, f"{v:.4f}", "start", PINK, 10))
    return svg(620, 285, "Lemma II: inscribed and circumscribed figures under a falling curve", "".join(body))


# --- Lemma VII: arc, chord and tangent -----------------------------------------------------------------------


def lemma7_rows():
    rows = []
    for deg in (40, 20, 10, 5, 2.5):
        t = math.radians(deg)
        rows.append({"deg": deg, "arc": t, "chord": 2 * math.sin(t / 2), "tangent": math.tan(t)})
    return rows


def lemma7():
    """A circle of radius 1 through A, the arc AB, the chord AB and the tangent AD cut off by the radius
    through B produced; right, the chord and the tangent as fractions of the arc as the arc shrinks."""
    scale = 200.0
    cx, cy = 60.0, 250.0  # centre of the circle in pixels; A is straight above it

    def to(x, y):
        return cx + scale * x, cy - scale * y

    body = []
    t = math.radians(40)
    body.append(_poly([to(math.sin(s / 100 * 0.9), math.cos(s / 100 * 0.9)) for s in range(101)], "ink-3", 1.0))
    body.append(_poly([to(math.sin(s / 100 * t), math.cos(s / 100 * t)) for s in range(101)], "ink", 2.0))
    ax, ay = to(0, 1)
    bx, by = to(math.sin(t), math.cos(t))
    dx, dy = to(math.tan(t), 1)
    ox, oy = to(0, 0)
    body.append(segment(ax, ay, bx, by, BLUE, 1.6))
    body.append(segment(ax, ay, dx, dy, PINK, 1.6))
    body.append(segment(ox, oy, dx, dy, "ink-3", 1.0, "3 3"))
    body.append(segment(ox, oy, ax, ay, "ink-3", 1.0, "3 3"))
    for x, y, name, anchor, ddx, ddy in ((ax, ay, "A", "end", -6, -4), (bx, by, "B", "start", 8, 4),
                                          (dx, dy, "D", "start", 6, -4), (ox, oy, "centre", "middle", 0, 16)):
        body.append(text(x + ddx, y + ddy, name, anchor, "ink", 12, italic=name != "centre"))
    body.append(text(ax + 60, ay - 10, "tangent AD", "start", PINK, 10.5))
    body.append(text((ax + bx) / 2 - 6, (ay + by) / 2 + 18, "chord AB", "end", BLUE, 10.5))

    frame = Frame(350, 40, 240, 206, (0, 40), (0.9, 1.25))
    body.append(frame.axes(ticks(0, 40, 10), ticks(0.9, 1.25, 0.05, digits=2), "the arc AB (degrees)",
                           "length ÷ arc"))
    degs = [d / 4 for d in range(1, 161)]
    body.append(line(frame, [(d, 2 * math.sin(math.radians(d) / 2) / math.radians(d)) for d in degs], BLUE, 1.6))
    body.append(line(frame, [(d, math.tan(math.radians(d)) / math.radians(d)) for d in degs], PINK, 1.6))
    body.append(segment(frame.x(0), frame.y(1), frame.x(40), frame.y(1), "ink-3", 0.8, "2 3"))
    for r in lemma7_rows():
        body.append(dots(frame, [(r["deg"], r["chord"] / r["arc"]), (r["deg"], r["tangent"] / r["arc"])], "ink", 2.6))
    body.append(key(370, 70, [(PINK, "tangent ÷ arc"), (BLUE, "chord ÷ arc")]))
    return svg(620, 290, "Lemma VII: the arc, the chord and the tangent, and their ratios as the arc shrinks",
               "".join(body))


# --- Book III, Proposition VI --------------------------------------------------------------------------------


def pendulums():
    data = runs()["NEWTON_PENDULUMS_BOOK_III"]
    xs, lead = data["lead_times"], data["lead_s"]
    slope = data["lead_per_oscillation_first_order"]
    top = max(xs)
    frame = Frame(80, 24, 470, 220, (0, math.ceil(top)), (0, 1000 * slope * math.ceil(top) * 1.1))
    body = [frame.axes(ticks(0, math.ceil(top), 2), ticks(0, 30, 5), "goings and returnings since release",
                       "lead over the wood (ms)")]
    body.append(line(frame, [(0, 0), (math.ceil(top), 1000 * slope * math.ceil(top))], "ink-3", 1.2, "4 3"))
    body.append(dots(frame, [(x, 1000 * y) for x, y in zip(xs, lead)], PINK, 3.0))
    body.append(dots(frame, [(x, 1000 * y) for x, y in zip(xs, data["lead_gold_s"])], BLUE, 2.4, hollow=True))
    body.append(key(100, 40, [(PINK, "gold, its weight one part in a thousand above its matter", "dot"),
                              (BLUE, "gold, weight and matter in proportion (the run of the wood)", "dot"),
                              ("ink-3", "η P/2 a going and returning, with η = 0.001", "dash")]))
    return svg(600, 290, "Newton's pendulums: the lead of a gold bob whose weight exceeds its matter", "".join(body))


# --- The Scholium to the laws: collisions ---------------------------------------------------------------------


def collisions():
    data = runs()["NEWTON_COLLISIONS"]
    one, two = data["NINE_PARTS"], data["TWELVE_SIX"]
    rows = [
        ("9 against 0: Newton", (9, 0), (2, 7), "ink"),
        ("run, read by the chords", (9, 0), tuple(one["parts_corrected_after"]), GREEN),
        ("run, velocities", (9, 0), tuple(one["parts_true_after"]), BLUE),
        ("12 against 6: Newton", (12, -6), (-2, 8), "ink"),
        ("run, predicted from the first", tuple(two["parts_true_before"]), tuple(two["parts_predicted_after"]), AMBER),
        ("run, velocities", tuple(two["parts_true_before"]), tuple(two["parts_true_after"]), BLUE),
    ]
    frame = Frame(210, 34, 380, 230, (-8, 14), (6.7, 0.3))
    body = [frame.axes(ticks(-8, 14, 2), [], "parts of motion, positive to the right", "")]
    body.append(segment(frame.x(0), frame.top, frame.x(0), frame.top + frame.height, "ink-3", 0.8, "2 3"))
    for k, (name, before, after, ink) in enumerate(rows, start=1):
        y = frame.y(k)
        body.append(text(frame.left - 10, y + 4, name, "end", "ink-2", 10.5))
        body.append(dots(frame, [(after[0], k)], ink, 4.0))
        body.append(dots(frame, [(after[1], k)], ink, 4.0, hollow=True))
        for value in after:
            body.append(text(frame.x(value), y - 8, f"{value:.2f}".replace("-", "−"), "middle", ink, 9.5))
    body.append(text(frame.left, 16, "filled: the striking ball after the blow; ring: the struck ball", "start", "ink-2", 10.5))
    return svg(620, 300, "Newton's collisions of pendulums: parts of motion after the blow, his and the runs'",
               "".join(body))


# --- A frame that turns --------------------------------------------------------------------------------------


def turntable():
    data = runs()["TURNTABLE_FREE_PUCKS"]
    body = []
    panels = (("table", "in the turntable's axes", 40), ("stars", "among the stars", 330))
    for key_, label, left in panels:
        frame = Frame(left, 30, 240, 240, (-0.4, 0.4), (-0.4, 0.4))
        body.append(frame.axes(ticks(-0.4, 0.4, 0.2, digits=1), ticks(-0.4, 0.4, 0.2, digits=1), "x (m)",
                               "y (m)" if left < 100 else ""))
        body.append(text(left + 120, 20, label, "middle", "ink", 11.5))
        circle = [(0.1 * math.cos(2 * math.pi * s / 120), 0.1 * math.sin(2 * math.pi * s / 120)) for s in range(121)]
        body.append(line(frame, circle, "ink-3", 0.8, "2 3"))
        for body_name, ink in (("OnTable", PINK), ("AmongStars", BLUE)):
            pts = data["rows"][body_name][key_]
            body.append(line(frame, pts, ink, 1.8))
            body.append(dots(frame, [pts[0]], ink, 3.2))
            body.append(dots(frame, [pts[-1]], ink, 3.2, hollow=True))
    body.append(key(60, 322, [(PINK, "let go at rest on the table"), (BLUE, "let go at rest among the stars")]))
    return svg(620, 360, "Two free pucks on a turntable, seen in its axes and among the stars", "".join(body))


def apparatus():
    """Newton's pendulums of ten feet, drawn to scale: the pivots C and D, the balls A and B at the bottom, the
    striking ball's arc from R with its chord of 9 feet, the return V after one going and returning (from the run's
    lone ball), and Newton's ST, a fourth part of RV, in the middle of RV."""
    data = runs()["NEWTON_COLLISIONS"]["NINE_PARTS"]
    length = 3.048
    scale = 62.0  # pixels a metre
    px, py = 300.0, 30.0  # the pivot C in pixels

    def to(angle, pivot=0.0, r=length):
        return px + scale * (pivot + r * math.sin(angle)), py + scale * r * math.cos(angle)

    body = []
    release, back = data["release_rad"], data["lone_return_rad"]
    body.append(segment(px - 80, py, px + 80, py, "ink", 2.0))
    body.append(_poly([to(-a / 100 * 1.05) for a in range(101)], "ink-3", 1.0, "3 3"))
    rx, ry = to(release)
    ax, ay = to(0.0, -0.05)
    bx, by = to(0.0, 0.05)
    body.append(segment(px - 0.05 * scale, py, ax, ay, "ink-2", 1.0))
    body.append(segment(px + 0.05 * scale, py, bx, by, "ink-2", 1.0))
    body.append(segment(px - 0.05 * scale, py, rx - 0.05 * scale, ry, "ink-3", 0.8, "2 3"))
    body.append(segment(rx - 0.05 * scale, ry, ax, ay, BLUE, 1.4))
    for x, y, name in ((ax, ay, "A"), (bx, by, "B")):
        body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{0.05 * scale:.1f}" style="fill:#fff;stroke:{colour("ink")};stroke-width:1.4"/>')
    body.append(text(ax - 6, ay + 22, "A", "end", "ink", 12, italic=True))
    body.append(text(bx + 6, by + 22, "B", "start", "ink", 12, italic=True))
    body.append(text(px - 8, py - 8, "C", "end", "ink", 12, italic=True))
    body.append(text(px + 8, py - 8, "D", "start", "ink", 12, italic=True))
    for angle, name, dy in ((release, "R", -8), (back, "V", 18)):
        x, y = to(angle, -0.05)
        body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.4" style="fill:{colour("ink")}"/>')
        body.append(text(x - 10, y + dy, name, "end", "ink", 11.5, italic=True))
    # inset: the arc from R to V, magnified, with Newton's S and T
    ix, iy, iw = 40.0, 232.0, 160.0
    rv_in = data["rv_arc_in"]
    body.append(segment(ix, iy, ix + iw, iy, "ink", 1.2))
    for share, name, ink in ((0.0, "R", "ink"), (0.375, "S", PINK), (0.625, "T", PINK), (1.0, "V", "ink")):
        x = ix + iw * share
        body.append(segment(x, iy - 5, x, iy + 5, ink, 1.4))
        body.append(text(x, iy - 9, name, "middle", ink, 11, italic=True))
    body.append(text(ix + iw / 2, iy + 18, f"RV = {rv_in:.1f} in of arc, magnified; ST = RV/4".replace(".", "."), "middle", "ink-2", 10))
    cx_, cy_ = (rx + ax) / 2, (ry + ay) / 2
    body.append(text(cx_ + 10, cy_ + 4, "chord 9 ft", "start", BLUE, 10.5))
    body.append(text(px + 12, py + scale * length / 2, "10 ft", "start", "ink-2", 10.5))
    body.append(segment(px - 70, py + scale * length, px + 160, py + scale * length + 0.0, "ink-3", 0.6, "1 3"))
    return svg(480, 262, "Newton's collision pendulums of ten feet, with the arc RV of the air's toll", "".join(body))
