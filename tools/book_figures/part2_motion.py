"""The motion of Chapter 12, "The equation of motion": the figures drawn from the runs of its worlds and from the
geometry of a path.

The runs are reduced by part2_motion_runs.py into part2_motion_runs.json; a figure that shows a run reads that file
and computes nothing of the physics. The figure of the moving and the fixed axes computes its geometry (a parabola,
its tangent, its normal and its circle of curvature) from the numbers in its caption.

ch12.py names these functions for {{svg:ch12.NAME}}.
"""

import functools
import json
import math
from pathlib import Path

from book_figures.ch0_marks import SERIES, Frame, arrow, colour, dots, key, line, number, segment, svg, text, ticks

RUNS = Path(__file__).with_name("part2_motion_runs.json")
BLUE, PINK, GREEN, AMBER = SERIES[0], SERIES[1], SERIES[2], SERIES[3]


@functools.lru_cache(maxsize=None)
def runs():
    return json.loads(RUNS.read_text())


def drag():
    return runs()["PROJECTILE_WITH_DRAG"]


def halving():
    return runs()["EULER_STEP_HALVING"]


def _circle(cx, cy, r, ink="ink-3", width=1.2, dash=None):
    style = f"fill:none;stroke:{colour(ink)};stroke-width:{width}"
    if dash:
        style += f";stroke-dasharray:{dash}"
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" style="{style}"/>'


# --- 12.1 and 12.2: the moving axes of a path and the fixed axes of space --------------------------------------


def moving_and_fixed_axes():
    """The vacuum path of a ball thrown at 30 m/s and 45 degrees, in metres, with g = 9.82 m/s²: at the point 0.7 s
    after the throw, the tangent and the normal with the circle of curvature (left), and the two fixed axes with the
    velocity's components (right)."""
    g, u = 9.82, 30.0 / math.sqrt(2)
    t0 = 0.7
    T = 2 * u / g
    path = [(u * s, u * s - 0.5 * g * s * s) for s in [T * k / 200 for k in range(201)]]
    x0, y0 = u * t0, u * t0 - 0.5 * g * t0 * t0
    vx, vy = u, u - g * t0
    speed = math.hypot(vx, vy)
    tx, ty = vx / speed, vy / speed
    nx, ny = ty, -tx  # toward the centre of curvature: the path bends down
    rho = speed**3 / (g * abs(vx))  # the radius of curvature of a parabola, v³/|a × v|
    parts = []
    for side, x_left in ((0, 70), (1, 380)):
        frame = Frame(x_left, 40, 260, 150, (0, 95), (-8, 46))
        parts.append(line(frame, path, "ink-2", 1.6))
        parts.append(dots(frame, [(x0, y0)], "ink-1", 3.4))
        px, py = frame.x(x0), frame.y(y0)
        scale = frame.x(1) - frame.x(0)
        if side == 0:
            cx, cy = frame.x(x0 + rho * nx), frame.y(y0 + rho * ny)
            parts.append(
                f'<clipPath id="clip-axes-left"><rect x="{frame.left:.1f}" y="{frame.top:.1f}" '
                f'width="{frame.width:.1f}" height="{frame.height:.1f}"/></clipPath>'
                f'<g clip-path="url(#clip-axes-left)">{_circle(cx, cy, rho * scale, "ink-3", 1.0, "4 3")}</g>'
            )
            L = 26
            parts.append(arrow(px, py, L * tx * scale / 2.7, -L * ty * scale / 2.7, BLUE, 2.0))
            parts.append(arrow(px, py, L * nx * scale / 2.7, -L * ny * scale / 2.7, PINK, 2.0))
            parts.append(text(px + L * tx * scale / 2.7 + 4, py - L * ty * scale / 2.7 - 4, "t", "start", BLUE, 13, "bold"))
            parts.append(text(px + L * nx * scale / 2.7 + 6, py - L * ny * scale / 2.7 + 6, "n", "start", PINK, 13, "bold"))
            parts.append(text(frame.left + 4, frame.top + 14, "along and across the path", "start", "ink-2", 11))
            parts.append(text(frame.left + 4, frame.top + 28, f"ρ = {rho:.1f} m here", "start", "ink-3", 11))
        else:
            ox, oy = frame.x(0), frame.y(0)
            parts.append(arrow(ox, oy, 60, 0, "ink-2", 1.6))
            parts.append(arrow(ox, oy, 0, -60, "ink-2", 1.6))
            parts.append(text(ox + 64, oy + 4, "x", "start", "ink-2", 12, italic=True))
            parts.append(text(ox - 4, oy - 64, "y", "end", "ink-2", 12, italic=True))
            k = 1.6
            parts.append(arrow(px, py, vx * k * scale / 2.7, 0, BLUE, 2.0))
            parts.append(arrow(px, py, 0, -vy * k * scale / 2.7, PINK, 2.0))
            parts.append(text(px + vx * k * scale / 2.7 + 4, py + 14, f"across, {vx:.2f} m/s", "start", BLUE, 11))
            parts.append(text(px + 6, py - vy * k * scale / 2.7 + 2, f"up, {vy:.2f} m/s", "start", PINK, 11))
            parts.append(text(frame.left + 4, frame.top + 14, "along two fixed directions", "start", "ink-2", 11))
    return svg(680, 215, "A thrown ball's path with the moving axes of its tangent and normal, and with fixed axes",
               "".join(parts))  # fmt: skip


# --- 12.3: the projectile with drag --------------------------------------------------------------------------


def drag_paths():
    """The ball in air and the ball in a vacuum, launched alike at 100 m/s and 45 degrees: their paths from the run,
    with a dot at every whole second."""
    d = drag()
    frame = Frame(70, 26, 560, 250, (0, 1050), (0, 270))
    body = [frame.axes(ticks(0, 1000, 200), ticks(0, 250, 50), "distance across, in metres", "height, in metres")]
    for name, ink in (("Vacuum", PINK), ("Ball", BLUE)):
        p = d["paths"][name]
        pts = [(x, y) for x, y in zip(p["x"], p["y"]) if y >= -0.5]
        body.append(line(frame, pts, ink, 2.0))
        seconds = []
        for k in range(1, 15):
            for i in range(1, len(p["t"])):
                if p["t"][i - 1] <= k < p["t"][i]:
                    f = (k - p["t"][i - 1]) / (p["t"][i] - p["t"][i - 1])
                    y = p["y"][i - 1] + f * (p["y"][i] - p["y"][i - 1])
                    if y >= 0:
                        seconds.append((p["x"][i - 1] + f * (p["x"][i] - p["x"][i - 1]), y))
        body.append(dots(frame, seconds, ink, 3.0))
    b, v = d["Ball"], d["Vacuum"]
    body.append(text(frame.x(b["landing_x"]) + 8, frame.y(0) - 8, f"{b['landing_x']:.1f} m", "start", BLUE, 11))
    body.append(text(frame.x(v["landing_x"]) - 12, frame.y(0) - 8, f"{v['landing_x']:.1f} m", "end", PINK, 11))
    body.append(key(420, 50, [(PINK, "no air"), (BLUE, "air, drag as the square of the speed")]))
    return svg(680, 320, "The paths of a ball with and without air resistance", "".join(body))


def drag_speeds():
    """The speed against the time: the ball in air, launched at 100 m/s and 45 degrees, and the ball thrown down at
    1 m/s from 300 m, from the run; the closed form v_T tanh(g t/v_T + φ) for the second, and the terminal speed."""
    d = drag()
    frame = Frame(70, 26, 560, 240, (0, 12), (0, 105))
    body = [frame.axes(ticks(0, 12, 2), ticks(0, 100, 20), "time, in seconds", "speed, in metres per second")]
    vt = d["dropped_closed_form"][1]["terminal"]
    g = d["dropped_closed_form"][1]["g"]
    body.append(line(frame, [(0, vt), (12, vt)], "ink-3", 1.0, "5 4"))
    body.append(text(frame.x(12) - 4, frame.y(vt) - 6, f"terminal speed, {vt:.2f} m/s", "end", "ink-3", 11))
    for name, ink in (("Ball", BLUE), ("Dropped", GREEN)):
        p = d["paths"][name]
        body.append(line(frame, list(zip(p["t"], p["speed"])), ink, 2.0))
    phi = math.atanh(1.0 / vt)
    t_end = d["Dropped"]["landing_time"]
    closed = [(t, vt * math.tanh(g * t / vt + phi)) for t in [t_end * k / 60 for k in range(61)]]
    body.append(dots(frame, closed[::4], PINK, 2.6, hollow=True))
    body.append(key(330, 210, [(BLUE, "thrown at 45°, in air"), (GREEN, "thrown down at 1 m/s from 300 m"),
                               (PINK, "the closed form with tanh", "dot")]))  # fmt: skip
    return svg(680, 310, "Speeds of the two balls in air against the time", "".join(body))


# --- 12.4: Euler's method, the step halved ---------------------------------------------------------------------


def euler_halving():
    """Left: the landing place's error against the step, for Euler's method at 0.04, 0.02 and 0.01 s, on logarithmic
    axes, with the line of slope one. Right: the landing place against the step on linear axes, the straight line
    through the two smaller steps carried to h = 0, and the reference by RK4 at 0.001 s."""
    h = halving()
    rows = h["rows"]
    left = Frame(80, 30, 240, 220, (0.005, 0.08), (0.02, 0.5), xlog=True, ylog=True)
    xt = [(0.01, "0.01"), (0.02, "0.02"), (0.04, "0.04")]
    yt = [(0.02, "0.02"), (0.05, "0.05"), (0.1, "0.1"), (0.2, "0.2"), (0.5, "0.5")]
    body = [left.axes(xt, yt, "step h, in seconds", "error of the landing place, in metres")]
    errs = [(r["step"], abs(e)) for r, e in zip(rows[1:], h["errors"])]
    c = errs[-1][1] / errs[-1][0]
    body.append(line(left, [(0.005, c * 0.005), (0.08, c * 0.08)], "ink-3", 1.0, "5 4"))
    body.append(dots(left, errs, BLUE, 4.0))
    for s, e in errs:
        body.append(text(left.x(s) + 7, left.y(e) + 14, f"{e:.3f} m", "start", BLUE, 11))
    ref = rows[0]["landing_x"]
    right = Frame(430, 30, 230, 220, (0, 0.045), (441.55, 441.95))
    body.append(right.axes(ticks(0, 0.04, 0.01, digits=2), ticks(441.6, 441.9, 0.1, digits=1), "step h, in seconds",
                           "landing place, in metres"))  # fmt: skip
    body.append(line(right, [(0, ref), (0.045, ref)], "ink-1", 1.0, "2 3"))
    body.append(text(right.x(0.045) - 2, right.y(ref) + 14, f"RK4, 0.001 s: {ref:.3f} m", "end", "ink-1", 11))
    pts = [(r["step"], r["landing_x"]) for r in rows[1:]]
    (h1, r1), (h2, r2) = pts[2], pts[1]
    slope = (r2 - r1) / (h2 - h1)
    body.append(line(right, [(0, r1 - slope * h1), (0.045, r1 + slope * (0.045 - h1))], BLUE, 1.2, "5 4"))
    body.append(dots(right, pts, BLUE, 4.0))
    body.append(dots(right, [(0, r1 - slope * h1)], BLUE, 4.0, hollow=True))
    return svg(700, 300, "Euler's method at three steps: the error of the landing place, and the landing place "
               "against the step", "".join(body))  # fmt: skip


def number_of(value, digits=4):
    return number(value, digits)
