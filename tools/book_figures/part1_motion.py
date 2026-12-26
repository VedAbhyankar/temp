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
    body = [frame.axes(ticks(0, 0.8, 0.1, digits=1), ticks(0, 3, 1), "time (s)", "velocity (m/s)")]
    body.append(line(frame, list(zip(s["t"], s["P.x"])), BLUE, 2.0))
    body.append(line(frame, list(zip(s["t"], s["Q.x"])), PINK, 2.0))
    total = [1.0 * p + 2.0 * q for p, q in zip(s["P.x"], s["Q.x"])]
    body.append(line(frame, list(zip(s["t"], total)), "ink-2", 1.4, "5 4"))
    body.append(text(frame.x(0.02), frame.y(3.0) - 6, "P, 1 kg", ink=BLUE, size=10.5))
    body.append(text(frame.x(0.02), frame.y(0.0) - 6, "Q, 2 kg", ink=PINK, size=10.5))
    body.append(text(frame.x(0.55), frame.y(1.0) - 8, "both 1 m/s", ink="ink-2", size=10.5))
    body.append(text(frame.x(0.55), frame.y(3.0) - 6, "1 kg × v_P + 2 kg × v_Q", ink="ink-2", size=10.5))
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
