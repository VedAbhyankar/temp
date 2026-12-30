"""Chapter 10's figures, "Rotation": a force applied off the centre and its torque, one
torque on three shapes, Poinsot's curves on the sphere of angular momentum, and a dumbbell
in orbit that keeps its long axis toward the planet.

Each function returns one SVG element as text, for {{svg:ch10.NAME}}. Every torque, moment
of inertia and spin is the engine's (physics/rotation: closed_form, shapes, turning);
the dumbbell in orbit is the engine's Tumbling run, its ranges the engine's. Poinsot's
curves are a geometric construction: the intersection of the sphere of fixed angular
momentum with the ellipsoid of fixed energy, drawn for the moments named in the caption.
"""

import math

from book_figures.ch0_marks import (
    Frame,
    arrow,
    band,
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
from mathematics.core.quantity import DIMENSIONLESS, METRE, SECOND, Quantity, decimal
from mathematics.special.angles import degrees
from mathematics.geometry.vector import Vector2
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from physics.gravitation import gravity
from physics.rotation import closed_form, shapes, turning
from physics.rotation.body import RigidBody
from mathematics.core.units_rotation import NEWTON_METRE, RADIAN_PER_SECOND


def _vector(x, y, unit):
    return Vector2(decimal(str(x), unit), decimal(str(y), unit))


def _path(points, ink, width=1.6, fill="none", opacity=None, dash=None):
    """A closed outline through pixel points."""
    d = "M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in points) + "Z"
    style = f"stroke:var(--{ink}, currentColor);stroke-width:{width};fill:{fill}"
    if opacity is not None:
        style += f";fill-opacity:{opacity}"
    if dash:
        style += f";stroke-dasharray:{dash}"
    return f'<path d="{d}" style="{style}"/>'


# --- the torque of a force applied off the centre ---------------------------------------------

LEVER = ("0.6", "0.2")  # the offset r of the point pushed, m
PUSH = ("4", "8")  # the force F, N


def lever_torque():
    """τ = r × F from the engine's closed_form.torque, with |r| |F| sin φ beside it."""
    r = _vector(*LEVER, METRE)
    force = _vector(*PUSH, NEWTON)
    return closed_form.torque(r, force)


def torque_of_a_push():
    """A board pushed at the point r from its centre: r, F, the lever arm, and τ."""
    tau = lever_torque()
    rx, ry = (float(v) for v in LEVER)
    fx, fy = (float(v) for v in PUSH)
    scale, fscale = 300.0, 11.0
    cx, cy = 110.0, 225.0
    px, py = cx + rx * scale, cy - ry * scale
    body = []
    # the board, 1.6 m by 0.5 m, its centre at the origin, turned by atan(ry/rx) for the drawing
    turn = math.atan2(ry, rx)
    c, s = math.cos(turn), math.sin(turn)
    corners = [(-0.18, -0.09), (0.7, -0.09), (0.7, 0.09), (-0.18, 0.09)]
    board = [(cx + scale * (u * c - v * s), cy - scale * (u * s + v * c)) for u, v in corners]
    body.append(_path(board, "ink-3", 1.2, "var(--ink-3, #999)", 0.10))
    body.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4" style="fill:var(--ink)"/>')
    body.append(text(cx - 8, cy + 18, "centre of mass", "start", "ink-2", 10))
    body.append(arrow(cx, cy, px - cx, py - cy, "range", 2.0))
    body.append(text((cx + px) / 2 + 20, (cy + py) / 2 + 22, "r = (0.6, 0.2) m", "start", "range", 11))
    body.append(arrow(px, py, fx * fscale, -fy * fscale, "truth", 2.2))
    body.append(text(px + fx * fscale + 10, py - fy * fscale + 12, "F = (4, 8) N", "start", "truth", 11))
    # the line of action, and the lever arm from the centre at right angles to it
    norm = math.hypot(fx, fy)
    ux, uy = fx / norm, fy / norm
    t0, t1 = -0.45, 0.85
    body.append(segment(px + t0 * scale * ux, py - t0 * scale * uy, px + t1 * scale * ux,
                        py - t1 * scale * uy, "ink-3", 0.9, "4 3"))  # fmt: skip
    # foot of the perpendicular from the centre to the line of action, in metres
    along = -(rx * ux + ry * uy)
    foot = (rx + along * ux, ry + along * uy)
    qx, qy = cx + foot[0] * scale, cy - foot[1] * scale
    body.append(segment(cx, cy, qx, qy, "pass", 2.0))
    arm = abs(rx * uy - ry * ux)
    body.append(text(qx - 14, qy - 8, f"lever arm {number(arm, 3)} m", "end", "pass", 11))
    lines = [
        "τ = r × F = r₁F₂ − r₂F₁",
        f"  = 0.6 × 8 − 0.2 × 4 = {number(tau.value, 4)} N m",
        f"  = |F| × lever arm = {number(norm, 4)} N × {number(arm, 4)} m",
        "counterclockwise, since τ > 0",
    ]
    for i, words in enumerate(lines):
        body.append(text(345, 120 + 18 * i, words, "start", "ink", 11))
    return svg(600, 280, "A force applied off the centre, its lever arm and its torque", "".join(body))


# --- one torque, three shapes ------------------------------------------------------------------

THREE = (
    ("disc of radius 0.5 m", shapes.Disc(decimal("0.5", METRE))),
    ("square 1 m on a side", shapes.Box(decimal("1", METRE), decimal("1", METRE))),
    ("rod 1 m long", shapes.Box(decimal("1", METRE), 0.0 * METRE)),
)


def three_inertias():
    """(name, I, α) for each 6 kg shape under 1 N m, from the engine's shapes."""
    mass, tau = decimal("6", KILOGRAM), decimal("1", NEWTON_METRE)
    out = []
    for name, shape in THREE:
        inertia = shape.inertia(mass)
        out.append((name, inertia, closed_form.angular_acceleration(tau, inertia)))
    return out


def one_torque_three_shapes():
    """ω(t) for the three shapes under 1 N m, the engine's closed form."""
    frame = Frame(58, 26, 300, 190, (0, 2), (0, 4.4))
    body = [frame.axes(ticks(0, 2, 0.5, digits=1), ticks(0, 4, 1), "time, s", "spin ω, rad/s")]
    inks = ("range", "truth", "pass")
    zero = Quantity(0.0, RADIAN_PER_SECOND)
    for (name, inertia, alpha), ink in zip(three_inertias(), inks):
        points = []
        for k in range(21):
            t = decimal(str(k / 10), SECOND)
            points.append((k / 10, closed_form.angular_velocity_at(zero, alpha, t).value))
        body.append(line(frame, points, ink, 2.0))
        end = points[-1][1]
        body.append(text(frame.x(2) + 6, frame.y(end) + 4,
                         f"{number(end, 4)} rad/s", "start", ink, 10))  # fmt: skip
    rows = [(ink, f"{name}: I = {number(i.value, 4)} kg m²") for (name, i, _), ink in zip(three_inertias(), inks)]
    body.append(key(70, 44, rows, size=10))
    return svg(470, 260, "Three shapes of one mass spun up by one torque", "".join(body))


# --- Poinsot's curves -----------------------------------------------------------------------

POINSOT = (1.0, 2.0, 3.0)  # the principal moments of the example, I₁ < I₂ < I₃, in kg m²


def _view(p, azimuth=math.radians(38), elevation=math.radians(22)):
    """A point of the unit sphere seen from the given direction: (across, up, toward)."""
    x, y, z = p
    across = x * math.cos(azimuth) - y * math.sin(azimuth)
    depth = x * math.sin(azimuth) + y * math.cos(azimuth)
    up = z * math.cos(elevation) - depth * math.sin(elevation)
    toward = z * math.sin(elevation) + depth * math.cos(elevation)
    return across, up, -toward


def polhodes(level):
    """The curves where |L| = 1 meets L·I⁻¹L = level, as lists of 3D points.

    Around axis 1 (level above 1/I₂) each loop is an ellipse in (L₂, L₃); around axis 3
    (level below 1/I₂) an ellipse in (L₁, L₂).
    """
    i1, i2, i3 = POINSOT
    loops = []
    if level > 1 / i2:
        a = math.sqrt((1 / i1 - level) / (1 / i1 - 1 / i2))
        b = math.sqrt((1 / i1 - level) / (1 / i1 - 1 / i3))
        for sign in (1, -1):
            pts = []
            for k in range(91):
                t = 2 * math.pi * k / 90
                l2, l3 = a * math.cos(t), b * math.sin(t)
                pts.append((sign * math.sqrt(max(0.0, 1 - l2 * l2 - l3 * l3)), l2, l3))
            loops.append(pts)
    else:
        a = math.sqrt((level - 1 / i3) / (1 / i1 - 1 / i3))
        b = math.sqrt((level - 1 / i3) / (1 / i2 - 1 / i3))
        for sign in (1, -1):
            pts = []
            for k in range(91):
                t = 2 * math.pi * k / 90
                l1, l2 = a * math.cos(t), b * math.sin(t)
                pts.append((l1, l2, sign * math.sqrt(max(0.0, 1 - l1 * l1 - l2 * l2))))
            loops.append(pts)
    return loops


def poinsot_curves():
    """Poinsot's construction for I = (1, 2, 3) kg m²: the paths of L seen from the body."""
    cx, cy, rad = 190.0, 150.0, 118.0
    body = [f'<circle cx="{cx}" cy="{cy}" r="{rad}" style="fill:none;stroke:var(--ink-3);stroke-width:1"/>']
    i1, i2, i3 = POINSOT
    levels_1 = [1 / i1 - f * (1 / i1 - 1 / i2) for f in (0.15, 0.45, 0.8)]
    levels_3 = [1 / i3 + f * (1 / i2 - 1 / i3) for f in (0.15, 0.45, 0.8)]
    sep = 1 / i2 + 1e-9

    def draw(loop, ink, width):
        """The loop as polylines, solid on the near side and dashed on the far."""
        runs, current, side = [], [], None
        for p in loop:
            x, y, d = _view(p)
            near = d < 0
            if side is not None and near != side:
                runs.append((side, current))
                current = current[-1:]
            current.append(f"{cx + rad * x:.1f},{cy - rad * y:.1f}")
            side = near
        runs.append((side, current))
        parts = []
        for near, pts in runs:
            style = f"fill:none;stroke:var(--{ink});stroke-width:{width if near else 0.8}"
            if not near:
                style += ";stroke-dasharray:2 3;stroke-opacity:0.55"
            parts.append(f'<polyline points="{" ".join(pts)}" style="{style}"/>')
        return "".join(parts)

    for level in levels_1:
        for loop in polhodes(level):
            body.append(draw(loop, "range", 1.6))
    for level in levels_3:
        for loop in polhodes(level):
            body.append(draw(loop, "pass", 1.6))
    for loop in polhodes(sep) + polhodes(1 / i2 - 1e-9):
        body.append(draw(loop, "truth", 1.8))
    for (p, words) in (((1, 0, 0), "axis 1, least I"), ((0, 1, 0), "axis 2, middle I"), ((0, 0, 1), "axis 3, greatest I")):
        for sign in (1, -1):
            x, y, d = _view(tuple(sign * c for c in p))
            if d < 0:
                body.append(f'<circle cx="{cx + rad * x:.1f}" cy="{cy - rad * y:.1f}" r="3.5" style="fill:var(--ink)"/>')
                body.append(text(cx + rad * x + 7, cy - rad * y - 6, words, "start", "ink", 10))
    body.append(key(330, 60, [("range", "loops about axis 1: stable"), ("pass", "loops about axis 3: stable"),
                              ("truth", "the separatrix through axis 2")], size=10))  # fmt: skip
    body.append(text(330, 130, "Each curve: |L| fixed and", "start", "ink-2", 10))
    body.append(text(330, 144, "L₁²/I₁ + L₂²/I₂ + L₃²/I₃ = 2E fixed.", "start", "ink-2", 10))
    body.append(text(330, 158, "Dashed: the far side of the sphere.", "start", "ink-2", 10))
    return svg(580, 300, "Poinsot's curves on the sphere of angular momentum, for moments 1, 2 and 3", "".join(body))


# --- a dumbbell in orbit ----------------------------------------------------------------------

PLANET = decimal("6e24", KILOGRAM)
ORBIT = decimal("1e7", METRE)
TILT = "10"  # degrees between the long axis and the line to the planet at the start
STEP = "120"  # s
STEPS = 125
LENGTH = "10000"  # m, the dumbbell's length
MASS = "1e13"  # kg


def _run_cache():
    if not hasattr(_run_cache, "rows"):
        _run_cache.rows = libration_run()
    return _run_cache.rows


def mean_motion():
    """n = v / r for the circular orbit, rad/s."""
    return gravity.circular_speed(PLANET, ORBIT).value / ORBIT.value


def libration_run():
    """The engine's Tumbling dumbbell, 1e13 kg and 10 km long, on a circular orbit 10 000 km
    from a planet of 6e24 kg, turning at the orbit's rate and tilted 10° from the line to
    the planet. Rows of (t, φ in degrees, its radius in degrees, x, y, θ)."""
    speed = gravity.circular_speed(PLANET, ORBIT)
    n = speed / ORBIT
    body = RigidBody(
        Vector2(ORBIT, 0.0 * METRE),
        Vector2(0.0 * speed.dimension, speed),
        decimal(MASS, KILOGRAM),
        shapes.Dumbbell(decimal(LENGTH, METRE)),
        orientation=degrees(decimal(TILT, DIMENSIONLESS)),
        omega=Quantity(n.value, RADIAN_PER_SECOND),
    )
    run = turning.Tumbling(body, [(PLANET, Vector2(0.0 * METRE, 0.0 * METRE))])
    dt = decimal(STEP, SECOND)
    rows = [_row(0.0, body)]
    for k in range(STEPS):
        run.step(dt)
        rows.append(_row((k + 1) * float(STEP), body))
    return rows


def _row(t, body):
    x, y = body.x[0].value, body.x[1].value
    theta = body.orientation
    phi = theta.value - math.atan2(y, x)
    phi = (phi + math.pi) % (2 * math.pi) - math.pi
    return t, math.degrees(phi), math.degrees(theta.radius), x, y, theta.value


def libration_period():
    """The small-swing period 2π / (√3 n), s."""
    return 2 * math.pi / (math.sqrt(3) * mean_motion())


def libration():
    """φ(t) from the engine's run with its range, beside φ₀ cos(√3 n t)."""
    rows = _run_cache()
    n = mean_motion()
    t_end = rows[-1][0]
    frame = Frame(58, 30, 330, 190, (0, t_end / 1000), (-14, 14))
    body = [frame.axes(ticks(0, 15, 5), ticks(-10, 10, 5, unit="°"), "time, thousands of s",
                       "long axis from the line to the planet, φ")]  # fmt: skip
    xs = [r[0] / 1000 for r in rows]
    body.append(band(frame, xs, [r[1] - r[2] for r in rows], [r[1] + r[2] for r in rows]))
    body.append(line(frame, [(r[0] / 1000, r[1]) for r in rows], "range", 1.8))
    small = [(k * t_end / 300 / 1000, float(TILT) * math.cos(math.sqrt(3) * n * k * t_end / 300)) for k in range(301)]
    body.append(line(frame, small, "truth", 1.4, "5 3"))
    body.append(key(frame.left + 8, frame.top + frame.height + 52,
                    [("range", "the engine's Tumbling run, with its range", "band"),
                     ("truth", "10° cos(√3 n t), the small-swing law", "dash")], size=10))  # fmt: skip
    # the orbit, the dumbbell drawn many times its size at every tenth row
    ox, oy, rad = 520.0, 125.0, 80.0
    sketch = [f'<circle cx="{ox}" cy="{oy}" r="{rad}" style="fill:none;stroke:var(--ink-3);stroke-width:0.8;stroke-dasharray:3 3"/>',
              f'<circle cx="{ox}" cy="{oy}" r="12" style="fill:var(--ink-3);fill-opacity:0.35"/>',
              text(ox, oy + 4, "planet", "middle", "ink-2", 9)]  # fmt: skip
    for r in rows[::7]:
        _, _, _, x, y, theta = r
        psi = math.atan2(y, x)
        px, py = ox + rad * math.cos(psi), oy - rad * math.sin(psi)
        hx, hy = 13 * math.cos(theta), -13 * math.sin(theta)
        sketch.append(segment(px - hx, py - hy, px + hx, py + hy, "range", 1.6))
        sketch.append(dots_px(px - hx, py - hy) + dots_px(px + hx, py + hy))
    body.append("".join(sketch))
    body.append(text(ox, oy + rad + 22, "the orbit, seen from above;", "middle", "ink-2", 10))
    body.append(text(ox, oy + rad + 36, "the dumbbell drawn far larger", "middle", "ink-2", 10))
    return svg(640, 300, "A dumbbell in orbit swings about the line to the planet", "".join(body))


def dots_px(x, y):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.6" style="fill:var(--range)"/>'


def libration_numbers():
    """For the caption and the text: n, the orbit's period, the small-swing period, and the
    run's first return to its most positive φ, with φ's radius at the end."""
    rows = _run_cache()
    n = mean_motion()
    # the first maximum after the start, by the parabola through three rows about it
    best = None
    for a, b, c in zip(rows, rows[1:], rows[2:]):
        if b[0] > 2000 and b[1] >= a[1] and b[1] >= c[1]:
            denom = a[1] - 2 * b[1] + c[1]
            shift = 0.5 * (a[1] - c[1]) / denom if denom else 0.0
            best = b[0] + shift * float(STEP)
            break
    return {
        "n": n,
        "orbit": 2 * math.pi / n,
        "small": libration_period(),
        "first_peak": best,
        "radius_end": rows[-1][2],
        "least": min(r[1] for r in rows),
    }


# Chapter 10 of the rewrite, "Universal gravitation": drawn in part1_gravity.py.
from book_figures.part1_gravity import (  # noqa: E402,F401
    apse_rosette,
    central_orbits,
    fall_1679,
    moon_month,
    prop1_polygon,
    prop6_measure,
    prop70_cones,
    prop71_inverse_point,
    shell_points,
)


def bertrand_apsidal_angle() -> str:
    """Plot Newton's apsidal angle Δθ = 180° / √(3 + α) vs force exponent α in f(r) = −k r^α, marking Bertrand's two closed-orbit laws."""
    from book_figures._late_plots import SERIES, plot_curves

    # Force law f(r) = -k r^alpha (alpha > -3 for linear circular stability); apsidal angle = 180 / sqrt(3 + alpha)
    pts_curve = []
    pts_180 = []
    pts_90 = []
    for i in range(160):
        alpha = -2.65 + 4.15 * i / 159.0  # -2.65 to +1.50
        dtheta = 180.0 / math.sqrt(3.0 + alpha)
        pts_curve.append((alpha, dtheta))
        pts_180.append((alpha, 180.0))
        pts_90.append((alpha, 90.0))
    bertrand_pts = [(-2.0, 180.0), (1.0, 90.0)]
    return plot_curves(
        "ch10-bertrand-apsidal",
        "Bertrand's theorem: apsidal angle Δθ = 180° / √(3 + α) for f(r) = −k r^α",
        "force-law exponent α in f(r) = −k r^α",
        "apsidal angle Δθ (deg)",
        [
            ("Apsidal angle Δθ(α) = 180° / √(3 + α)", pts_curve, SERIES[0], None),
            ("Kepler closure Δθ = 180° (α = −2)", pts_180, SERIES[6], "4 3"),
            ("Hooke closure Δθ = 90° (α = +1)", pts_90, SERIES[2], "2 2"),
        ],
        x_bounds=(-2.7, 1.5),
        y_bounds=(60.0, 320.0),
        points_overlay=[("Unique Bertrand closed-orbit laws (α = −2, +1)", bertrand_pts, SERIES[1])],
    )


def kepler_hodograph() -> str:
    """Plot Hamilton's circular velocity hodograph (v_x, v_y) in units of GM/h for e = 0, 0.4, and 0.7."""
    from book_figures._late_plots import SERIES, plot_curves

    curves = []
    for e_val, col, dash in ((0.0, SERIES[6], "4 3"), (0.4, SERIES[0], None), (0.7, SERIES[1], None)):
        pts = [
            (-math.sin(2.0 * math.pi * i / 160), e_val + math.cos(2.0 * math.pi * i / 160))
            for i in range(161)
        ]
        curves.append((f"e = {e_val:.1f}  (centre at (0, {e_val:.1f}))", pts, col, dash))
    centers = [(0.0, 0.0), (0.0, 0.4), (0.0, 0.7)]
    return plot_curves(
        "ch10-kepler-hodograph",
        "Hamilton's velocity hodograph: every Kepler orbit traces an exact unit circle in v / (GM/h)",
        "normalized velocity v_x / (G M / h)",
        "normalized velocity v_y / (G M / h)",
        curves,
        x_bounds=(-1.6, 1.6),
        y_bounds=(-1.15, 1.85),
        points_overlay=[("LRL eccentricity shifts (0, e)", centers, SERIES[2])],
    )
