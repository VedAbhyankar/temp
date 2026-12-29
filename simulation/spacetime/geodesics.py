"""Geodesics of any metric, integrated in pure Python: bodies and light on the geometry the sources make.

`run` integrates one geodesic of a `Metric` (physics.relativity.general.spacetime) by classical RK4 in pure Python,
and `AdaptiveGeodesic` integrates by Dormand-Prince 5(4) with embedded step control. The truncation error is estimated
apart by step doubling or tolerance reduction (A15b.4). The checks below read the runs:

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

C = 299792458.0
RK4_ORDER = 4

# Dormand-Prince 5(4) Butcher tableau (Hairer, Norsett and Wanner, Solving ODEs I, section II.5)
_DA = (
    (),
    (1.0 / 5.0,),
    (3.0 / 40.0, 9.0 / 40.0),
    (44.0 / 45.0, -56.0 / 15.0, 32.0 / 9.0),
    (19372.0 / 6561.0, -25360.0 / 2187.0, 64448.0 / 6561.0, -212.0 / 729.0),
    (9017.0 / 3168.0, -355.0 / 33.0, 46732.0 / 5247.0, 49.0 / 176.0, -5103.0 / 18656.0),
    (35.0 / 384.0, 0.0, 500.0 / 1113.0, 125.0 / 192.0, -2187.0 / 6784.0, 11.0 / 84.0),
)
_DE = (
    71.0 / 57600.0,
    0.0,
    -71.0 / 16695.0,
    71.0 / 1920.0,
    -17253.0 / 339200.0,
    22.0 / 525.0,
    -1.0 / 40.0,
)


class _PyBuilder:
    """Common-subexpression straight-line compiler turning symbolic expressions into one Python function."""

    def __init__(self, inputs):
        self.lines = []
        self.made = {}
        self.cache = {}
        self.env = {}
        for idx, name in enumerate(inputs):
            var = f"v{len(self.lines)}"
            self.lines.append(f"{var} = s[{idx}]")
            self.env[name] = var

    def emit(self, key, expr_str):
        var = self.made.get(key)
        if var is None:
            var = f"v{len(self.lines)}"
            self.made[key] = var
            self.lines.append(f"{var} = {expr_str}")
        return var

    def const(self, r):
        p, q = r
        val = p / q
        return self.emit(("k", val), repr(val))

    def add(self, a, b):
        if a > b:
            a, b = b, a
        return self.emit(("add", a, b), f"{a} + {b}")

    def sub(self, a, b):
        return self.emit(("sub", a, b), f"{a} - {b}")

    def mul(self, a, b):
        if a > b:
            a, b = b, a
        return self.emit(("mul", a, b), f"{a} * {b}")

    def div(self, a, b):
        return self.emit(("div", a, b), f"{a} / {b}")

    def neg(self, a):
        return self.emit(("neg", a), f"-{a}")

    def total(self, values):
        out = values[0]
        for v in values[1:]:
            out = self.add(out, v)
        return out

    def value(self, e):
        found = self.cache.get(e)
        if found is not None:
            return found
        if e == S.ZERO:
            found = self.const(S.ZERO_R)
        else:
            plus, minus = [], []
            for coef, mono in e[1]:
                size = (abs(coef[0]), coef[1])
                term = self._monomial(size, mono)
                (plus if coef[0] > 0 else minus).append(term)
            if plus:
                found = self.total(plus)
                for m in minus:
                    found = self.sub(found, m)
            else:
                found = self.neg(self.total(minus))
        self.cache[e] = found
        return found

    def _monomial(self, coef, mono):
        factors = [self._factor(base, exp) for base, exp in mono]
        if not factors:
            return self.const(coef)
        out = factors[0]
        for f in factors[1:]:
            out = self.mul(out, f)
        if coef != S.ONE_R:
            if coef[0] == 1 and coef[1] > 1:
                return self.div(out, self.const((coef[1], 1)))
            out = self.mul(self.const(coef), out)
        return out

    def _base(self, base):
        if base[0] == "var":
            return self.env[base[1]]
        if base[0] == "sum":
            return self.value(base)
        arg = self.value(base[2])
        op = base[1]
        return self.emit((op, arg), f"{op}({arg})")

    def _int_pow(self, b, n):
        if n == 0:
            return self.const(S.ONE_R)
        if n == 1:
            return b
        if n % 2 == 0:
            half = self._int_pow(b, n // 2)
            return self.emit(("sqr", half), f"{half} * {half}")
        return self.mul(self._int_pow(b, n - 1), b)

    def _factor(self, base, exponent):
        b = self._base(base)
        p, q = exponent
        if q == 2:
            b = self.emit(("sqrt", b), f"sqrt({b})")
        elif q != 1:
            return self.emit(("pow", b, p, q), f"pow({b}, {p / q!r})")
        out = self._int_pow(b, abs(p))
        return self.div(self.const(S.ONE_R), out) if p < 0 else out

    def finish(self, outputs, name="rates"):
        head = (
            f"def {name}(s, sqrt=sqrt, sin=sin, cos=cos, tan=tan, atan=atan, "
            f"sinh=sinh, cosh=cosh, tanh=tanh, exp=exp, log=log, pow=pow):"
        )
        body = ["    " + line for line in self.lines]
        ret = "    return [" + ", ".join(outputs) + "]"
        ns = {
            "sqrt": math.sqrt,
            "sin": math.sin,
            "cos": math.cos,
            "tan": math.tan,
            "atan": math.atan,
            "sinh": math.sinh,
            "cosh": math.cosh,
            "tanh": math.tanh,
            "exp": math.exp,
            "log": math.log,
            "pow": math.pow,
        }
        exec(compile("\n".join([head] + body + [ret]), f"<geodesic {name}>", "exec"), ns)
        return ns[name]


def compile_geodesic_rates(metric):
    """Compile geodesic rates (v^mu, -Gamma^mu_ab v^a v^b) of `metric` into a pure-Python callable."""
    bound = metric.bound(metric.parameters) if metric.parameters else metric
    ren = {x: S.variable(f"q{i}") for i, x in enumerate(bound.coordinates)}
    vel = [f"v{i}" for i in range(4)]
    acc = [S.substitute(a, ren) for a in bound.geodesic_accelerations(vel)]
    builder = _PyBuilder([f"q{i}" for i in range(4)] + vel)
    for aux_name, (e, _) in bound.auxiliary.items():
        builder.env[aux_name] = builder.value(S.substitute(e, ren))
    outputs = [builder.env[v] for v in vel] + [builder.value(a) for a in acc]
    return builder.finish(outputs, name="geodesic_rates")


def compile_hamilton_rates(metric):
    """Compile Hamiltonian geodesic rates (dx^mu/dlambda, dp_mu/dlambda) of `metric` into a pure-Python callable."""
    bound = metric.bound(metric.parameters) if metric.parameters else metric
    ren = {x: S.variable(f"q{i}") for i, x in enumerate(bound.coordinates)}
    mom = [f"p{i}" for i in range(4)]
    dx, dp = bound.hamilton_equations(mom)
    builder = _PyBuilder([f"q{i}" for i in range(4)] + mom)
    for aux_name, (e, _) in bound.auxiliary.items():
        builder.env[aux_name] = builder.value(S.substitute(e, ren))
    outputs = [builder.value(S.substitute(e, ren)) for e in dx + dp]
    return builder.finish(outputs, name="hamilton_rates")


def rk4_integrate(rates, start, h, steps):
    """Classical RK4 for an 8-component ODE system y' = rates(y) over `steps` steps of size `h`.

    Returns (failed_step, states): failed_step is 0 on success or 1-based step index where a non-finite state or
    singularity occurred; states is the list of 8-element float lists after each step.
    """
    y = [float(v) for v in start]
    half_h = 0.5 * h
    sixth_h = h / 6.0
    out = []
    isfinite = math.isfinite
    for i in range(steps):
        try:
            k1 = rates(y)
            t1 = [y[j] + half_h * k1[j] for j in range(8)]
            k2 = rates(t1)
            t2 = [y[j] + half_h * k2[j] for j in range(8)]
            k3 = rates(t2)
            t3 = [y[j] + h * k3[j] for j in range(8)]
            k4 = rates(t3)
        except (ZeroDivisionError, ValueError, OverflowError):
            return i + 1, out
        y = [y[j] + sixth_h * (k1[j] + 2.0 * k2[j] + 2.0 * k3[j] + k4[j]) for j in range(8)]
        if not all(isfinite(v) for v in y):
            return i + 1, out
        out.append(y)
    return 0, out


def dopri54(rates, start, h0, lam_end, rtol=1e-12, atol=0.0, cap=2_000_000):
    """Dormand-Prince 5(4) adaptive integration of y' = rates(y) on [0, lam_end].

    Returns (status, rows) where each row is [lam, y0, ..., y7]. On success status == len(rows); on a non-finite
    state or coordinate singularity, status == -len(rows) - 1 and rows holds all accepted steps prior to failure.
    """
    y = [float(v) for v in start]
    h = float(h0)
    lam = 0.0
    rows = []
    isfinite = math.isfinite
    try:
        k0 = rates(y)
    except (ZeroDivisionError, ValueError, OverflowError):
        return -1, rows
    if not all(isfinite(v) for v in k0):
        return -1, rows

    a10 = _DA[1][0]
    a20, a21 = _DA[2]
    a30, a31, a32 = _DA[3]
    a40, a41, a42, a43 = _DA[4]
    a50, a51, a52, a53, a54 = _DA[5]
    a60, _, a62, a63, a64, a65 = _DA[6]
    e0, _, e2, e3, e4, e5, e6 = _DE

    while lam < lam_end and len(rows) < cap:
        if lam + h > lam_end:
            h = lam_end - lam
        if h <= 0.0 or lam + h == lam:
            return -len(rows) - 1, rows
        try:
            k1 = rates([y[j] + h * a10 * k0[j] for j in range(8)])
            k2 = rates([y[j] + h * (a20 * k0[j] + a21 * k1[j]) for j in range(8)])
            k3 = rates([y[j] + h * (a30 * k0[j] + a31 * k1[j] + a32 * k2[j]) for j in range(8)])
            k4 = rates([y[j] + h * (a40 * k0[j] + a41 * k1[j] + a42 * k2[j] + a43 * k3[j]) for j in range(8)])
            k5 = rates([y[j] + h * (a50 * k0[j] + a51 * k1[j] + a52 * k2[j] + a53 * k3[j] + a54 * k4[j])
                        for j in range(8)])
            yn = [y[j] + h * (a60 * k0[j] + a62 * k2[j] + a63 * k3[j] + a64 * k4[j] + a65 * k5[j])
                  for j in range(8)]
            k6 = rates(yn)
        except (ZeroDivisionError, ValueError, OverflowError):
            return -len(rows) - 1, rows

        err = 0.0
        bad = False
        for j in range(8):
            yj, ynj = y[j], yn[j]
            if not (isfinite(ynj) and isfinite(k6[j])):
                bad = True
                break
            ej = h * (e0 * k0[j] + e2 * k2[j] + e3 * k3[j] + e4 * k4[j] + e5 * k5[j] + e6 * k6[j])
            if not isfinite(ej):
                bad = True
                break
            if ej != 0.0:
                sc = atol + rtol * (abs(yj) if abs(yj) >= abs(ynj) else abs(ynj))
                ratio = math.inf if sc == 0.0 else abs(ej) / sc
                if ratio > err:
                    err = ratio
        if bad or math.isnan(err):
            return -len(rows) - 1, rows
        if err <= 1.0:
            lam += h
            y = yn
            k0 = k6
            rows.append([lam, *y])
        if err > 0.0:
            fac = 0.9 * (err ** -0.2)
            if fac > 5.0:
                fac = 5.0
            elif fac < 0.2:
                fac = 0.2
        else:
            fac = 5.0
        h *= fac
    return len(rows), rows


class _GeodesicKernel:
    """Pure-Python geodesic kernel holding compiled rates, RK4, and Dormand-Prince 5(4) steppers."""

    def __init__(self, rates):
        self.rates = rates

    def rk4(self, start, h, steps):
        return rk4_integrate(self.rates, start, h, steps)

    def dopri(self, start, h0, lam_end, rtol=1e-12, atol=0.0, cap=2_000_000):
        return dopri54(self.rates, start, h0, lam_end, rtol, atol, cap)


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
    """One geodesic: start = (x^0..x^3, v^0..v^3), h the step in lambda, `steps` steps, integrated in pure Python."""
    if backend in ("float", "python"):
        return FloatGeodesic(metric, start, h, steps)
    raise ValueError(f"unsupported geodesic backend {backend!r}; use 'float' or 'python'")


_KERNELS = {}


def float_kernel(metric):
    """The pure-Python geodesic kernel of `metric`, compiled once per metric."""
    key = (metric.name, tuple(sorted(metric.parameters.items())), id(metric) if not metric.parameters else 0)
    found = _KERNELS.get(key)
    if found is None:
        found = _GeodesicKernel(compile_geodesic_rates(metric))
        _KERNELS[key] = found
    return found


class AdaptiveGeodesic:
    """A run of the geodesic rates by Dormand-Prince 5(4), the step chosen by the embedded error estimate against
    rtol (the error a step admits, relative to each value). The error of a result is estimated by the change when
    rtol falls by a factor 32 (a 5th-order method's global error scales as rtol: an estimate, labelled)."""

    def __init__(self, metric, start, lam_end, rtol=1e-12, cap=2_000_000):
        kernel = float_kernel(metric)
        status, rows = kernel.dopri(start, lam_end * 1e-6, lam_end, rtol, 0.0, cap)
        if status < 0:
            raise ArithmeticError(f"the geodesic's state is not a number after row {-status - 1}")
        self.lam = [0.0] + [row[0] for row in rows]
        self.x = [list(start[:4])] + [row[1:5] for row in rows]
        self.v = [list(start[4:])] + [row[5:9] for row in rows]
        self.width = None


class FloatGeodesic:
    """A run of the pure-Python RK4 geodesic kernel: lambda, x and v at each step, and the range of g v v along it."""

    def __init__(self, metric, start, h, steps):
        kernel = float_kernel(metric)
        failed, states = kernel.rk4(start, h, steps)
        if failed:
            raise ArithmeticError(f"the geodesic's state is not a number after step {failed} (a horizon or a "
                                  "coordinate singularity reached)")
        self.lam = [h * k for k in range(steps + 1)]
        self.x = [list(start[:4])] + [st[:4] for st in states]
        self.v = [list(start[4:])] + [st[4:] for st in states]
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
