"""The rigid bodies of Chapter 14, "Rigid bodies": the figures drawn from the runs of its worlds and from the geometry
of a quadratic form.

The runs are reduced by part2_rigid_runs.py into part2_rigid_runs.json; a figure that shows a run reads that file and
computes nothing of the physics. The figures of the inertia ellipse and of the polhodes compute their geometry (a
quadratic form's level curve, the meeting of a sphere and an ellipsoid) from the numbers in their captions.

ch14.py names these functions for {{svg:ch14.NAME}}.
"""

import functools
import json
import math
from pathlib import Path

from book_figures.ch0_marks import SERIES, Frame, arrow, dots, key, line, segment, svg, text, ticks

RUNS = Path(__file__).with_name("part2_rigid_runs.json")
BLUE, PINK, GREEN, AMBER, PURPLE = SERIES[0], SERIES[1], SERIES[2], SERIES[3], SERIES[4]


@functools.lru_cache(maxsize=None)
def runs():
    return json.loads(RUNS.read_text())


# --- the opening: the top that does not fall ---------------------------------------------------------------------


def rigid_top_path():
    """Left: the lean of the top's axis against its azimuth, for the top let go with its axis at rest (blue) and the
    top started in steady precession (pink), from the runs. Right: the lean against the time over the first 0.4 s,
    with the two turning points of Lagrange's solution."""
    released, steady = runs()["LAGRANGE_TOP_RELEASED"], runs()["LAGRANGE_TOP_STEADY"]
    closed = released["closed"]
    lo, hi = closed["theta_low"], closed["theta_high"]
    left = Frame(70, 30, 330, 220, (0, 125), (33.4, 29.6))
    body = [left.axes(ticks(0, 120, 20), ticks(30, 33, 1), "azimuth of the axis, φ, in degrees",
                      "lean of the axis, θ, in degrees")]  # fmt: skip
    for run, ink, width in ((steady, PINK, 2.0), (released, BLUE, 1.4)):
        s = run["series"]
        pts = [(math.degrees(f), th) for f, th in zip(s["phi"], s["theta"]) if math.degrees(f) <= 125]
        body.append(line(left, pts, ink, width))
    body.append(text(left.x(125) - 4, left.y(29.6) + 14, "the top in steady precession, 30°", "end", PINK, 11))
    right = Frame(480, 30, 190, 220, (0, 0.4), (33.4, 29.6))
    body.append(right.axes(ticks(0, 0.4, 0.1, digits=1), ticks(30, 33, 1), "time, in seconds", ""))
    for value in (lo, hi):
        body.append(line(right, [(0, value), (0.4, value)], "ink-3", 1.0, "5 4"))
    s = released["series"]
    body.append(line(right, [(t, th) for t, th in zip(s["t"], s["theta"]) if t <= 0.4], BLUE, 1.6))
    body.append(text(right.x(0.4) - 2, right.y(hi) + 14, f"{hi:.4f}°", "end", "ink-3", 11))
    return svg(700, 300, "The lean of a spinning top's axis against its azimuth and against the time, from two runs",
               "".join(body))


# --- 14.1: the quadratic form of the moments ---------------------------------------------------------------------


def rigid_inertia_ellipse():
    """The four lumps of the free body seen along its axis of greatest moment, turned 30 degrees in the axes x, y of
    the drawing, with the curve r(n) = 1/sqrt(n . I n) of the quadratic form of its moments in that plane, and the
    eigenvectors of the matrix, along which the curve's radius is greatest and least."""
    tilt = math.radians(30)
    i_u, i_w = 0.02, 0.01  # about the line of the near lumps, and about the line of the far lumps
    c, s = math.cos(tilt), math.sin(tilt)
    ixx = i_u * c * c + i_w * s * s
    iyy = i_u * s * s + i_w * c * c
    ixy = (i_u - i_w) * s * c  # the matrix's entry off the diagonal, -sum m x y
    frame = Frame(80, 20, 300, 300, (-12.5, 12.5), (-12.5, 12.5))
    body = [frame.axes(ticks(-10, 10, 5), ticks(-10, 10, 5), "x, in 1/√(kg m²)", "y, in 1/√(kg m²)")]
    curve = []
    for k in range(361):
        a = math.radians(k)
        n = (math.cos(a), math.sin(a))
        q = ixx * n[0] ** 2 + 2 * ixy * n[0] * n[1] + iyy * n[1] ** 2
        r = 1 / math.sqrt(q)
        curve.append((r * n[0], r * n[1]))
    body.append(line(frame, curve, BLUE, 2.0))
    for value, angle, ink, words in ((i_u, tilt, PINK, "0.02 kg m²"), (i_w, tilt + math.pi / 2, GREEN, "0.01 kg m²")):
        r = 1 / math.sqrt(value)
        x, y = r * math.cos(angle), r * math.sin(angle)
        body.append(line(frame, [(-x, -y), (x, y)], ink, 1.2, "5 3"))
        body.append(text(frame.x(x) + 8, frame.y(y) - 6, words, "start", ink, 11))
    # the lumps, drawn at 50 per metre: the near pair on the line at 30 degrees, the far pair on the line at 120
    scale = 50
    near = [(0.1 * math.cos(tilt) * scale, 0.1 * math.sin(tilt) * scale)]
    far = [(0.141421 * math.cos(tilt + math.pi / 2) * scale, 0.141421 * math.sin(tilt + math.pi / 2) * scale)]
    lumps = near + [(-x, -y) for x, y in near] + far + [(-x, -y) for x, y in far]
    body.append(dots(frame, lumps, "ink-1", 4.0))
    words = ["the matrix in the axes x, y:", f"xx entry {ixx:.4f} kg m²", f"yy entry {iyy:.4f} kg m²",
             f"xy entry {ixy:.5f} kg m²"]
    for k, w in enumerate(words):
        body.append(text(410, 52 + 18 * k, w, "start", "ink-2", 12))
    body.append(text(405, 140, "eigenvalues 0.02, 0.01 kg m²", "start", "ink-2", 11))
    body.append(text(405, 158, "along 30° and 120° axes", "start", "ink-2", 11))
    body.append(text(410, 194, "dots: the lumps, at 1 : 50", "start", "ink-3", 11))
    return svg(640, 370, "The curve of a quadratic form of moments of inertia, with its principal directions",
               "".join(body))


# --- 14.2: the three spins -----------------------------------------------------------------------------------------


def _angle_from_spin(name, axis):
    s = runs()[name]["series"]
    out = []
    for t, L in zip(s["t"], s["L_body"]):
        norm = math.sqrt(sum(x * x for x in L))
        out.append((t, math.degrees(math.acos(max(-1.0, min(1.0, L[axis] / norm))))))
    return out


def rigid_three_spins():
    """The angle between the body's angular momentum and the axis it was spun about, against the time: left, the
    spin about the middle axis; right, the spins about the axes of least and greatest moment, on a scale 60 times
    finer. The ticks on the 90 degree line mark the closed form's half-period 2K/nu from the run's first crossing."""
    mid = runs()["SPIN_MIDDLE_AXIS"]
    left = Frame(70, 30, 320, 220, (0, 12), (0, 180))
    body = [left.axes(ticks(0, 12, 2), ticks(0, 180, 30), "time, in seconds",
                      "angle between L and the spin axis, in degrees")]  # fmt: skip
    body.append(line(left, [(0, 90), (12, 90)], "ink-3", 0.8, "2 3"))
    body.append(line(left, _angle_from_spin("SPIN_MIDDLE_AXIS", 1), BLUE, 1.8))
    first, half = mid["crossings"][0], mid["closed"]["half_period"]
    k = 0
    while first + k * half <= 12:
        x = left.x(first + k * half)
        body.append(segment(x, left.y(90) - 7, x, left.y(90) + 7, PINK, 2.4))
        k += 1
    body.append(text(left.x(0.2), left.y(170), "middle axis", "start", BLUE, 11))
    right = Frame(470, 30, 200, 220, (0, 4), (0, 3))
    body.append(right.axes(ticks(0, 4, 1), ticks(0, 3, 1), "time, in seconds", ""))
    body.append(line(right, [p for p in _angle_from_spin("SPIN_LEAST_AXIS", 0) if p[0] <= 4], GREEN, 1.6))
    body.append(line(right, [p for p in _angle_from_spin("SPIN_GREATEST_AXIS", 2) if p[0] <= 4], AMBER, 1.6))
    body.append(key(480, right.y(1.6), [(GREEN, "axis of least moment"), (AMBER, "axis of greatest moment")]))
    return svg(700, 330, "The angle between the angular momentum and the spin axis for spins about the three principal "
               "axes, from three runs", "".join(body))  # fmt: skip


# --- 14.4: Poinsot's picture ---------------------------------------------------------------------------------------

VIEW = (math.radians(40), math.radians(22))  # the direction the sphere is seen from: azimuth, elevation


def _project(p):
    az, el = VIEW
    x, y, z = p
    u = -x * math.sin(az) + y * math.cos(az)
    w = -x * math.cos(az) * math.sin(el) - y * math.sin(az) * math.sin(el) + z * math.cos(el)
    depth = x * math.cos(az) * math.cos(el) + y * math.sin(az) * math.cos(el) + z * math.sin(el)
    return u, w, depth


def _polhode(e, about, I, count=240):
    """The curve where |L| = 1 meets L1²/I1 + L2²/I2 + L3²/I3 = e, as two closed branches."""
    i1, i2, i3 = I
    branches = []
    for sign in (1, -1):
        pts = []
        for k in range(count + 1):
            s = 2 * math.pi * k / count
            if about == 3:  # encircles axis 3: an ellipse in (L1, L2)
                a = math.sqrt((e - 1 / i3) / (1 / i1 - 1 / i3))
                b = math.sqrt(min(1.0, (e - 1 / i3) / (1 / i2 - 1 / i3)))
                l1, l2 = a * math.cos(s), b * math.sin(s)
                l3 = sign * math.sqrt(max(0.0, 1 - l1 * l1 - l2 * l2))
            else:  # encircles axis 1: an ellipse in (L2, L3)
                b = math.sqrt(min(1.0, (1 / i1 - e) / (1 / i1 - 1 / i2)))
                c = math.sqrt((1 / i1 - e) / (1 / i1 - 1 / i3))
                l2, l3 = b * math.cos(s), c * math.sin(s)
                l1 = sign * math.sqrt(max(0.0, 1 - l2 * l2 - l3 * l3))
            pts.append((l1, l2, l3))
        branches.append(pts)
    return branches


def _sphere_curve(frame, pts, ink, width, name):
    """A curve on the unit sphere, solid where it faces the reader and dotted behind."""
    out = []
    run, front = [], None
    for p in pts:
        u, w, d = _project(p)
        f = d >= 0
        if front is None or f == front:
            run.append((u, w))
        else:
            out.append(line(frame, run, ink, width if front else 0.8, None if front else "2 3",
                            None if front else 0.45))
            run = [run[-1], (u, w)]
        front = f
    if len(run) > 1:
        out.append(line(frame, run, ink, width if front else 0.8, None if front else "2 3", None if front else 0.45))
    return "".join(out)


def rigid_polhodes():
    """The sphere |L| = 1 in the body's principal axes, moments 0.01, 0.02, 0.03 kg m², with the curves where it meets
    the ellipsoids of fixed energy (grey), the separatrix (black), and the three runs' angular momentum seen from the
    body (colours)."""
    I = (0.01, 0.02, 0.03)
    frame = Frame(30, 20, 300, 300, (-1.15, 1.15), (-1.15, 1.15))
    body = [f'<circle cx="{frame.x(0):.1f}" cy="{frame.y(0):.1f}" r="{frame.x(1) - frame.x(0):.1f}" '
            f'style="fill:none;stroke:#888;stroke-width:1"/>']  # fmt: skip
    for e in (1 / 0.011, 1 / 0.014, 1 / 0.017):
        for branch in _polhode(e, 1, I):
            body.append(_sphere_curve(frame, branch, "ink-3", 1.0, "p"))
    for e in (1 / 0.0285, 1 / 0.026, 1 / 0.023):
        for branch in _polhode(e, 3, I):
            body.append(_sphere_curve(frame, branch, "ink-3", 1.0, "p"))
    # the separatrix: the two great circles through the middle axis
    t1 = math.sqrt((1 / I[1] - 1 / I[2]) / (1 / I[0] - 1 / I[2]))  # L1/sqrt(L1²+L3²) on the separatrix
    for sign in (1, -1):
        pts = []
        for k in range(361):
            a = math.radians(k)
            l2 = math.cos(a)
            r = math.sin(a)
            pts.append((sign * r * t1, l2, r * math.sqrt(1 - t1 * t1)))
        body.append(_sphere_curve(frame, pts, "#000", 1.6, "s"))
    for name, ink in (("SPIN_LEAST_AXIS", GREEN), ("SPIN_MIDDLE_AXIS", BLUE), ("SPIN_GREATEST_AXIS", AMBER)):
        s = runs()[name]["series"]
        pts = []
        for L in s["L_body"]:
            n = math.sqrt(sum(x * x for x in L))
            pts.append(tuple(x / n for x in L))
        body.append(_sphere_curve(frame, pts, ink, 2.4, name))
    for p, words in (((1.12, 0, 0), "1"), ((0, 1.12, 0), "2"), ((0, 0, 1.12), "3")):
        u, w, _ = _project(p)
        body.append(arrow(frame.x(0), frame.y(0), frame.x(u * 0.93) - frame.x(0), frame.y(w * 0.93) - frame.y(0),
                          "ink-2", 1.0, 5))  # fmt: skip
        body.append(text(frame.x(u) + 3, frame.y(w) + 4, words, "start", "ink-1", 12, italic=True))
    body.append(key(360, 60, [(GREEN, "run spun about axis 1, least moment"), (BLUE, "run spun about axis 2"),
                              (AMBER, "run spun about axis 3, greatest moment"), ("#000", "separatrix, 2E/L² = 1/I₂"),
                              ("ink-3", "other energies")]))  # fmt: skip
    return svg(660, 340, "The polhodes of a free body on the sphere of fixed angular momentum, with three runs",
               "".join(body))


def rigid_herpolhode():
    """The path of the tip of the angular velocity in space, seen along the fixed angular momentum, for the body spun
    about its middle axis, from the run; the tip stays in the plane at the distance 2E/|L| along L."""
    run = runs()["SPIN_MIDDLE_AXIS"]
    s = run["series"]
    frame = Frame(80, 20, 300, 300, (-3.6, 3.6), (-3.6, 3.6))
    body = [frame.axes(ticks(-3, 3, 1), ticks(-3, 3, 1), "ω_x, in rad/s", "ω_y, in rad/s")]
    pts = [(w[0], w[1]) for t, w in zip(s["t"], s["omega_space"]) if t <= 6.3]
    body.append(line(frame, pts, BLUE, 1.2))
    a = run["omega_along_L"]
    body.append(text(410, 70, "ω·L/|L| over the run:", "start", "ink-2", 12))
    body.append(text(410, 88, f"from {a['least']:.9f}", "start", "ink-2", 12))
    body.append(text(410, 106, f"to {a['greatest']:.9f} rad/s", "start", "ink-2", 12))
    body.append(text(410, 130, "2E/|L| at the start:", "start", PINK, 12))
    body.append(text(410, 148, f"{a['closed']:.9f} rad/s", "start", PINK, 12))
    return svg(660, 370, "The herpolhode: the tip of the angular velocity in the invariable plane, from a run",
               "".join(body))


# --- 14.3: the Moon's libration --------------------------------------------------------------------------------------


def rigid_libration():
    """The angle of the Moon's long axis from uniform turning at the mean motion, against the time, on the circle
    (blue) and on the ellipse of eccentricity 0.0549 (green), from the runs; the small-swing law at the closed form's
    period (pink, dashed)."""
    data = runs()
    circle = data["MOON_LIBRATION"]
    frame = Frame(70, 30, 560, 230, (0, 1150), (-1.15, 1.15))
    body = [frame.axes(ticks(0, 1100, 100), ticks(-1, 1, 0.5, digits=1), "time, in days",
                       "long axis from uniform turning, in degrees")]  # fmt: skip
    body.append(line(frame, [(0, 0), (1150, 0)], "ink-3", 0.8, "2 3"))
    period = circle["closed"]["small_swing_days"]
    closed = [(d, math.cos(2 * math.pi * d / period)) for d in [1150 * k / 400 for k in range(401)]]
    body.append(line(frame, closed, PINK, 1.2, "5 4"))
    entries = []
    for name, ink, words in (("MOON_LIBRATION", BLUE, "circle"), ("MOON_LIBRATION_ELLIPSE", GREEN, "ellipse, e = 0.0549")):
        if name in data:
            s = data[name]["series"]
            wrapped = [(x + 180) % 360 - 180 for x in s["free_deg"]]  # the reduction's angle carries whole turns
            body.append(line(frame, list(zip(s["days"], wrapped)), ink, 1.6))
            entries.append((ink, f"run, {words}: {data[name]['fit_period_days']:.1f} d"))
    entries.append((PINK, f"cos(2πt/T), T = {period:.1f} d", "dash"))
    body.append(key(300, 52, entries))
    return svg(700, 320, "The free libration of a model Moon in longitude, from two runs, with the small-swing law",
               "".join(body))
