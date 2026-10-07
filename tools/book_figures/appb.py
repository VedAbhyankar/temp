"""Appendix B's figures, "Numerical methods, a compendium": the growth an oscillation suffers
per step under each of the engine's integrators, the error after one period against the
number of steps, and the radius of Tier 1's sine against the angle.

Every step is the engine's own: Tier 9's `linear.scheme` (the arithmetic of the World's and
the SpringWorld's forward Euler, symplectic Euler and velocity Verlet), Tier 10's `rk4` and
`implicit_midpoint` through `integrators.phase_step`, Tier 11a's `boris_velocity`, and Tier 1's
`angles.sin`. A step's matrix is read by applying it to the two unit states (Tiers 5 and 9)
or by the step's Jacobian in dual numbers (`integrators.step_jacobian`, Tier 10).

Each function returns one SVG element as text, for {{svg:appb.NAME}}.
"""

import functools
import math

from book_figures.ch0_marks import (
    SERIES,
    Frame,
    clipped,
    decades,
    dots,
    key,
    line,
    segment,
    svg,
    text,
    ticks,
)
from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
)
from engine.tier1_vectors import angles
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier9_oscillation import linear
from engine.tier10_analytical import integrators
from engine.tier10_analytical.coordinates import Coordinates, PhaseState
from engine.tier10_analytical.lagrangian import LagrangianSystem
from engine.tier11a_charge import lorentz
from engine.tier11a_charge.units import COULOMB, TESLA

# The unit oscillator, x'' = -x: a mass of 1 kg on a spring of 1 N/m, omega = 1 rad/s.
SPRING = LagrangianSystem(
    Coordinates(("x", METRE)),
    {"mass": Quantity(1.0, KILOGRAM), "stiffness": Quantity(1.0, KILOGRAM / (SECOND * SECOND))},
    potential=lambda q, t, p: 0.5 * p.stiffness * q[0] * q[0],
    kinetic=lambda q, v, t, p: 0.5 * p.mass * v[0] * v[0],
    name="a spring of 1 N/m and 1 kg",
)
TIER9 = ("explicit euler", "symplectic euler", "velocity verlet")
TIER10 = ("rk4", "implicit-midpoint")
NAMES = {
    "explicit euler": "forward Euler",
    "symplectic euler": "symplectic Euler",
    "velocity verlet": "velocity Verlet",
    "rk4": "classical Runge–Kutta",
    "implicit-midpoint": "implicit midpoint",
}
INKS = {
    "explicit euler": "refuse",
    "symplectic euler": SERIES[2],
    "velocity verlet": "range",
    "rk4": SERIES[4],
    "implicit-midpoint": "truth",
}


def _largest_root(matrix):
    """The largest |eigenvalue| of a 2 x 2 matrix, from its trace and determinant."""
    (a, b), (c, d) = matrix
    trace, det = a + d, a * d - b * c
    disc = trace * trace - 4.0 * det
    if disc < 0.0:  # a complex pair, each of size sqrt(det)
        return math.sqrt(det)
    root = math.sqrt(disc)
    return max(abs(trace + root), abs(trace - root)) / 2.0


def step_matrix(method, wh):
    """The matrix one step of `method` applies to (x, v) on x'' = -x at a step of wh seconds."""
    if method in TIER9:
        pull = lambda u, w, t: -u  # noqa: E731, the unit spring's acceleration
        first = linear.scheme(method, pull, 1.0, 0.0, 0.0, wh)
        second = linear.scheme(method, pull, 0.0, 1.0, 0.0, wh)
        return ((first[0], second[0]), (first[1], second[1]))
    step = integrators.phase_step(SPRING, method, wh)
    return integrators.step_jacobian(step, PhaseState([0.3], [0.2], 0.0))


@functools.lru_cache(maxsize=None)
def growth(method, wh):
    """The factor by which one step multiplies the size of an oscillation, at omega h = wh."""
    return _largest_root(step_matrix(method, wh))


@functools.lru_cache(maxsize=None)
def boris_growth(omega_dt):
    """|v'| / |v| after one Boris step of a charge circling in a uniform B, no E, at Omega dt."""
    charge, mass = Quantity(1.0, COULOMB), Quantity(1.0, KILOGRAM)
    field = Quantity(1.0, TESLA)  # Omega = q B / m = 1 rad/s
    v = Vector2(Quantity(1.0, METRE_PER_SECOND), Quantity(0.0, METRE_PER_SECOND))
    electric = Vector2(
        Quantity(0.0, METRE_PER_SECOND * TESLA), Quantity(0.0, METRE_PER_SECOND * TESLA)
    )
    turned = lorentz.boris_velocity(v, charge, mass, electric, field, Quantity(omega_dt, SECOND))
    return math.hypot(turned[0].value, turned[1].value)


def stability_numbers():
    """The factors the text quotes: at omega h = 1, 2.1 and 2.9, each method's growth."""
    return {m: [growth(m, w) for w in (1.0, 2.1, 2.9)] for m in TIER9 + TIER10}


def stability():
    """Growth per step against omega h for the engine's integrators on an oscillation."""
    xs = [k / 40.0 for k in range(1, 141)]
    frame = Frame(76, 30, 440, 240, (0, 3.5), (0.5, 2.5))
    body = [
        frame.axes(
            ticks(0, 3.5, 0.5, digits=1), ticks(0.5, 2.5, 0.5, digits=1), "ω h", "growth per step"
        )
    ]
    marks = []
    for method in TIER9 + TIER10:
        if method == "symplectic euler":  # drawn under Verlet's line, the two being equal
            continue
        marks.append(line(frame, [(x, growth(method, x)) for x in xs], INKS[method], 2.0))
    boris = [(x, boris_growth(x)) for x in xs[::8]]
    marks.append(dots(frame, boris, SERIES[5], 3.0))
    body.append(clipped(frame, "appb-stability", "".join(marks)))
    for limit, words in ((2.0, "ω h = 2"), (2.0 * math.sqrt(2.0), "2√2")):
        body.append(
            segment(
                frame.x(limit),
                frame.top,
                frame.x(limit),
                frame.top + frame.height,
                "ink-3",
                1.0,
                "3 3",
            )
        )
        body.append(text(frame.x(limit) + 4, frame.top + 14, words, "start", "ink-3", 10))
    body.append(key(92, 322, [
        ("refuse", "forward Euler: √(1 + ω²h²), above 1 at every step"),
        ("range", "symplectic Euler and velocity Verlet: 1 up to ω h = 2"),
        (SERIES[4], "classical Runge–Kutta: below 1, a slow decay, up to 2√2"),
        ("truth", "implicit midpoint: 1 at every step"),
        (SERIES[5], "Boris's turn of a velocity (dots): 1 at every step"),
    ]))  # fmt: skip
    return svg(560, 420, "Growth of an oscillation per step against omega h", "".join(body))


COUNTS = (8, 16, 32, 64, 128, 256, 512, 1024, 2048, 4096)


@functools.lru_cache(maxsize=None)
def miss(method, steps):
    """|(x, v) - (1, 0)| after one period of x'' = -x from (1, 0), in `steps` steps."""
    h = 2.0 * math.pi / steps
    if method in TIER9:
        pull = lambda u, w, t: -u  # noqa: E731
        x, v = 1.0, 0.0
        for _ in range(steps):
            x, v = linear.scheme(method, pull, x, v, 0.0, h)
        return math.hypot(x - 1.0, v)
    step = integrators.phase_step(SPRING, method, h)
    z = PhaseState([1.0], [0.0], 0.0)
    for _ in range(steps):
        z = step(z)
    return math.hypot(z.q[0] - 1.0, z.p[0])


def slope(method, low=256, high=1024):
    """The order the misses show: log2 of the ratio of the misses at `low` and at `high` steps,
    halved, since the steps differ by a factor of 4."""
    return math.log2(miss(method, low) / miss(method, high)) / 2.0


def convergence():
    """The miss after one period against the steps per period, on log scales."""
    frame = Frame(76, 30, 440, 240, (6, 6000), (1e-14, 10), xlog=True, ylog=True)
    body = [
        frame.axes(
            [(n, str(n)) for n in (8, 64, 512, 4096)],
            decades(-14, 1, 2),
            "steps per period, N",
            "miss after one period",
        )
    ]
    marks = []
    # Symplectic Euler's miss equals Verlet's after whole periods, so it is drawn last, thinner
    # and dashed, with small dots, to show the green line over Verlet's.
    for method in sorted(TIER9 + TIER10, key=lambda m: m == "symplectic euler"):
        pts = [(n, miss(method, n)) for n in COUNTS]
        if method == "symplectic euler":
            marks.append(line(frame, pts, INKS[method], 1.2, "5 3"))
            marks.append(dots(frame, pts, INKS[method], 1.6))
        else:
            marks.append(line(frame, pts, INKS[method], 1.8))
            marks.append(dots(frame, pts, INKS[method], 2.8))
    body.append(clipped(frame, "appb-convergence", "".join(marks)))
    body.append(key(92, 322, [
        (INKS[m], f"{NAMES[m]}: slope −{slope(m):.2f}", "dash" if m == "symplectic euler" else "line")
        for m in TIER9 + TIER10
    ]))  # fmt: skip
    return svg(560, 420, "Error after one period against steps per period", "".join(body))


ANGLES = [k / 10.0 for k in range(1, 81)]


@functools.lru_cache(maxsize=None)
def sine_radius(x):
    """The radius of Tier 1's sin of the exact angle x rad."""
    return angles.sin(Quantity(x, DIMENSIONLESS)).radius


def sine():
    """The radius Tier 1's series gives sin x, against x, on a log scale."""
    frame = Frame(76, 30, 440, 220, (0, 8), (1e-17, 1e-12), ylog=True)
    body = [
        frame.axes(ticks(0, 8, 1, digits=0), decades(-17, -12), "angle x, rad", "radius of sin x")
    ]
    pts = [(x, sine_radius(x)) for x in ANGLES]
    marks = [line(frame, pts, "range", 2.0)]
    marks.append(line(frame, [(x, 2.0**-53 * math.sinh(x)) for x in ANGLES], "truth", 1.4, "4 3"))
    body.append(clipped(frame, "appb-sine", "".join(marks)))
    body.append(key(92, 300, [
        ("range", "the radius of angles.sin, its series summed in the engine's arithmetic"),
        ("truth", "u sinh x: the unit roundoff times the sum of the sizes of the terms"),
    ]))  # fmt: skip
    return svg(560, 360, "Radius of the sine against the angle", "".join(body))
