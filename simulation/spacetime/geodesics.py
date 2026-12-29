"""Geodesics of any metric, run by the emit stage: bodies and light on the geometry the sources make.

`run` integrates one geodesic of a `Metric` (physics.relativity.general.spacetime) by the emitted RK4 step in C,
every value an enclosure of the discrete step's exact value (rounding enclosed; the step's truncation is estimated
apart by step doubling, as A15b.4 labels it). The checks below read the runs:

- `perihelion_advance`: one radial period of a bound orbit from perihelion to perihelion; the angle beyond 2 pi.
- `deflection`: a ray from x = -D to x = +D past the mass at impact parameter b; the turn of its direction.
- `shapiro_delay`: the coordinate time of a ray from one radius to another, less the flat light time.

The interpolation of an event between two steps is the cubic through four steps (error O(h^4), Lagrange's
remainder), so the event's error is of the integrator's order.

Derivation: docs/notes/tier_notes/tier15b.md, "Geodesics of any metric".
"""

from __future__ import annotations

import math

from mathematics.analysis import symbolic as S
from simulation.language.codegen import emit_targets
from simulation.language.codegen.emit import emit_geodesic, geodesic_rates_program

C = 299792458.0
RK4_ORDER = 4


class Geodesic:
    """A run: lambda, the midpoints of x and v at each step, the widest enclosure of each, and the norm's drift."""

    def __init__(self, emitted, run):
        self.emitted = emitted
        self.lam = [0.5 * (s[-2] + s[-1]) for s in run.states]
        self.x = [[0.5 * (s[2 * i] + s[2 * i + 1]) for i in range(4)] for s in run.states]
        self.v = [[0.5 * (s[2 * i + 8] + s[2 * i + 9]) for i in range(4)] for s in run.states]
        self.width = [max(s[2 * i + 1] - s[2 * i] for s in run.states) for i in range(8)]
        norms = [o[16:18] for o in run.seen[1:]]
        self.norm_range = (min(n[0] for n in norms), max(n[1] for n in norms)) if norms else None
        self.names = emitted.observables
        self.seen = run.seen


def run(metric, start, h, steps, backend="float"):
    """One geodesic: start = (x^0..x^3, v^0..v^3), h the step in lambda, `steps` steps.

    backend "float": the emitted rates as C doubles in an RK4 loop (fast; rounding about 1e-16 of each value a step,
    below the step-doubling estimate in every check here). "emitted-c": the emitted step in interval arithmetic with
    Lohner's frame, each value an enclosure of the discrete step; over a long orbit the frame does not hold the shear
    and the enclosures widen (Mercury: 3e-6 rad in phi after one orbit), so the checks read the float run and give
    the enclosed run's width beside it."""
    if backend == "float":
        return FloatGeodesic(metric, start, h, steps)
    emitted = emit_geodesic(metric, h, start, steps, name=f"a geodesic of {metric.name}")
    return Geodesic(emitted, emit_targets.run(emitted, backend))


_KERNELS = {}


def float_kernel(metric):
    """The library of the metric's emitted rates in C doubles with the RK4 loop, built once a metric."""
    key = (metric.name, tuple(sorted(metric.parameters.items())), id(metric) if not metric.parameters else 0)
    found = _KERNELS.get(key)
    if found is None:
        import ctypes
        program = geodesic_rates_program(metric)
        text = ("#include <math.h>\n" + emit_targets.c_float_function("rates", program) + emit_targets.RK4_FLOAT
                + emit_targets.DOPRI_FLOAT)
        found = emit_targets.build_float_library(text)
        array = ctypes.POINTER(ctypes.c_double)
        found.rk4.argtypes = [array, ctypes.c_double, ctypes.c_long, array]
        found.dopri.argtypes = [array, ctypes.c_double, ctypes.c_double, ctypes.c_double, ctypes.c_double,
                                ctypes.c_long, array]
        found.dopri.restype = ctypes.c_long
        _KERNELS[key] = found
    return found


class AdaptiveGeodesic:
    """A run of the emitted rates by Dormand-Prince 5(4), the step chosen by the embedded error estimate against
    rtol (the error a step admits, relative to each value). The error of a result is estimated by the change when
    rtol falls by a factor 32 (a 5th-order method's global error scales as rtol: an estimate, labelled)."""

    def __init__(self, metric, start, lam_end, rtol=1e-12, cap=2_000_000):
        import ctypes
        lib = float_kernel(metric)
        y = (ctypes.c_double * 8)(*start)
        out = (ctypes.c_double * (9 * cap))()
        rows = lib.dopri(y, lam_end * 1e-6, lam_end, rtol, 0.0, cap, out)
        if rows < 0:
            raise ArithmeticError(f"the geodesic's state is not a number after row {-rows - 1}")
        flat = out[:9 * rows]
        self.lam = [0.0] + [flat[9 * k] for k in range(rows)]
        self.x = [list(start[:4])] + [flat[9 * k + 1:9 * k + 5] for k in range(rows)]
        self.v = [list(start[4:])] + [flat[9 * k + 5:9 * k + 9] for k in range(rows)]
        self.width = None


class FloatGeodesic:
    """A run of the float kernel: lambda, x and v at each step, and the range of g v v along it."""

    def __init__(self, metric, start, h, steps):
        import ctypes
        lib = float_kernel(metric)
        y = (ctypes.c_double * 8)(*start)
        out = (ctypes.c_double * (8 * steps))()
        failed = lib.rk4(y, h, steps, out)
        if failed:
            raise ArithmeticError(f"the geodesic's state is not a number after step {failed} (a horizon or a "
                                  "coordinate singularity reached)")
        flat = list(out)
        self.lam = [h * k for k in range(steps + 1)]
        self.x = [list(start[:4])] + [flat[8 * k:8 * k + 4] for k in range(steps)]
        self.v = [list(start[4:])] + [flat[8 * k + 4:8 * k + 8] for k in range(steps)]
        bound = metric.bound(metric.parameters) if metric.parameters else metric
        norm = bound.norm([f"v{i}" for i in range(4)])
        names = bound.coordinates
        sample = range(0, steps + 1, max(1, steps // 200))
        values = [S.evaluate(norm, {**dict(zip(names, self.x[k])), **{f"v{i}": self.v[k][i] for i in range(4)}})
                  for k in sample]
        self.norm_range = (min(values), max(values))
        self.width = None


def _cubic_root(ts, ys):
    """The root of the cubic through four points (ts, ys) between ts[1] and ts[2], by bisection on the cubic."""

    def p(t):
        total = 0.0
        for i in range(4):
            term = ys[i]
            for j in range(4):
                if j != i:
                    term *= (t - ts[j]) / (ts[i] - ts[j])
            total += term
        return total

    lo, hi = ts[1], ts[2]
    plo = p(lo)
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if (p(mid) > 0.0) == (plo > 0.0):
            lo, plo = mid, p(mid)
        else:
            hi = mid
    return 0.5 * (lo + hi)


def _cubic_at(ts, ys, t):
    total = 0.0
    for i in range(4):
        term = ys[i]
        for j in range(4):
            if j != i:
                term *= (t - ts[j]) / (ts[i] - ts[j])
        total += term
    return total


def crossing(g, values, after=1, rising=True):
    """lambda of the first step k >= after where `values` (a list per step) passes 0 upward (or downward), placed by
    the cubic through steps k-2..k+1."""
    for k in range(max(after, 2), len(values) - 1):
        a, b = values[k - 1], values[k]
        if (a < 0.0 <= b) if rising else (a > 0.0 >= b):
            idx = [k - 2, k - 1, k, k + 1]
            return _cubic_root([g.lam[i] for i in idx], [values[i] for i in idx]), idx
    return None, None


# ---- the circular-orbit data of a static spherical metric, read from its components --------------------------------


def _static_parts(metric):
    """A(r) = -g_00, B(r) = g_rr, C(r) = g_phiphi at theta = pi/2, as float functions of r (the parameters put in)."""
    bound = metric.bound(metric.parameters)
    half_pi = {"theta": S.number(math.pi / 2)}
    parts = [S.substitute(e, half_pi) for e in (S.negate(bound.g[0][0]), bound.g[1][1], bound.g[3][3])]
    return [lambda r, e=e: S.evaluate(e, {"r": r}) for e in parts]


def turning_point_orbit(metric, r_peri, r_apo):
    """(E, L) of the bound geodesic with turning points r_peri and r_apo of a static spherical metric, and the start
    at perihelion. From g v v = -1: B (v^r)^2 = E^2/A - L^2/C - 1, which is 0 at both turning points: two linear
    equations in E^2 and L^2."""
    A, _, Cf = _static_parts(metric)
    a1, c1, a2, c2 = 1 / A(r_peri), 1 / Cf(r_peri), 1 / A(r_apo), 1 / Cf(r_apo)
    det = -a1 * c2 + a2 * c1
    e2 = (-c2 + c1) / det
    l2 = (a1 - a2) / det
    E, L = math.sqrt(e2), math.sqrt(l2)
    start = [0.0, r_peri, math.pi / 2, 0.0, E / A(r_peri), 0.0, 0.0, L / Cf(r_peri)]
    return E, L, start


def perihelion_advance(metric, r_peri, r_apo, steps_per_orbit):
    """(advance per orbit in radians, the anomalistic period in coordinate time t = x^0 / c, the Geodesic): from one
    perihelion to the next of the geodesic with turning points r_peri, r_apo."""
    _, _, start = turning_point_orbit(metric, r_peri, r_apo)
    gm = metric.parameters["m"] * C * C
    a = 0.5 * (r_peri + r_apo)
    lam_orbit = C * 2 * math.pi * math.sqrt(a ** 3 / gm)  # Kepler's period times c: lambda = c tau to O(m/a)
    h = lam_orbit / steps_per_orbit
    g = run(metric, start, h, int(steps_per_orbit * 1.08))
    vr = [v[1] for v in g.v]
    lam, idx = crossing(g, vr, after=steps_per_orbit // 2, rising=True)
    if lam is None:
        raise ArithmeticError("no second perihelion within the run")
    ts = [g.lam[i] for i in idx]
    phi = _cubic_at(ts, [g.x[i][3] for i in idx], lam)
    t = _cubic_at(ts, [g.x[i][0] for i in idx], lam) / C
    return phi - 2 * math.pi, t, g


def deflection(metric, b, distance, rtol=1e-12):
    """The turn of a ray's direction, in radians, from x = -D to x = +D past a mass at the origin at impact parameter
    b, run in the equatorial plane of a static spherical metric. The bending beyond the run's ends is added at first
    order, 2 m/b (1 - |x|/sqrt(x^2 + b^2)) at each end (the straight-line integral of the transverse pull): its own
    error is of order (m/b)^2 and (m/b)(b/D)^2."""
    A, B, Cf = _static_parts(metric)
    r0 = math.hypot(distance, b)
    phi0 = math.atan2(b, -distance)
    vr, vphi = math.cos(phi0), -math.sin(phi0) / r0  # +x along r-hat and phi-hat (coordinate components)
    v0 = math.sqrt((B(r0) * vr * vr + Cf(r0) * vphi * vphi) / A(r0))  # the null condition g v v = 0
    g = AdaptiveGeodesic(metric, [0.0, r0, math.pi / 2, phi0, v0, vr, 0.0, vphi], 2 * distance, rtol)
    (_, r, _, ph), (_, ur, _, uph) = g.x[-1], g.v[-1]
    dx, dy = ur * math.cos(ph) - r * uph * math.sin(ph), ur * math.sin(ph) + r * uph * math.cos(ph)
    m = metric.parameters["m"]
    x_end = r * math.cos(ph)
    tails = 2 * m / b * ((1 - distance / math.hypot(distance, b)) + (1 - x_end / math.hypot(x_end, b)))
    return -math.atan2(dy, dx) + tails, g


def step_doubling(f, n):
    """(f(n), the RK4 error estimate of f(n) from f(n/2)): (f(n) - f(n/2)) / (2^4 - 1) (Richardson; an estimate)."""
    fine, coarse = f(n), f(n // 2)
    return fine, (fine - coarse) / (2 ** RK4_ORDER - 1)
