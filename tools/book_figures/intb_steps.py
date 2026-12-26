"""Interlude B, "Stepping a law": the figures drawn from the step sweeps of the general solver and from the arithmetic
of a difference quotient in binary64.

The runs (worlds/book/KEPLER_STEP_SWEEP and SPRING_STABILITY, each stepped by every rule the solver's action systems
provide) are reduced by part2_motion_runs.py into part2_motion_runs.json; a figure that shows a run reads that file
and computes nothing of the physics. The difference quotient is computed here in binary64, since it is arithmetic and
no law is stepped.

intb.py names these functions for {{svg:intb.NAME}}.
"""

import functools
import json
import math
from pathlib import Path

from book_figures.ch0_marks import SERIES, Frame, clipped, decades, dots, key, line, svg, text, ticks

RUNS = Path(__file__).with_name("part2_motion_runs.json")
BLUE, PINK, GREEN, AMBER = SERIES[0], SERIES[1], SERIES[2], SERIES[3]
INKS = {"forward-euler": AMBER, "stormer-verlet": BLUE, "implicit-midpoint": GREEN, "rk4": PINK}
NAMES = {"forward-euler": "Euler", "stormer-verlet": "Störmer–Verlet", "implicit-midpoint": "implicit midpoint",
         "rk4": "Runge–Kutta 4"}  # fmt: skip
GM, R0 = 66.743, 10.0  # the quotient's potential, phi = -GM/r, at r = 10 m


@functools.lru_cache(maxsize=None)
def runs():
    return json.loads(RUNS.read_text())


def kepler():
    return runs()["KEPLER_STEP_SWEEP"]


def spring():
    return runs()["SPRING_STABILITY"]


# --- the difference quotient: truncation and rounding ------------------------------------------------------------


def quotient_rows():
    """(h, |error|) of (phi(r + h) - phi(r))/h against GM/r², in binary64, h from 1 to 1e-16 m."""
    phi = lambda r: -GM / r  # noqa: E731
    exact = GM / R0**2
    out = []
    for k in range(0, 65):
        h = 10.0 ** (-k / 4)
        q = (phi(R0 + h) - phi(R0)) / h
        out.append((h, abs(q - exact)))
    return out


def best_quotient():
    rows = [r for r in quotient_rows() if r[1] > 0]
    return min(rows, key=lambda r: r[1])


def quotient_errors():
    """The error of the forward quotient for the slope of -GM/r at 10 m, against h, with the truncation bound GM h/r³
    and the rounding estimate 2 u |phi|/h, u = 2^-53."""
    u = 2.0**-53
    frame = Frame(84, 24, 480, 250, (1e-16, 1), (1e-12, 1), xlog=True, ylog=True)
    body = [frame.axes(decades(-16, 0, 2), decades(-12, 0, 2), "step h, in metres", "error of the quotient, m/s²")]
    rows = [(h, e) for h, e in quotient_rows() if e > 0]
    trunc = [(h, GM * h / R0**3) for h in [10.0 ** (-k / 4) for k in range(0, 65)] if GM * h / R0**3 > 1e-12]
    rnd = [(h, 2 * u * (GM / R0) / h) for h in [10.0 ** (-k / 4) for k in range(0, 65)] if 2 * u * (GM / R0) / h < 1]
    body.append(clipped(frame, "intb-quotient", line(frame, trunc, PINK, 1.4, "5 4") + line(frame, rnd, BLUE, 1.4, "5 4")))
    body.append(dots(frame, rows, "ink-1", 2.6))
    body.append(key(100, 222, [(PINK, "truncation, G M h/r³", "dash"), (BLUE, "rounding, 2u|φ|/h", "dash"),
                               ("ink-1", "error in binary64", "dot")]))  # fmt: skip
    return svg(600, 320, "The two errors of a difference quotient against the step", "".join(body))


# --- the Kepler sweep -------------------------------------------------------------------------------------------


def kepler_paths():
    """The first orbit at 100 steps an orbit by each rule, and the exact ellipse."""
    e = kepler()["energy"]
    frame = Frame(60, 20, 360, 300, (-2.2, 1.4), (-1.5, 1.5))
    body = [frame.axes(ticks(-2, 1, 1), ticks(-1, 1, 1), "x, in metres", "y, in metres")]
    a, ecc = 1.0, 0.5
    b = a * math.sqrt(1 - ecc * ecc)
    ellipse = [(-a * ecc + a * math.cos(s), b * math.sin(s)) for s in [2 * math.pi * k / 240 for k in range(241)]]
    body.append(line(frame, ellipse, "ink-3", 3.0))
    pieces = []
    for method in ("forward-euler", "stormer-verlet", "implicit-midpoint", "rk4"):
        series = e[f"{method} 100"]
        pts = [(x, y) for t, x, y in zip(series["t"], series["x"], series["y"]) if t <= 2 * math.pi + 1e-9]
        pieces.append(line(frame, pts, INKS[method], 1.4))
    body.append(
        f'<clipPath id="clip-intb-paths"><rect x="{frame.left:.1f}" y="{frame.top:.1f}" width="{frame.width:.1f}" '
        f'height="{frame.height:.1f}"/></clipPath><g clip-path="url(#clip-intb-paths)">{"".join(pieces)}</g>'
    )
    body.append(dots(frame, [(0, 0)], "ink-1", 3.0))
    body.append(key(440, 60, [("ink-3", "the ellipse")] + [(INKS[m], NAMES[m]) for m in INKS]))
    return svg(640, 360, "One orbit of the ellipse at 100 steps by four rules", "".join(body))


def convergence():
    """The miss of the start after one orbit against the step, for each rule, with lines of slope 1, 2 and 4."""
    k = kepler()
    frame = Frame(84, 24, 470, 270, (3e-4, 0.4), (1e-8, 20), xlog=True, ylog=True)
    xt = [(1e-3, "10⁻³"), (1e-2, "10⁻²"), (1e-1, "10⁻¹")]
    body = [frame.axes(xt, decades(-8, 1, 1), "step h, in seconds (an orbit is 2π s)", "miss after one orbit, m")]
    for method in ("forward-euler", "stormer-verlet", "implicit-midpoint", "rk4"):
        pts = [(r["h"], r["miss"]) for r in k["rows"][method]]
        body.append(line(frame, pts, INKS[method], 1.2))
        body.append(dots(frame, pts, INKS[method], 3.2))
    guides = ""
    for p, (h0, m0) in ((1, (3e-4, 0.6)), (2, (3e-4, 1e-4)), (4, (0.02, 2e-6))):
        h1 = 0.4 if p < 4 else 0.2
        guides += line(frame, [(h0, m0), (h1, m0 * (h1 / h0) ** p)], "ink-3", 0.9, "3 3")
    body.append(clipped(frame, "intb-convergence", guides))
    body.append(text(frame.x(3.4e-4), frame.y(0.75), "slope 1", "start", "ink-3", 10))
    body.append(text(frame.x(3.4e-4), frame.y(1.6e-4), "slope 2", "start", "ink-3", 10))
    body.append(text(frame.x(0.022), frame.y(1.2e-6), "slope 4", "start", "ink-3", 10))
    body.append(key(96, 225, [(INKS[m], NAMES[m], "dot") for m in INKS], step=15, size=10))
    return svg(600, 340, "The miss after one orbit against the step, on logarithmic axes, for four rules", "".join(body))


def energy_long():
    """The energy's change over a hundred orbits at 50 steps an orbit: the two symplectic rules and RK4."""
    k = kepler()["long"]
    frame = Frame(84, 24, 480, 250, (0, 100), (-0.06, 0.03))
    body = [frame.axes(ticks(0, 100, 20), ticks(-0.06, 0.03, 0.03, digits=2), "time, in orbits",
                       "energy less its start, J")]  # fmt: skip
    e0 = -0.5
    for method in ("stormer-verlet", "implicit-midpoint", "rk4"):
        series = k[method]
        pts = [(t / (2 * math.pi), E - e0) for t, E in zip(series["t"], series["E"])]
        body.append(line(frame, pts, INKS[method], 0.9))
    body.append(line(frame, [(0, 0), (100, 0)], "ink-3", 0.8))
    body.append(key(110, 220, [(INKS[m], NAMES[m]) for m in ("stormer-verlet", "implicit-midpoint", "rk4")]))
    return svg(600, 320, "The energy over a hundred orbits at fifty steps an orbit", "".join(body))


# --- stability ------------------------------------------------------------------------------------------------


def growth_theory(method, y):
    """The largest factor by which one step multiplies an oscillation of frequency omega, y = omega h."""
    if method == "forward-euler":
        return math.sqrt(1 + y * y)
    if method == "implicit-midpoint":
        return 1.0
    if method == "rk4":
        return math.sqrt(1 - y**6 / 72 + y**8 / 576)
    trace = 2 - y * y  # Störmer–Verlet: the roots of λ² − (2 − y²) λ + 1
    if abs(trace) <= 2:
        return 1.0
    return (abs(trace) + math.sqrt(trace * trace - 4)) / 2


def growth_run(row):
    """The factor per step read from a run of 40 steps: the largest size over steps 21 to 40 against the largest over
    steps 1 to 20, to the power 1/20, which is the factor itself for a size that grows or decays geometrically."""
    size = row["size"]
    return (max(size[21:41]) / max(size[1:21])) ** (1 / 20)


def stability():
    """The factor per step against omega h for each rule: the closed forms, and the factor read from the runs."""
    s = spring()
    frame = Frame(84, 24, 470, 250, (0, 3), (0.6, 2.4))
    body = [frame.axes(ticks(0, 3, 0.5), ticks(0.6, 2.4, 0.2, digits=1), "ω h", "factor per step")]
    for method in ("forward-euler", "stormer-verlet", "implicit-midpoint", "rk4"):
        curve = [(y, growth_theory(method, y)) for y in [3 * k / 600 for k in range(601)]]
        curve = [(y, g) for y, g in curve if g <= 2.6]
        body.append(clipped(frame, f"intb-stability-{method}", line(frame, curve, INKS[method], 1.4)))
        pts = [(r["omega_h"], growth_run(r)) for r in s["rows"][method] if "size" in r]
        pts = [(y, g) for y, g in pts if g <= 2.4]
        body.append(dots(frame, pts, INKS[method], 3.4, hollow=True))
    body.append(line(frame, [(0, 1), (3, 1)], "ink-3", 0.8, "4 3"))
    body.append(key(110, 60, [(INKS[m], NAMES[m]) for m in INKS]))
    return svg(600, 320, "The factor by which one step multiplies an oscillation, against omega h", "".join(body))
