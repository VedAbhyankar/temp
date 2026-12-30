"""Chapter 17 figures: Bernoulli's brachistochrone curve comparison and Liouville phase-space area."""

from __future__ import annotations

import functools
import math

from book_figures._late_plots import SERIES, plot_curves

G = 9.81


def _descent_time(pts: list[tuple[float, float]]) -> float:
    """Integrate ds / sqrt(2 g |y|) along a piecewise-linear path starting at (0, 0) with y <= 0."""
    total = 0.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        ds = math.hypot(x1 - x0, y1 - y0)
        d0 = max(0.0, -y0)
        d1 = max(0.0, -y1)
        if d0 < 1e-12 and d1 > 0.0:
            total += ds * math.sqrt(2.0 / (G * d1))
        else:
            v0 = math.sqrt(2.0 * G * d0)
            v1 = math.sqrt(2.0 * G * d1)
            avg_v = 0.5 * (v0 + v1)
            if avg_v > 1e-12:
                total += ds / avg_v
    return total


@functools.lru_cache(maxsize=None)
def brachistochrone_curves() -> str:
    """Compare descent times from (0, 0) to (pi, -2) for line, parabola, circular arc, and cycloid."""
    x_end, y_end = math.pi, -2.0
    n = 240
    # Cycloid: x = a*(theta - sin(theta)), y = -a*(1 - cos(theta)), a = 1, theta in [0, pi]
    cycloid = [(t - math.sin(t), -(1.0 - math.cos(t))) for t in (math.pi * i / n for i in range(n + 1))]
    t_cyc = math.pi * math.sqrt(1.0 / G)

    # Straight ramp
    line = [(x_end * i / n, y_end * i / n) for i in range(n + 1)]
    t_line = _descent_time(line)

    # Parabola y = -2 * (x / pi)^2
    parabola = [(x_end * i / n, y_end * (i / n) ** 2) for i in range(n + 1)]
    t_par = _descent_time(parabola)

    # Circular arc centered at (pi, 0) would have unequal radii; solve center (x_end, y_c) with R = -y_c?
    # Circle tangent to vertical at (0, 0) passes through (x_end, y_end): (x - R)^2 + y^2 = R^2
    # => x_end^2 - 2 R x_end + y_end^2 = 0 => R = (x_end^2 + y_end^2) / (2 x_end)
    rad = (x_end * x_end + y_end * y_end) / (2.0 * x_end)
    phi_end = math.atan2(-y_end, rad - x_end)
    circle = [
        (rad * (1.0 - math.cos(p)), -rad * math.sin(p))
        for p in (phi_end * i / n for i in range(n + 1))
    ]
    t_circ = _descent_time(circle)

    return plot_curves(
        "ch17-brachistochrone",
        "Descent from (0, 0) to (π, −2) under uniform gravity (g = 9.81 m/s²)",
        "horizontal position x (m)",
        "vertical position y (m)",
        [
            (f"Cycloid (exact t = {t_cyc:.3f} s)", cycloid, SERIES[0], None),
            (f"Circular arc (t = {t_circ:.3f} s)", circle, SERIES[2], "5 3"),
            (f"Straight ramp (t = {t_line:.3f} s)", line, SERIES[1], "2 2"),
            (f"Parabola (t = {t_par:.3f} s)", parabola, SERIES[6], "6 2 2 2"),
        ],
    )


def _verlet_pendulum(theta: float, p: float, dt: float, steps: int) -> tuple[float, float]:
    for _ in range(steps):
        p -= 0.5 * dt * math.sin(theta)
        theta += dt * p
        p -= 0.5 * dt * math.sin(theta)
    return theta, p


def _polygon_area(pts: list[tuple[float, float]]) -> float:
    acc = 0.0
    m = len(pts)
    for i in range(m):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % m]
        acc += x0 * y1 - x1 * y0
    return 0.5 * abs(acc)


@functools.lru_cache(maxsize=None)
def liouville_phase_area() -> str:
    """Evolve a boundary loop of initial states in the pendulum phase plane under symplectic Verlet."""
    per_side = 16
    q0, q1 = 0.9, 1.5
    p0, p1 = -0.35, 0.35
    loop: list[tuple[float, float]] = []
    for i in range(per_side):
        loop.append((q0 + (q1 - q0) * i / per_side, p0))
    for i in range(per_side):
        loop.append((q1, p0 + (p1 - p0) * i / per_side))
    for i in range(per_side):
        loop.append((q1 - (q1 - q0) * i / per_side, p1))
    for i in range(per_side):
        loop.append((q0, p1 - (p1 - p0) * i / per_side))

    dt = 0.02
    s1 = [_verlet_pendulum(q, p, dt, 60) for q, p in loop]
    s2 = [_verlet_pendulum(q, p, dt, 130) for q, p in loop]

    a0 = _polygon_area(loop)
    a1 = _polygon_area(s1)
    a2 = _polygon_area(s2)

    return plot_curves(
        "ch17-liouville-area",
        "Symplectic evolution of a nonlinear pendulum phase-space patch (Area A preserved)",
        "angle θ (rad)",
        "conjugate momentum p_θ",
        [
            (f"t = 0.0 s (A = {a0:.3f})", loop + [loop[0]], SERIES[6], "4 3"),
            (f"t = 1.2 s (A = {a1:.3f})", s1 + [s1[0]], SERIES[2], None),
            (f"t = 2.6 s (A = {a2:.3f})", s2 + [s2[0]], SERIES[0], None),
        ],
    )


@functools.lru_cache(maxsize=None)
def hamilton_jacobi_action() -> str:
    """Plot Hamilton's principal function S(t) and reduced action W(q) for a harmonic oscillator."""
    omega = 1.0
    m = 1.0
    q0 = 1.0
    n = 160
    t_max = 2.0 * math.pi
    pts_s = []
    pts_w = []
    pts_et = []
    for i in range(n + 1):
        t = t_max * i / n
        # q(t) = q0 cos(omega t), L = 1/2 m omega^2 q0^2 (sin^2 - cos^2) = -E cos(2 omega t)
        e_val = 0.5 * m * (omega * q0) ** 2
        s_val = -e_val * math.sin(2.0 * omega * t) / (2.0 * omega)
        # W(t) = int p dq = E t + S(t)
        w_val = e_val * t + s_val
        pts_s.append((t / math.pi, s_val))
        pts_w.append((t / math.pi, w_val))
        pts_et.append((t / math.pi, e_val * t))

    return plot_curves(
        "ch17-hamilton-jacobi",
        "Harmonic oscillator action S(t) = ∫ L dt, reduced action W = ∫ p dq, and E t (E = 0.5 J)",
        "time t / π (s)",
        "action (J·s)",
        [
            ("Reduced action W(t) = ∫ p dq", pts_w, SERIES[0], None),
            ("Linear phase E t", pts_et, SERIES[6], "4 3"),
            ("Hamilton's action S(t) = W − E t", pts_s, SERIES[1], None),
        ],
    )
