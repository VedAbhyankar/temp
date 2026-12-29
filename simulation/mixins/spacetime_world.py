"""The Scene's spacetime: give the masses, and the geometry, the geodesics and the clocks follow (Tier 15b, A15b.5).

A scene states `set_spacetime("general_relativity")`, its sources (`add_source`: a mass with an optional spin, charge
and radius), and the bodies and rays that move freely in their geometry (`add_geodesic_body`, `add_light_ray`). At
the first query the scene infers the metric by the tree of theories (weak_field.infer):

- one source: the exact solution, Kerr-Newman in Kerr-Schild coordinates (Schwarzschild, Kerr, Reissner-Nordstrom as
  its cases), centred on the source, the spin along the scene's z axis (A15b.5);
- several sources, |Phi|/c^2 <= 1e-2 at their surfaces: the weak field g = eta + h (the masses' potentials summed,
  their spins' gravitomagnetic h_0i), with the inverse to the same order, eta - h (model error (Phi/c^2)^2);
- several sources up to 0.1: the same metric with the second-order g_00 term -2 (Phi/c^2)^2 (PPN beta = 1; the
  sources' mutual terms of that order are left out and named);
- beyond: refused (E807): 3+1 numerical relativity is out of this engine's scope.

Each body or ray then follows the geodesic of that metric: Hamilton's equations of H = (1/2) g^mu_nu p_mu p_nu,
derived symbolically from the metric and emitted as C (simulation.language.emit.hamilton_program), stepped by
Dormand-Prince 5(4) at the relative tolerance `rtol`. The body is a path of the scene (A1.20) read at the scene's
clock t = x^0 / c: the coordinate time of the source's chart (for one source, the Kerr-Schild time, which differs from
Schwarzschild's by 2 m ln|r/2m - 1| / c, constant along a circular orbit). Its proper time tau = lambda / c is read
by `geodesic_reading`.

The sources sit still: a test body does not move them (A15b.6, the test-particle limit; its own field is of order
m_body / M of theirs).

Derivation: docs/notes/tier_notes/tier15b.md, "From the sources to the paths".
"""

from __future__ import annotations

import ctypes
import math

from mathematics.analysis import symbolic as S
from mathematics.core.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    Quantity,
)
from mathematics.geometry.vector import Vector2, Vector3
from physics.kinematics import curvilinear
from physics.relativity.general import solutions, weak_field
from physics.relativity.general.spacetime import Metric
from simulation.language.codegen import emit_targets
from simulation.language.codegen.emit_program import hamilton_program

C = 299792458.0
G = weak_field.G_NEWTON
COULOMB = 8.9875517923e9  # 1 / (4 pi eps0), N m^2 / C^2 (CODATA 2018)
THEORIES = ("general_relativity", "tree")   # the field equations evolved (default); the tree of known solutions


class SpacetimeError(ValueError):
    """A spacetime the scene cannot build or run, with its code (E803 to E808)."""

    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def _f(x):
    return float(getattr(x, "value", x))


def _vec(v, axes=3):
    comps = getattr(v, "components", v)
    out = [_f(c) for c in comps]
    return out + [0.0] * (axes - len(out))


def _vector(values, unit, axes):
    qs = [Quantity(x, unit) for x in values[:axes]]
    return Vector2(*qs) if axes == 2 else Vector3(*qs)


def linear_inverse(metric):
    """eta^mu_nu - h^mu_nu for g = eta + h (indices raised by eta): the inverse to first order in h (its error is of
    order h^2, the order the weak field leaves out)."""
    eta = (-1.0, 1.0, 1.0, 1.0)
    inv = [[S.ZERO] * 4 for _ in range(4)]
    for i in range(4):
        for j in range(4):
            h = metric.g[i][j] if i != j else S.subtract(metric.g[i][j], S.number(eta[i]))
            inv[i][j] = S.multiply(S.number(-eta[i] * eta[j]), h)
            if i == j:
                inv[i][j] = S.add(inv[i][j], S.number(eta[i]))
    return inv


_KERNELS = {}


def _kernel(metric, key):
    found = _KERNELS.get(key)
    if found is None:
        text = ("#include <math.h>\n" + emit_targets.c_float_function("rates", hamilton_program(metric))
                + emit_targets.DOPRI_FLOAT)
        found = emit_targets.build_float_library(text)
        array = ctypes.POINTER(ctypes.c_double)
        found.dopri.argtypes = [array, ctypes.c_double, ctypes.c_double, ctypes.c_double, ctypes.c_double,
                                ctypes.c_long, array]
        found.dopri.restype = ctypes.c_long
        _KERNELS[key] = found
    return found


class GeodesicTrack:
    """One body's or ray's geodesic, integrated as far as the scene's clock has asked: rows (lambda, x, p)."""

    CHUNK = 20000

    def __init__(self, world, name, start, null, rtol, offset):
        self.world, self.name, self.null, self.rtol, self.offset = world, name, null, rtol, offset
        self.rows = [[0.0] + list(start)]
        self.ended = ""

    def _extend(self, ct):
        lib = self.world.kernel()
        span = max(1.0, abs(self.rows[-1][1]) + 1.0)
        while self.rows[-1][1] < ct and not self.ended:
            last = self.rows[-1]
            y = (ctypes.c_double * 8)(*last[1:])
            out = (ctypes.c_double * (9 * self.CHUNK))()
            span = max(span, 2.0 * (ct - last[1]))
            n = lib.dopri(y, span * 1e-6, span, self.rtol, 0.0, self.CHUNK, out)
            if n < 0:
                self.ended = "the state is not a number: the singularity reached"
                n = -n - 1
            flat = out[:9 * n]
            for k in range(n):
                row = flat[9 * k:9 * k + 9]
                row[0] += last[0]
                inside = self.world.inside(row[2:5])
                if inside:
                    self.ended = inside
                    break
                self.rows.append(row)
            if n == 0:
                self.ended = self.ended or "no step accepted"

    def at(self, t):
        """(x, dx/dt, d2x/dt2, lambda) at the scene's clock t: the cubic through four rows in x^0 (Lagrange)."""
        ct = C * t
        self._extend(ct)
        rows = self.rows
        lo, hi = 0, len(rows) - 1
        if ct >= rows[-1][1]:
            k = max(0, len(rows) - 3)
        else:
            while hi - lo > 1:
                mid = (lo + hi) // 2
                if rows[mid][1] <= ct:
                    lo = mid
                else:
                    hi = mid
            k = lo
        idx = [min(max(i, 0), len(rows) - 1) for i in range(k - 1, k + 3)]
        idx = sorted(set(idx))
        xs = [rows[i][1] for i in idx]
        out = []
        for col in (2, 3, 4, 0):
            ys = [rows[i][col] for i in idx]
            out.append(_lagrange(xs, ys, ct))
        place = [out[0][0] + self.offset[0], out[1][0] + self.offset[1], out[2][0] + self.offset[2]]
        vel = [out[i][1] * C for i in range(3)]
        acc = [out[i][2] * C * C for i in range(3)]
        return place, vel, acc, out[3][0]


def _lagrange(xs, ys, x):
    """(value, first, second derivative) at x of the polynomial through (xs, ys) (up to four points)."""
    n = len(xs)
    if n == 1:
        return ys[0], 0.0, 0.0
    val = d1 = d2 = 0.0
    for i in range(n):
        others = [j for j in range(n) if j != i]
        den = math.prod(xs[i] - xs[j] for j in others)
        p = math.prod(x - xs[j] for j in others)
        s1 = sum(math.prod(x - xs[k] for k in others if k != q) for q in others)
        s2 = sum(math.prod(x - xs[k] for k in others if k not in (q, r)) for q in others for r in others if r != q)
        val += ys[i] * p / den
        d1 += ys[i] * s1 / den
        d2 += ys[i] * s2 / den
    return val, d1, d2


class SpacetimeMixin:
    """The scene's sources, its inferred metric, and the geodesics of its free bodies and rays (A15b.5, A15b.6)."""

    def set_spacetime(self, theory="general_relativity", rtol=1e-10):
        """general_relativity (the default): Einstein's equations evolved from the sources by the general solver
        (simulation/spacetime_evolved.py), the sources moving and merging. tree: the opt-in limit that picks a known
        metric by the tree of theories (Kerr-Newman for one source, the weak field for several) and holds the
        sources still (A15b.5, A15b.6); its model error is the tree's."""
        if theory not in THEORIES:
            raise SpacetimeError("E803", f"the theory {theory!r} gives no spacetime; write one of {THEORIES}")
        self._spacetime = {"theory": theory, "sources": [], "tracks": {}, "metric": None, "branch": None,
                           "why": "", "rtol": float(rtol)}

    def _space(self):
        found = getattr(self, "_spacetime", None)
        if found is None:
            raise SpacetimeError("E804", "a source or a geodesic needs the spacetime first: write `spacetime` with "
                                 "`theory general_relativity`")
        return found

    def add_source(self, name, mass, position, spin=0.0, charge=0.0, radius=0.0):
        space = self._space()
        if space["metric"] is not None:
            raise SpacetimeError("E805", f"the source {name!r} comes after the metric was built from the sources")
        m_kg = _f(mass)
        if m_kg <= 0.0:
            raise SpacetimeError("E806", f"the source {name!r} has mass {m_kg} kg: a source has a positive mass")
        place = _vec(position)
        m = G * m_kg / C ** 2
        a = _f(spin) / (m_kg * C) if _f(spin) else 0.0
        q = math.sqrt(G * COULOMB) * _f(charge) / C ** 2
        space["sources"].append({"name": name, "m": m, "a": a, "q": q, "radius": _f(radius), "place": place,
                                 "spin_vector": (0.0, 0.0, m * a), "mass": m_kg,
                                 "spin_si": (0.0, 0.0, _f(spin)), "charge": _f(charge)})
        if space["theory"] == "general_relativity":   # the solver: the source is a hole that moves by the equations
            k = len(space["sources"]) - 1
            return self.add_path(name, _evolved_path(self, ("hole", k), self.axes))
        return self.add_path(name, _at_rest(place, self.axes))

    def _evolved(self):
        """The general solver's run, built at the first query after every source and body is in."""
        space = self._space()
        if space.get("evolved") is None:
            from simulation.solvers.spacetime_evolved import Evolved, EvolvedError
            srcs = [{"name": s["name"], "mass": s["mass"], "place": s["place"], "spin_vector": s["spin_si"],
                     "charge": s["charge"], "radius": s["radius"]} for s in space["sources"]]
            if not srcs:
                raise SpacetimeError("E807", "the spacetime has no source: give a `source` with a mass")
            try:
                space["evolved"] = Evolved(srcs, space.setdefault("free", []))
            except EvolvedError as err:
                raise SpacetimeError(err.code, str(err)) from None
            space["metric"] = "evolved"
        return space["evolved"]

    def _build(self):
        space = self._space()
        if space["metric"] is not None:
            return space
        sources = space["sources"]
        if not sources:
            raise SpacetimeError("E807", "the spacetime has no source: give a `source` with a mass")
        try:
            branch, why, edge = weak_field.infer(sources)
        except ValueError as err:
            raise SpacetimeError("E807", str(err)) from None
        if branch == "exact":
            s = sources[0]
            horizon = None
            try:
                horizon = solutions.horizon(s["m"], s["a"], s["q"])
            except solutions.SourceError as err:
                raise SpacetimeError("E808", str(err)) from None
            metric = solutions.kerr_schild(s["m"], s["a"], s["q"])
            space.update(offset=tuple(s["place"]), inner=0.02 * horizon, key=("ks", s["m"], s["a"], s["q"]))
        else:
            metric = weak_field.metric([{**s, "place": tuple(s["place"])} for s in sources])
            if branch == "post_newtonian":
                phi = weak_field.potential(sources)
                metric.g[0][0] = S.subtract(metric.g[0][0], S.multiply(S.number(2), S.power(phi, 2)))
            metric = Metric(metric.name, metric.coordinates,
                            {(i, j): metric.g[i][j] for i in range(4) for j in range(i, 4) if metric.g[i][j] != S.ZERO},
                            inverse=None)
            metric._inverse = linear_inverse(metric)
            radius = min((s["radius"] for s in sources if s["radius"] > 0), default=0.0)
            space.update(offset=(0.0, 0.0, 0.0), inner=radius,
                         key=("weak", branch, tuple((s["m"], tuple(s["place"]), s["a"]) for s in sources)))
        space.update(metric=metric, branch=branch, why=why, edge=edge)
        return space

    def kernel(self):
        space = self._build()
        return _kernel(space["metric"], space["key"])

    @property
    def inner_stop(self):
        return self._build()["inner"]

    def inside(self, x):
        """Why the geodesic stops at the chart's x, or "": inside a source's surface (its field there is not the
        exterior one), or at the singularity's edge (r below 0.02 r_+ for one source)."""
        space = self._build()
        if space["branch"] == "exact":
            s = space["sources"][0]
            r = self.radius_of(x)
            if r < max(space["inner"], s["radius"]):
                return f"r = {r:.4g} m: below the source's surface or the singularity's edge"
            return ""
        for s in space["sources"]:
            if math.dist(x, s["place"]) < s["radius"]:
                return f"inside {s['name']}'s surface: its interior field is not the point source's (A15b.6)"
        return ""

    def radius_of(self, x):
        """The source's chart radius at the chart's x (the Kerr-Schild r for one source, the least distance to a
        source's centre for several)."""
        space = self._build()
        if space["branch"] == "exact":
            a = space["sources"][0]["a"]
            w = x[0] ** 2 + x[1] ** 2 + x[2] ** 2 - a * a
            return math.sqrt(0.5 * (w + math.sqrt(w * w + 4 * a * a * x[2] ** 2)))
        return min(math.dist(x, s["place"]) for s in space["sources"])

    def _start(self, place, beta_or_dir, null):
        space = self._build()
        off = space["offset"]
        x = [place[i] - off[i] for i in range(3)]
        g = space["metric"].components_at([0.0] + x)
        gm = [[e.mid for e in row] for row in g]
        d = beta_or_dir
        a = gm[0][0]
        b = 2 * sum(gm[0][i + 1] * d[i] for i in range(3))
        c = sum(gm[i + 1][j + 1] * d[i] * d[j] for i in range(3) for j in range(3))
        if null:  # g(u, u) = 0 with u = (1, s d): the coordinate speed s along d
            disc = b * b - 4 * c * a
            s = (-b + math.sqrt(disc)) / (2 * c) if c else -a / b
            u = [1.0] + [s * di for di in d]
        else:  # u = u0 (1, beta), g(u, u) = -1
            norm = a + b + c
            if norm >= 0.0:
                raise SpacetimeError("E808", "the body's velocity is not timelike at its place (at or above the "
                                     "local speed of light, or inside the ergosphere at rest)")
            u0 = 1.0 / math.sqrt(-norm)
            u = [u0] + [u0 * di for di in d]
        p = [sum(gm[i][j] * u[j] for j in range(4)) for i in range(4)]
        return [0.0] + x + p, off

    def add_geodesic_body(self, name, position, velocity):
        space = self._space()
        place = _vec(position)
        if space["theory"] == "general_relativity":
            free = space.setdefault("free", [])
            free.append({"name": name, "place": place, "velocity": _vec(velocity), "null": False})
            space["tracks"][name] = ("body", len(free) - 1)
            return self.add_path(name, _evolved_path(self, ("body", len(free) - 1), self.axes))
        beta = [v / C for v in _vec(velocity)]
        track = _LazyTrack(self, name, place, beta, False, space["rtol"])
        space["tracks"][name] = track
        return self.add_path(name, track.path(self.axes))

    def add_light_ray(self, name, position, direction):
        space = self._space()
        d = _vec(direction)
        n = math.sqrt(sum(x * x for x in d))
        if n == 0.0:
            raise SpacetimeError("E808", f"the ray {name!r} has no direction")
        if space["theory"] == "general_relativity":
            free = space.setdefault("free", [])
            free.append({"name": name, "place": _vec(position), "direction": [x / n for x in d], "null": True})
            space["tracks"][name] = ("body", len(free) - 1)
            return self.add_path(name, _evolved_path(self, ("body", len(free) - 1), self.axes))
        track = _LazyTrack(self, name, _vec(position), [x / n for x in d], True, space["rtol"])
        space["tracks"][name] = track
        return self.add_path(name, track.path(self.axes))

    def geodesic_reading(self, name):
        """The geodesic's proper time tau = lambda / c (0 for a ray: its lambda is an affine parameter with no
        clock), its chart radius, the metric's branch and the reason, at the scene's clock."""
        space = self._space()
        if space["theory"] == "general_relativity":
            ev = self._evolved()
            k = space["tracks"][name][1]
            place, vel, _, tp = ev.body(k, self._time.value)
            holes = [ev.hole(j, self._time.value)[0] for j in range(len(space["sources"]))]
            return {"tau": 0.0 if ev.bodies[k]["null"] else tp, "r": min(math.dist(place, h) for h in holes),
                    "branch": "evolved", "why": "Einstein's equations evolved from the sources (the default solver)",
                    "edge": None, "ended": "", "speed": math.sqrt(sum(v * v for v in vel))}
        space = self._build()
        track = space["tracks"][name].track()
        t = self._time.value
        place, vel, _, lam = track.at(t)
        off = space["offset"]
        return {"tau": 0.0 if track.null else lam / C, "r": self.radius_of([place[i] - off[i] for i in range(3)]),
                "branch": space["branch"], "why": space["why"], "edge": space["edge"], "ended": track.ended,
                "speed": math.sqrt(sum(v * v for v in vel))}


class _LazyTrack:
    """A track built at its first query, after every source is in (the metric needs all of them)."""

    def __init__(self, world, name, place, d, null, rtol):
        self.world, self.name, self.place, self.d, self.null, self.rtol = world, name, place, d, null, rtol
        self._track = None

    def track(self):
        if self._track is None:
            start, off = self.world._start(self.place, self.d, self.null)
            self._track = GeodesicTrack(self.world, self.name, start, self.null, self.rtol, off)
        return self._track

    def path(self, axes):
        def r(t):
            return _vector(self.track().at(_f(t))[0], METRE, axes)

        def v(t):
            return _vector(self.track().at(_f(t))[1], METRE_PER_SECOND, axes)

        def a(t):
            return _vector(self.track().at(_f(t))[2], METRE_PER_SECOND_SQUARED, axes)

        def bound(order, t0, t1):  # A1.24: the light speed over the source's light-crossing time, an estimate
            return Quantity(C * (C / max(1.0, abs(self.place[0]) + abs(self.place[1]))) ** (order - 1),
                            METRE * SECOND ** (-order))

        return curvilinear.Path("geodesic", {"null": self.null}, r, v, a, bound)


def _evolved_path(world, which, axes):
    """A path read from the general solver's run: a free body ("body", k) or a source hole ("hole", k)."""
    def state(t):
        space = world._space()
        if _f(t) == 0.0 and space.get("evolved") is None:   # the first slice as given: no build before every source is in
            if which[0] == "body":
                b = space["free"][which[1]]
                return b["place"], (b.get("velocity") or [C * c for c in b["direction"]]), [0.0, 0.0, 0.0]
            return space["sources"][which[1]]["place"], [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]
        ev = world._evolved()
        if which[0] == "body":
            x, v, a, _ = ev.body(which[1], _f(t))
        else:
            x, v = ev.hole(which[1], _f(t))
            a = [0.0, 0.0, 0.0]
        return x, v, a

    def bound(order, t0, t1):   # A1.24: the light speed over the run's length unit, an estimate
        L = world._evolved().L
        return Quantity(C * (C / L) ** (order - 1), METRE * SECOND ** (-order))

    return curvilinear.Path("evolved", {"which": which}, lambda t: _vector(state(t)[0], METRE, axes),
                            lambda t: _vector(state(t)[1], METRE_PER_SECOND, axes),
                            lambda t: _vector(state(t)[2], METRE_PER_SECOND_SQUARED, axes), bound)


def _at_rest(place, axes):
    zero = [0.0, 0.0, 0.0]
    return curvilinear.Path("at rest", {"place": tuple(place)}, lambda t: _vector(place, METRE, axes),
                            lambda t: _vector(zero, METRE_PER_SECOND, axes),
                            lambda t: _vector(zero, METRE_PER_SECOND_SQUARED, axes),
                            lambda order, t0, t1: Quantity(0.0, METRE * SECOND ** (-order)))
