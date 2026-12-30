"""Chapter 11's figures, "Contact": the separating axis test on a box landing on its corner,
the contact manifold of a box lying flat, the blow of a puck on a rod at every offset, and
sequential impulses converging on a stack of three boxes.

Each function returns one SVG element as text, for {{svg:ch11.NAME}}. Every separation,
contact point, impulse and residual is the engine's (physics/collision: outline,
narrow, impulse, solver), worked as the book is built.
"""

import math

from book_figures.ch0_marks import (
    Frame,
    arrow,
    decades,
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
from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    Quantity,
    decimal,
)
from mathematics.special.angles import degrees
from mathematics.geometry.vector import Vector2
from mathematics.core.units_dynamics import KILOGRAM
from physics.rotation import shapes
from physics.rotation.body import RigidBody
from mathematics.core.units_rotation import RADIAN_PER_SECOND, RADIAN_PER_SECOND_SQUARED
from physics.collision import impulse, narrow, outline, solver
from physics.collision.static import StaticBody


def _v2(x, y, unit):
    return Vector2(decimal(str(x), unit), decimal(str(y), unit))


def _floor():
    """BOX_LANDS_ON_A_CORNER's floor: a static box 4 m by 1 m, its top face at y = 0."""
    return StaticBody(_v2(0, "-0.5", METRE), shapes.Box(decimal("4", METRE), decimal("1", METRE)))


DEPTH = 0.000149  # m, how far the corner lies below the floor at the step the contact is found


def _corner_box(depth=DEPTH):
    """The 2 kg box of BOX_LANDS_ON_A_CORNER, 0.4 m by 0.2 m, tilted 30°, its lowest corner
    `depth` below the floor's top."""
    centre = 0.2 * math.cos(math.radians(30)) / 2 + 0.4 * math.sin(math.radians(30)) / 2 - depth
    return RigidBody(_v2(0, repr(centre), METRE), _v2(0, 0, METRE_PER_SECOND), decimal("2", KILOGRAM),
                     shapes.Box(decimal("0.4", METRE), decimal("0.2", METRE)),
                     orientation=degrees(decimal("30", DIMENSIONLESS)))  # fmt: skip


def corner_separations():
    """For each face of the floor and of the box, how far the other's deepest corner lies
    beyond it, in metres: [(owner, face index, separation)]."""
    floor, box = outline.of(_floor()), outline.of(_corner_box())
    rows = [("floor", i, s) for i, s in enumerate(narrow.separations(floor, box))]
    rows += [("box", i, s) for i, s in enumerate(narrow.separations(box, floor))]
    return rows


def _poly(frame, corners, ink, fill_opacity):
    pts = " ".join(f"{frame.x(c[0].value):.1f},{frame.y(c[1].value):.1f}" for c in corners)
    return (f'<polygon points="{pts}" style="fill:var(--{ink});fill-opacity:{fill_opacity};'
            f'stroke:var(--{ink});stroke-width:1.2"/>')  # fmt: skip


FACE_NAMES = ("right", "top", "left", "bottom")


def separating_axes():
    """Left: the box on its corner, each of its face normals and the floor's top normal,
    with the separation along each. Right: the box set level, its two contact points."""
    floor, box = outline.of(_floor()), outline.of(_corner_box())
    body = [title(20, 20, "a box on its corner: one point")]
    frame = Frame(20, 34, 300, 230, (-0.42, 0.42), (-0.12, 0.5))
    body.append(_poly(frame, floor.corners, "ink-3", 0.12))
    body.append(_poly(frame, box.corners, "range", 0.10))
    seps = corner_separations()
    for owner, i, s in seps:
        shape = floor if owner == "floor" else box
        if owner == "floor" and i != 1:
            continue  # the floor's other faces lie far off the drawing
        a, b, n = shape.face(i)
        mx, my = (a[0].value + b[0].value) / 2, (a[1].value + b[1].value) / 2
        if owner == "floor":
            mx = 0.25
        nx, ny = n[0].value, n[1].value
        px, py = frame.x(mx), frame.y(my)
        ink = "truth" if owner == "floor" else "range"
        body.append(arrow(px, py, 34 * nx, -34 * ny, ink, 1.6, 6))
        words = f"{number(s.value * 1000, 3)} mm" if abs(s.value) < 0.01 else f"{number(s.value, 3)} m"
        body.append(text(px + 54 * nx + (8 if owner == "floor" else 0), py - 50 * ny + 4, words, "middle" if owner == "box" else "start", ink, 10))
    low = min(box.corners, key=lambda c: c[1].value)
    body.append(f'<circle cx="{frame.x(low[0].value):.1f}" cy="{frame.y(low[1].value):.1f}" r="4" '
                f'style="fill:var(--truth)"/>')  # fmt: skip
    # the box set level, 0.1 mm into the floor
    level = RigidBody(_v2(0, "0.0999", METRE), _v2(0, 0, METRE_PER_SECOND), decimal("2", KILOGRAM),
                      shapes.Box(decimal("0.4", METRE), decimal("0.2", METRE)))  # fmt: skip
    found = narrow.contact(floor, outline.of(level))
    right = Frame(350, 34, 250, 230, (-0.35, 0.35), (-0.12, 0.5))
    body.append(title(350, 20, "a box lying flat: two points"))
    body.append(_poly(right, floor.corners, "ink-3", 0.12))
    body.append(_poly(right, outline.of(level).corners, "range", 0.10))
    for p in found.points:
        x, y = p.position[0].value, p.position[1].value
        body.append(f'<circle cx="{right.x(x):.1f}" cy="{right.y(y):.1f}" r="4" style="fill:var(--truth)"/>')
        body.append(text(right.x(x), right.y(y) + 18, f"depth {number(p.depth.value * 1000, 3)} mm", "middle", "truth", 10))
    nx, ny = found.normal[0].value, found.normal[1].value
    body.append(arrow(right.x(0), right.y(0.1), 40 * nx, -40 * ny, "truth", 1.8, 6))
    body.append(text(right.x(0) + 6, right.y(0.1) - 44, f"n = ({number(nx, 2)}, {number(ny, 2)})", "start", "truth", 10))
    return svg(620, 290, "The separating axis test on a box landing on its corner, and the two points of a box lying flat", "".join(body))


# --- a puck strikes a rod -------------------------------------------------------------------


def rod_blow(d):
    """A 1 kg puck at 1 m/s strikes a 1 kg rod, 1 m by 5 cm, at rest, at the offset d from
    its centre, e = 1: (j, the rod's speed, its spin, the puck's speed after), each a float,
    from the engine's impulse and inverse_effective_mass."""
    rod = RigidBody(_v2(0, 0, METRE), _v2(0, 0, METRE_PER_SECOND), decimal("1", KILOGRAM),
                    shapes.Box(decimal("0.05", METRE), decimal("1", METRE)))  # fmt: skip
    puck = RigidBody(_v2("-0.075", d, METRE), _v2(1, 0, METRE_PER_SECOND), decimal("1", KILOGRAM),
                     shapes.Disc(decimal("0.05", METRE)))  # fmt: skip
    normal = Vector2(decimal("1", DIMENSIONLESS), 0.0 * DIMENSIONLESS)  # from the puck toward the rod
    point = _v2("-0.025", d, METRE)
    rn_a = impulse.lever_arm(puck, point - puck.x, normal)
    rn_b = impulse.lever_arm(rod, point - rod.x, normal)
    k = impulse.inverse_effective_mass(puck, rod, rn_a, rn_b)
    closing = normal.dot(rod.v) + rn_b * rod.omega - normal.dot(puck.v) - rn_a * puck.omega
    j = impulse.impulse(closing, k, decimal("1", DIMENSIONLESS))
    v_rod = j / rod.mass
    spin = j * rn_b / rod.inertia
    v_puck = puck.v[0] - j / puck.mass
    return j.value, v_rod.value, spin.value, v_puck.value, rod.inertia.value


def rod_struck():
    """The rod's speed and spin and the puck's speed after the blow, against the offset."""
    ds = [k * 0.025 for k in range(21)]
    rows = [(d,) + rod_blow(repr(d)) for d in ds]
    frame = Frame(58, 30, 300, 200, (0, 0.5), (-2.6, 1.05))
    body = [frame.axes(ticks(0, 0.5, 0.1, digits=1), ticks(-2.5, 1, 0.5, digits=1),
                       "offset d of the blow from the rod's centre, m", "after the blow")]  # fmt: skip
    body.append(line(frame, [(r[0], r[2]) for r in rows], "range", 2))
    body.append(line(frame, [(r[0], r[3]) for r in rows], "truth", 2))
    body.append(line(frame, [(r[0], r[4]) for r in rows], "pass", 2, "6 3"))
    at = rod_blow("0.45")
    body.append(dots(frame, [(0.45, at[1]), (0.45, at[2]), (0.45, at[3])], "ink", 3))
    body.append(key(frame.left + 8, frame.top + frame.height + 52,
                    [("range", "the rod's speed, m/s"), ("truth", "the rod's spin, rad/s (clockwise below 0)"),
                     ("pass", "the puck's speed, m/s", "dash")], size=10))  # fmt: skip
    # the energy shares at each offset
    share = Frame(430, 30, 180, 200, (0, 0.5), (0, 0.5))
    body.append(share.axes(ticks(0, 0.5, 0.25, digits=2), ticks(0, 0.5, 0.25, digits=2), "d, m", "energy, J"))
    puck_e = [(r[0], 0.5 * r[4] ** 2) for r in rows]
    slide = [(r[0], 0.5 * r[2] ** 2) for r in rows]
    turn = [(r[0], 0.5 * r[5] * r[3] ** 2) for r in rows]
    body.append(line(share, slide, "range", 1.8))
    body.append(line(share, turn, "truth", 1.8))
    body.append(line(share, puck_e, "pass", 1.8, "6 3"))
    body.append(text(share.x(0.5) - 2, share.y(0.5) + 12, "sums to 0.5 J", "end", "ink-2", 10))
    return svg(640, 310, "A puck strikes a rod at every offset from its centre", "".join(body))


# --- sequential impulses on a stack ------------------------------------------------------------

PASSES = (1, 2, 3, 4, 5, 6, 8, 10, 13, 16, 20, 25, 32, 40, 50)


def _stack():
    """The floor and three 1 kg boxes, 0.4 m by 0.2 m, stacked, each 1 µm into the one below,
    all falling at the 9.82 mm/s one step of 1 ms of the Earth's pull gives them."""
    boxes = [
        RigidBody(_v2(0, repr(0.1 + 0.2 * k - 1e-6 * (k + 1)), METRE), _v2(0, "-0.00982", METRE_PER_SECOND),
                  decimal("1", KILOGRAM), shapes.Box(decimal("0.4", METRE), decimal("0.2", METRE)))  # fmt: skip
        for k in range(3)
    ]
    bodies = [_floor()] + boxes
    pairs = []
    for i, j in ((0, 1), (1, 2), (2, 3)):
        found = narrow.contact(outline.of(bodies[i]), outline.of(bodies[j]))
        pairs.append((i, j, found, decimal("0", DIMENSIONLESS)))
    return bodies, pairs


def stack_solves():
    """For each number of passes: (passes, the largest |residual|, the six impulses, the top
    box's velocity and spin), from the engine's solver.resolve."""
    bodies, pairs = _stack()
    still = (Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED),
             Quantity(0.0, RADIAN_PER_SECOND_SQUARED))  # fmt: skip
    rows = []
    for n in PASSES:
        found = solver.resolve(bodies, pairs, decimal("0.001", SECOND), [still] * 4, [False] * 3, iterations=n)
        worst = max(abs(p.residual.value) for p in found.points)
        v, omega = found.velocities[3]
        rows.append((n, worst, [p.impulse.value for p in found.points], v[1].value, omega.value))
    return rows


def _rows_cache():
    if not hasattr(_rows_cache, "rows"):
        _rows_cache.rows = stack_solves()
    return _rows_cache.rows


def sequential_impulses():
    """The largest residual of the stack's six points against the number of passes."""
    rows = _rows_cache()
    frame = Frame(64, 30, 300, 200, (1, 50), (1e-7, 1e-2), xlog=True, ylog=True)
    body = [frame.axes([(1, "1"), (2, "2"), (5, "5"), (10, "10"), (20, "20"), (50, "50")], decades(-7, -2),
                       "passes over the six points", "largest residual, m/s")]  # fmt: skip
    body.append(line(frame, [(r[0], r[1]) for r in rows], "range", 2))
    body.append(dots(frame, [(r[0], r[1]) for r in rows], "range", 3))
    ten = next(r for r in rows if r[0] == 10)
    body.append(segment(frame.x(10), frame.top, frame.x(10), frame.top + frame.height, "refuse", 1.2, "4 3"))
    body.append(text(frame.x(10) + 4, frame.top + 12, "Tier 7's ten", "start", "refuse", 10))
    # the impulses after ten passes and after fifty, beside the weights they must carry
    fifty = rows[-1]
    x0 = 420
    body.append(title(x0, 30, "impulse at each point, mN s"))
    labels = ("floor, left", "floor, right", "box 1, left", "box 1, right", "box 2, left", "box 2, right")
    body.append(text(x0 + 120, 50, "10", "end", "refuse", 10))
    body.append(text(x0 + 175, 50, "50", "end", "range", 10))
    for i, name in enumerate(labels):
        y = 70 + 18 * i
        body.append(text(x0, y, name, "start", "ink-2", 10))
        body.append(text(x0 + 120, y, number(ten[2][i] * 1000, 4), "end", "refuse", 10))
        body.append(text(x0 + 175, y, number(fifty[2][i] * 1000, 4), "end", "range", 10))
    body.append(text(x0, 70 + 18 * 6 + 8, "at rest: 14.73, 9.82, 4.91 a corner", "start", "ink-2", 10))
    body.append(text(x0, 70 + 18 * 7 + 8, f"top box after 10: {number(ten[3] * 1000, 3)} mm/s,", "start", "ink-2", 10))
    body.append(text(x0, 70 + 18 * 8 + 8, f"  {number(ten[4] * 1000, 3)} mrad/s", "start", "ink-2", 10))
    return svg(640, 290, "Sequential impulses converging on a stack of three boxes", "".join(body))


# Chapter 11 of the rewrite, "The calculus": drawn in part2_calculus.py.
from book_figures.part2_calculus import (  # noqa: E402,F401
    brachistochrone,
    characteristic_triangle,
    epsilon_delta,
    family,
    family_numbers,
    newton_curve,
    newton_numbers,
    refraction,
    speeds_and_area,
    strip_numbers,
    taylor_rows,
    taylor_sine,
)


def complex_radius_convergence() -> str:
    """Plot f(x) = 1 / (1 + x^2) against its Taylor polynomials of degrees 2, 6, and 14 showing divergence past |x| = 1."""
    from book_figures._late_plots import SERIES, plot_curves

    def taylor_geom(x: float, deg: int) -> float:
        acc = 0.0
        for k in range(deg // 2 + 1):
            acc += ((-1.0) ** k) * (x ** (2 * k))
        return acc

    pts_exact, pts_2, pts_6, pts_14 = [], [], [], []
    for i in range(200):
        x = -1.35 + 2.70 * i / 199.0
        pts_exact.append((x, 1.0 / (1.0 + x * x)))
        pts_2.append((x, max(-0.6, min(2.0, taylor_geom(x, 2)))))
        pts_6.append((x, max(-0.6, min(2.0, taylor_geom(x, 6)))))
        pts_14.append((x, max(-0.6, min(2.0, taylor_geom(x, 14)))))
    return plot_curves(
        "ch11-complex-radius",
        "1/(1 + x²) vs Taylor sums: hidden complex poles at z = ±i enforce radius of convergence R = 1",
        "real variable x",
        "f(x) and partial sums P_n(x)",
        [
            ("Exact f(x) = 1 / (1 + x²)", pts_exact, SERIES[0], None),
            ("Degree 2: 1 − x²", pts_2, SERIES[6], "4 3"),
            ("Degree 6 partial sum", pts_6, SERIES[2], "2 2"),
            ("Degree 14 partial sum (blows up for |x| > 1)", pts_14, SERIES[1], None),
        ],
        x_bounds=(-1.35, 1.35),
        y_bounds=(-0.5, 1.75),
    )
