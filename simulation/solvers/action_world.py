"""A world written with the action's rows, as the Scene steps it (docs/project/plans/action_language.md, milestone A1).

The scene language lowers such a world to its ActionWorld, written as JSON text (simulation/language/lowering/action.py); `build`
reads it into an ActionSystem, a LagrangianSystem (A10.1) whose coordinates, places and potential are made from the
world's particles, anchors, constraints and terms, and the Scene steps it by Tier 10's integrators (A10.17):

- a free particle has its place's components as coordinates;
- a particle held by a rod to an anchor, |P - A| = l in a plane, has one angle from straight down (the constraint is
  eliminated into generalized coordinates: the place is A + l (sin theta, -cos theta));
- a particle whose place the program writes as a function of the coordinates and t has none of its own;
- the potential is the sum of the world's potential terms and of the planet's pull on every particle (A5.27);
- a `lagrangian` term adds to L, so T is then L's velocity part by hand, the places still drawn;
- a `hamiltonian` term writes the kinetic part as H(q, p, t), p(q) the momentum conjugate to q (milestone A2). H is
  quadratic in p (A10.4): H = H0 + g . p + 1/2 p^T K p, with H0, g = dH/dp and K = d2H/dp2 at p = 0 by nested duals.
  Its Legendre transform is L = 1/2 q_dot^T K^-1 q_dot - g . K^-1 q_dot + 1/2 g . K^-1 g - H0, since q_dot = K p + g;
  the particles' masses then add no 1/2 m |v|^2, and the potential rows and the planet's pull add to H as to any world;
- a Rayleigh function R (Lagrange-d'Alembert, non-variational) adds the generalized force -dR/dq_dot to the
  Euler-Lagrange equations; such a system is stepped by RK4, since a variational step would drop it;
- a Rayleigh function positively homogeneous of degree one in q_dot (Coulomb's friction, mu N |v|) is non-smooth at
  rest: its force there is the set dR(0), every g with g . w <= R(w) for all w. Such a world steps event-driven
  (ActionSystem.coulomb_substep, A19.10): within a slip the force is -dR/dq_dot, smooth; where q_dot . d falls to zero
  (d the slip's direction at the substep's start) the stop is found by root-finding on the RK4 step's length, q_dot is
  set to zero there, and the stick test asks whether the other forces f lie in the set (f . w <= R(w), w along the
  would-be motion). If so the world rests; if not it slips again along w. Each piece is smooth, so RK4 keeps its order.

An expression of the action's rows is a tree of plain data (the lowering's `tree`): {"c": k} the k-th constant,
{"place": P}, {"vel": P}, {"coord": q}, {"t": 1}, {"op": "+-*/", "a", "b"}, {"neg": x}, {"pow": x, "n": k},
{"part": x, "i": axis}, {"call": name, "args": [...]}. It is evaluated in either arithmetic, floats or quantities,
with the duals of mathematics.numbers carried through, so the Euler-Lagrange equations come by nested duals (A10.2).

Standard library, mathematics/ and physics/.
"""

from __future__ import annotations

import json
import math

from mathematics.linalg import linear
from mathematics.core.quantity import DIMENSIONLESS, METRE, SECOND, Dimension, Quantity
from mathematics.geometry.vector import Vector
from mathematics.core import numbers
from mathematics.special import elliptic_integrals as elliptic
from mathematics.core.enforcement import enforce
from physics.analytical.coordinates import Coordinates, State
from physics.analytical.frames import on_turning_planet, turning
from physics.analytical.lagrangian import LagrangianSystem
from physics.analytical.potentials import planet_pull
from physics.gravitation.units import PLANETS, SIDEREAL_RATES

AXIS_NAMES = ("x", "y", "z", "w")
FUNCTIONS = ("distance", "dot", "norm", "sin", "cos", "sqrt", "exp", "log")


def quantity(obj):
    """A quantity from the JSON of a form value (I4): its three binary64 numbers and its dimension."""
    value, lower, upper = (float(x) for x in obj["quantity"])
    length, time, mass, temperature, current = obj["dimension"]
    return Quantity.from_ends(value, lower, upper,
                              Dimension(length, time, mass=mass, temperature=temperature, current=current))


def _number(x):
    """The float at the bottom of a Jet, a Dual or a Quantity."""
    while not isinstance(x, (float, int)):
        x = x.value
    return float(x)


def value_of(obj):
    """A quantity or a vector of them from the JSON of a form value."""
    if obj is None:
        return None
    if "vector" in obj:
        return Vector(*(quantity(c) for c in obj["vector"]))
    return quantity(obj)


class _ParticlePlaces:
    """Picklable coordinate-to-place map for a single particle system (A10.9)."""

    __slots__ = ("axes",)

    def __init__(self, axes):
        self.axes = axes

    def __call__(self, q, t, p):
        return [numbers.vector(*q[:self.axes])]


class _ParticlePotential:
    """Picklable potential U(q, t, p) for a single particle system (A10.9, A2.12, A5.15, A5.27)."""

    __slots__ = ("axes", "uniform", "scheduled", "pulled", "forced")

    def __init__(self, axes, uniform, scheduled, pulled, forced):
        self.axes = axes
        self.uniform = uniform
        self.scheduled = scheduled
        self.pulled = pulled
        self.forced = forced

    def __call__(self, q, t, p):
        x = _place_vector(q, 0, self.axes)
        total = 0.0 * (p.m * _dot(x, x) * p.per_s2)  # a zero of the kind and dimension of an energy
        if self.uniform and _within(t, p, "a"):
            total = total - p.m * _dot(p.a, x)
        for k in range(self.scheduled):
            if _acts(t, getattr(p, f"from{k}"), getattr(p, f"until{k}", None)):
                total = total - p.m * _dot(getattr(p, f"a{k}"), x)
        if self.forced:
            total = total - _dot(p.f, x)
        if self.pulled and _within(t, p, "pull"):
            total = total + planet_u(p.m, x, p)
        return total


def particle_system(name, axes, params, uniform, scheduled, pulled, forced=False):
    """One particle's system: q its place's components; U = -m a . x for a uniform field (per unit mass, m = 1), minus
    m a_k . x for each scheduled field while it acts, plus the planet's pull (A5.27); `forced`, minus f . x for the
    sum f of the body's given forces over the step (Tier 2, A2.12: a force uniform in space is the gradient of
    -f . x, so it is variational). Tier 3 (A5.15): a field switched at a moment acts within its window, params
    a_from and a_until for the uniform field, pull_from and pull_until for the planet, each missing where it is open;
    L then holds t, and dH/dt = -dL/dt is the work of the switch."""
    coordinates = Coordinates(*((f"{name}.{AXIS_NAMES[i]}", METRE) for i in range(axes)))
    places = _ParticlePlaces(axes)
    potential = _ParticlePotential(axes, uniform, scheduled, pulled, forced)
    return LagrangianSystem(coordinates, params, potential, places=places, masses=("m",), name=name)


def _within(t, p, key):
    """Whether a field switched at moments (A5.15) acts at t: params {key}_from and {key}_until, each optional."""
    start, until = getattr(p, f"{key}_from", None), getattr(p, f"{key}_until", None)
    if start is None and until is None:
        return True
    now = _middle(t)
    return (start is None or now >= _middle(start)) and (until is None or now < _middle(until))


def planet_u(m, x, p):
    """The planet's U on a mass m at x (A5.27): below the origin by planet_pull; centred (params `centred`), the planet's
    centre the origin, U = -G M m / |x|, zero far away."""
    if getattr(p, "centred", None) is not None:
        return -(p.gm * m) / numbers.sqrt(x.dot(x))
    return planet_pull(m, x, p.gm, p.radius)


def gravitation_u(xs, t, p, gravitation):
    """Tier 5's pair potentials (A5.8, A5.12): U = sum over pairs of -S / r, S = G m_i m_j, or k_j m_i where member j's
    pull is given by its G M = k_j (A5.43; params gm{k}); r by the scene's metric. A bent power n (A5.3) gives
    -S / r (R / r)^(n - 2) / (n - 1), R = 1 m (REACH), the engine's law; a G that grows (A5.2, params grate) gives
    S exp(rate t), so L holds t. `gravitation` is (members, power, metric): members the indices of the bodies in the
    field."""
    members, power, metric = gravitation
    total = None
    for a, i in enumerate(members):
        for j in members[a + 1:]:
            d = xs[i] - xs[j]
            if metric.name == "euclidean":
                r = numbers.sqrt(d.dot(d))
            elif hasattr(d, "components") and metric.name == "manhattan":
                r = abs(d.components[0])
                for c in d.components[1:]:
                    r = r + abs(c)
            elif hasattr(d, "components") and metric.name == "chebyshev":
                r = abs(d.components[0])
                for c in d.components[1:]:
                    ac = abs(c)
                    if ac > r:
                        r = ac
            else:
                r = metric.length(d)
            gi, gj = getattr(p, f"gm{i}", None), getattr(p, f"gm{j}", None)
            mi = getattr(p, f"mg{i}", getattr(p, f"m{i}"))  # A5.48: gravitation reads the gravitational mass
            mj = getattr(p, f"mg{j}", getattr(p, f"m{j}"))
            strength = gj * mi if gj is not None else gi * mj if gi is not None else p.G * mi * mj
            u = -strength / r
            for _ in range(power - 2):
                u = u * p.reach / r
            if power != 2:
                u = u * (1.0 / (power - 1))
            if getattr(p, "grate", None) is not None:
                u = u * numbers.exp(p.grate * t)
            total = u if total is None else total + u
    return total


def planar_rigid_system(name, params, uniform, pulled, forced, torqued):
    """Tier 6 (decision A7.4): a rigid body in a plane, q = (x, y, theta), L = 1/2 m |v|^2 + 1/2 I theta_dot^2 - U
    (A6.2, A6.7). U = -f . x for the constant sum f of its given forces (`forced`), -tau theta for the constant sum
    tau of its torques (`torqued`: a torque about a fixed axis is the gradient of -tau theta, so it is variational,
    A6.10), -m a . x for a uniform field, and the planet's pull at its centre (A6.6)."""
    coordinates = Coordinates((f"{name}.x", METRE), (f"{name}.y", METRE), (f"{name}.theta", DIMENSIONLESS))

    def places(q, t, p):
        return [numbers.vector(q[0], q[1])]

    def turns(q, t, p):
        return [q[2]]

    def potential(q, t, p):
        x = numbers.vector(q[0], q[1])
        total = 0.0 * (p.m * _dot(x, x) * p.per_s2)
        if forced:
            total = total - _dot(p.f, x)
        if torqued:
            total = total - p.tau * q[2]
        if uniform:
            total = total - p.m * _dot(p.a, x)
        if pulled:
            total = total + planet_u(p.m, x, p)
        return total

    return LagrangianSystem(coordinates, params, potential, places=places, masses=("m",), turns=turns,
                            inertias=("I",), name=name)


def euler_chart_system(name, moments):
    """Tier 6 (decision A7.5): a rigid body turning in space, its orientation R = R0 exp([phi]x) in the chart of the
    rotation vector phi about its orientation R0 now. The body's angular velocity is Omega = J(phi) phi_dot, J = 1 -
    1/2 [phi]x + 1/6 [phi]x^2 to the order the Euler-Lagrange equations read at phi = 0, and T = 1/2 Omega . I Omega
    with I = diag(moments) on the principal axes. At phi = 0, Omega_dot = phi_ddot: Euler's equations, I Omega_dot =
    -Omega x I Omega, follow from Lagrange's (Euler-Poincare reduction on SO(3)). Floats, an estimate."""
    coordinates = Coordinates(*((f"{name}.phi{k}", DIMENSIONLESS) for k in range(3)))

    def cross(a, b):
        return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]

    def kinetic(q, q_dot, t, p):
        once = cross(q, q_dot)
        twice = cross(q, once)
        omega = [w - 0.5 * a + b / 6.0 for w, a, b in zip(q_dot, once, twice)]
        return 0.5 * (p.i0 * omega[0] * omega[0] + p.i1 * omega[1] * omega[1] + p.i2 * omega[2] * omega[2])

    def potential(q, t, p):
        return 0.0 * q[0]

    params = {"i0": moments[0], "i1": moments[1], "i2": moments[2]}
    return LagrangianSystem(coordinates, params, potential, kinetic=kinetic, name=name)


def forced_system(names, axes, params, forces, pulled, uniform=False, gravitation=None, outside=()):
    """Particles joined by Tier 2's given forces (A2.12, A2.15), one system: q the places' components in the order of
    `names`, particle k of mass params m{k}. `forces` is a list of (signs, count): signs [(k, s)] gives the force's
    term -s F(t) . x_k on each particle it acts on (a pair, third law on: (first, +1) and (second, -1), so U =
    -F . (x1 - x2), a potential of the relative place; one end alone where the third law is off, A2.19); F(t) is the
    value of the last of its `count` entries whose moment t{j}_{e} has come (params f{j}_{e}, a vector in N, or
    missing where the entry ends the force; t{j}_{e} missing where the entry acts from the start, A0.26). The planet
    pulls each particle where `pulled` (A5.27), and a uniform field g (params a, A2.14) where `uniform`, each within
    its window (pull_from, pull_until; a_from, a_until)."""
    coordinates = Coordinates(*((f"{name}.{AXIS_NAMES[i]}", METRE) for name in names for i in range(axes)))
    count = len(names)

    def places(q, t, p):
        return [numbers.vector(*q[k * axes:(k + 1) * axes]) for k in range(count)]

    def potential(q, t, p):
        xs = [_place_vector(q, k * axes, axes) for k in range(count)]
        total = 0.0 * (p.m0 * _dot(xs[0], xs[0]) * p.per_s2)  # a zero of the kind and dimension of an energy
        for j, (signs, entries) in enumerate(forces):
            now = None
            for e in range(entries):
                start = getattr(p, f"t{j}_{e}", None)
                if start is None or _middle(t) >= _middle(start):
                    now = getattr(p, f"f{j}_{e}", None)
            if now is None:
                continue
            for k, sign in signs:
                total = total - sign * _dot(now, xs[k])
        if pulled and _within(t, p, "pull"):
            for k in range(count):
                if ("planet", k) not in outside:  # unregister (A5.15): no term of the field in its U
                    total = total + planet_u(getattr(p, f"m{k}"), xs[k], p)
        if uniform and _within(t, p, "a"):
            for k in range(count):
                if ("uniform field", k) not in outside:
                    total = total - getattr(p, f"m{k}") * _dot(p.a, xs[k])
        if gravitation is not None and _within(t, p, "grav"):
            total = total + gravitation_u(xs, t, p, gravitation)
        return total

    return LagrangianSystem(coordinates, params, potential, places=places,
                            masses=tuple(f"m{k}" for k in range(count)), name=" and ".join(names))


def _place_vector(q, offset, axes):
    return numbers.vector(*q[offset:offset + axes]) if axes > 1 else q[offset]


def charged_system(names, axes, params, sources, coulomb, law, pulled, uniform, extras=None):
    """Tier 11a (decision A9.2): charges in given fields, one system, SI units as the engine:

        L = sum_k [1/2 m_k |v_k|^2 - q_k phi(x_k) + q_k A(x_k) . v_k] - sum_(i<j) q_i phi_j(|x_i - x_j|) - U_gravity

    The term q A . v holds the velocity, so Euler-Lagrange gives q (E + v x B) with E = -grad phi and B = curl A
    (A11.6): d/dt (m v + q A) = q grad(A . v) - q grad phi. `sources` lists (kind, j), the parameters of source j
    named s{j}_<the Scene's argument>; `law` is (sign, delta) of Coulomb's law (A11.81, A11.3); `coulomb` adds the
    charges' pairs; the planet pulls where `pulled`, a uniform field g (params a) where `uniform`.

    `extras` (decision A10.2) holds the parts that are not terms of phi or A: "forces", [(k, j)] a given force f{j} on
    charge k, U = -f . x (A2.12); "drags", [(k, j)] Stokes's drag on charge k, the Rayleigh function 1/2 zeta{j} |v|^2
    (A11.88); "between", the slow-speed magnetism between the charges (A11.13); "along", the share of the magnetic
    force along v where A11.6 is bent. The last two are generalized forces Q of Lagrange-d'Alembert, no term of L."""
    extras = extras or {}
    given = list(extras.get("forces", ()))
    drags = list(extras.get("drags", ()))
    between = bool(extras.get("between"))
    along = extras.get("along")
    coordinates = Coordinates(*((f"{name}.{AXIS_NAMES[i]}", METRE) for name in names for i in range(axes)))
    count = len(names)
    sign, delta = law

    def places(q, t, p):
        return [numbers.vector(*q[k * axes:(k + 1) * axes]) for k in range(count)]

    def law_phi(charge, r, p):
        """phi = sign k q (r0/r)^delta / ((1 + delta) r) (A11.3, A11.81); k q / r in our universe."""
        if not delta:
            return sign * p.k * charge / r
        return sign * p.k * charge * numbers.exp(-delta * numbers.log(r / p.r0)) / ((1.0 + delta) * r)

    def bent_power(length, p):
        """length^(1 - delta) r0^delta, a length (A11.18), as electrostatics._bent_power."""
        return length * numbers.exp(-delta * numbers.log(length / p.r0))

    def phi(x, p):
        total = None
        for kind, j in sources:
            def g(key):
                return getattr(p, f"s{j}_{key}")
            if kind == "uniform E":
                term = -g("field").dot(x)  # A11.4: phi = -E . x
            elif kind == "point charge":
                term = law_phi(g("charge"), numbers.length(x - g("at")), p)
            elif kind == "shell" and delta:  # decision A10.2, A11.18: the bent law's shell in closed form
                r, big = numbers.length(x - g("centre")), g("radius")
                gap = big - r
                near, far = (gap if _lowest(gap) > 0.0 else -gap), big + r
                spread = bent_power(far, p) - bent_power(near, p)
                term = sign * p.k * g("charge") * spread / (2.0 * big * r * (1.0 + delta) * (1.0 - delta))
            elif kind == "shell":  # A11.3: k Q / r outside, k Q / R inside
                r = numbers.length(x - g("centre"))
                term = sign * p.k * g("charge") / (g("radius") if _lowest(r - g("radius")) < 0.0 else r)
            else:
                continue
            total = term if total is None else total + term
        return total

    def vector_potential(x, p):
        total = None
        for kind, j in sources:
            def g(key):
                return getattr(p, f"s{j}_{key}")
            if kind == "uniform B":  # A = 1/2 B x r, the symmetric gauge
                b = g("field")
                if axes == 2:
                    term = numbers.vector(-0.5 * b * x[1], 0.5 * b * x[0])
                else:
                    term = numbers.vector(0.5 * (b[1] * x[2] - b[2] * x[1]), 0.5 * (b[2] * x[0] - b[0] * x[2]),
                                          0.5 * (b[0] * x[1] - b[1] * x[0]))
            elif kind == "magnet":  # A = (mu0 / 4 pi) m x r / r^3 (A11.11)
                r = x - g("at")
                d2 = r.dot(r)
                scale = p.mu / (d2 * numbers.sqrt(d2))
                m = g("moment")
                if axes == 2:
                    term = numbers.vector(-(scale * m * r[1]), scale * m * r[0])
                else:
                    term = numbers.vector(scale * (m[1] * r[2] - m[2] * r[1]), scale * (m[2] * r[0] - m[0] * r[2]),
                                          scale * (m[0] * r[1] - m[1] * r[0]))
            elif kind == "wire":  # A = (mu0 I / 4 pi) ln((r2 + l2) / (r1 + l1)) u (A11.9)
                start, end = g("start"), g("end")
                span = end - start
                size = numbers.length(span)
                unit = (1.0 / size) * span
                along = (x - start).dot(unit)
                across = x - start - along * unit
                squared = across.dot(across)
                l1, l2 = -along, size - along
                r1, r2 = numbers.sqrt(squared + l1 * l1), numbers.sqrt(squared + l2 * l2)
                ratio = _clear(r2, l2, squared) / _clear(r1, l1, squared)
                term = (p.mu * g("current") * numbers.log(ratio)) * unit
            elif kind == "loop":  # decision A10.2: A = 2 (mu0/4 pi) I beta [(1 - m/2) K(m) - E(m)] / rho^2 (n x d)
                d = x - g("centre")
                a = g("radius")
                r2 = d.dot(d)
                if axes == 2:  # A11.7: a flat scene's loop lies in the plane, its axis along z
                    turned, across2 = numbers.vector(-d[1], d[0]), r2
                else:
                    n = g("axis")
                    n = (1.0 / numbers.sqrt(n.dot(n))) * n
                    height = n.dot(d)
                    turned = _cross(n, d)
                    across2 = r2 - height * height
                rho = numbers.sqrt(across2)
                beta2 = a * a + r2 + 2.0 * a * rho
                m = 4.0 * a * rho / beta2  # 1 - alpha^2 / beta^2 with no cancellation, as magnetic.Loop
                k_m, e_m = elliptic_pair(m)
                term = (2.0 * p.mu * g("current") * numbers.sqrt(beta2) * ((1.0 - 0.5 * m) * k_m - e_m)
                        / across2) * turned
            elif kind == "monopole":  # decision A10.2: Wu and Yang's two charts, each with a Dirac string
                d = x - g("at")
                r = numbers.sqrt(d.dot(d))
                turned = numbers.vector(-d[1], d[0], 0.0 * d[0])  # z x d
                if _lowest(d[2]) >= 0.0:  # the north chart, its string along -z: A = mu g (z x d) / (r (r + z))
                    term = (p.mu * g("strength") / (r * (r + d[2]))) * turned
                else:  # the south chart, its string along +z: A = -mu g (z x d) / (r (r - z))
                    term = (-(p.mu * g("strength")) / (r * (r - d[2]))) * turned
            else:
                continue
            total = term if total is None else total + term
        shift = getattr(p, "gauge", None)
        if shift is not None:  # decision A9.2: A + grad chi, chi = g x y, a second gauge (regauged)
            term = numbers.vector(shift * x[1], shift * x[0], *((0.0 * shift * x[0],) if axes == 3 else ()))
            total = term if total is None else total + term
        return total

    def kinetic(q, q_dot, t, p):
        total = None
        for k in range(count):
            x = numbers.vector(*q[k * axes:(k + 1) * axes])
            v = numbers.vector(*q_dot[k * axes:(k + 1) * axes])
            term = 0.5 * getattr(p, f"m{k}") * v.dot(v)
            a = vector_potential(x, p)
            if a is not None:  # decision A9.2: q A . v, the velocity-dependent term of the Lorentz force
                term = term + getattr(p, f"q{k}") * a.dot(v)
            total = term if total is None else total + term
        return total

    def potential(q, t, p):
        xs = [numbers.vector(*q[k * axes:(k + 1) * axes]) for k in range(count)]
        total = 0.0 * (p.m0 * xs[0].dot(xs[0]) * p.per_s2)  # a zero of an energy
        for k in range(count):
            found = phi(xs[k], p)
            if found is not None:
                total = total + getattr(p, f"q{k}") * found
            if pulled and _within(t, p, "pull"):
                total = total + planet_u(getattr(p, f"m{k}"), xs[k], p)
            if uniform:
                total = total - getattr(p, f"m{k}") * p.a.dot(xs[k])
        for k, j in given:  # A2.12: a given force, U = -F . x
            total = total - getattr(p, f"f{j}").dot(xs[k])
        if coulomb:  # A11.3: the pairs, each once
            for i in range(count):
                for j in range(i + 1, count):
                    r = numbers.length(xs[i] - xs[j])
                    total = total + getattr(p, f"q{i}") * law_phi(getattr(p, f"q{j}"), r, p)
        return total

    rayleigh = None
    if drags:
        def rayleigh(q, q_dot, t, p):  # A11.88: R = 1/2 zeta |v|^2, zeta = 6 pi eta a / (1 + slip)
            total = None
            for k, j in drags:
                v = numbers.vector(*q_dot[k * axes:(k + 1) * axes])
                term = 0.5 * getattr(p, f"zeta{j}") * v.dot(v)
                total = term if total is None else total + term
            return total

    def sources_b(x, p):
        """B = curl A of the sources at x, each slope by a seeded dual (A11.9); B_z in a plane; None with no A."""
        proven = numbers.is_proven(list(x))
        one = Quantity(1.0, DIMENSIONLESS) if proven else 1.0
        rows = []
        for i in range(axes):
            tag = numbers.new_tag(proven)
            seeded = list(x)
            seeded[i] = numbers.seeded(seeded[i], one, tag)
            a = vector_potential(numbers.vector(*seeded), p)
            if a is None:
                return None
            rows.append([numbers.slope(c, tag, METRE if proven else None) for c in a])
        if axes == 2:
            return rows[0][1] - rows[1][0]
        return numbers.vector(rows[1][2] - rows[2][1], rows[2][0] - rows[0][2], rows[0][1] - rows[1][0])

    def slow_b(xs, vs, k, p):
        """The other charges' slow-speed B at charge k: (mu0 / 4 pi) q v x r / r^3 (A11.8, A11.13)."""
        b = None
        for i in range(count):
            if i != k:
                r = xs[k] - xs[i]
                d2 = r.dot(r)
                part = (p.mu * getattr(p, f"q{i}") / (d2 * numbers.sqrt(d2))) * _cross(vs[i], r)
                b = part if b is None else b + part
        return b

    generalized = None
    if between or along:
        def generalized(q, q_dot, t, p):
            """Q of Lagrange-d'Alembert, d/dt dL/dq_dot - dL/dq = Q: the forces with no potential. The others'
            slow-speed B turns each charge, q v x B_slow (A11.13); A11.6 bent adds a share of |q v x B| along v."""
            xs = [numbers.vector(*q[k * axes:(k + 1) * axes]) for k in range(count)]
            vs = [numbers.vector(*q_dot[k * axes:(k + 1) * axes]) for k in range(count)]
            out = []
            for k in range(count):
                charge = getattr(p, f"q{k}")
                force = None
                slow = slow_b(xs, vs, k, p) if between else None
                if slow is not None:
                    force = charge * _turn(vs[k], slow, axes)
                if along:
                    b = sources_b(xs[k], p)
                    b = slow if b is None else (b if slow is None else b + slow)
                    speed = numbers.sqrt(vs[k].dot(vs[k]))
                    if b is not None and _lowest(speed) > 0.0:
                        turned = _turn(vs[k], b, axes)
                        part = (along * charge * numbers.sqrt(turned.dot(turned)) / speed) * vs[k]
                        force = part if force is None else force + part
                if force is None:
                    force = (0.0 * getattr(p, f"m{k}") * p.per_s2) * xs[k]  # a zero force, in newtons
                out.extend(force[i] for i in range(axes))
            return out

    made = ActionSystem(coordinates, params, potential, places=places, kinetic=kinetic,
                        masses=tuple(f"m{k}" for k in range(count)), name=" and ".join(names), rayleigh=rayleigh)
    made.generalized = generalized
    made.q_does_work = bool(along)  # A11.6 bent: Q has a part along v
    made.q_reason = "; ".join((["no third law (A11.13)"] if between else [])
                               + (["a part along v (A11.6 bent)"] if along else []))
    made.linear_in_v = True  # its kinetic part holds q A . v: E is h = 1/2 m |v|^2 + q phi (the Legendre energy)
    return made


def circuit_system(bodies, rings, axes, params, magnets, paths, bars):
    """Tier 11b (decision A10.3): bodies and rings, the rings' charges Q_i coordinates with Q_dot_i = I_i, on a line:

        L = sum_k 1/2 m_k |v_k|^2 + sum_i [1/2 L_i Q_dot_i^2 + Q_dot_i sum_j Phi_ij(x_j)],
        R = sum_i 1/2 s R_i Q_dot_i^2 + sum_bars 1/2 s k (v . u)^2,   Phi = mu0 p a^2 / (2 (a^2 + z^2)^(3/2)) (A11.19)

    Euler-Lagrange: L_i I_dot_i + s R_i I_i = -dPhi_i/dt (Faraday, A11.20) and m_j x_ddot_j = sum_i I_i dPhi_ij/dx_j (the
    push on the magnet, A11.30). A magnet on a body with no mass moves on its given path (paths: x0, v, a), so L holds
    t. s = -1 where Lenz's law is reversed (A11.21): the Rayleigh function then feeds energy in."""
    from physics.electromagnetism.charge.units import COULOMB, MU0
    coordinates = Coordinates(*([(f"{name}.{AXIS_NAMES[i]}", METRE) for name in bodies for i in range(axes)]
                                + [(f"{name}.Q", COULOMB) for name in rings]))
    count, base = len(bodies), len(bodies) * axes
    given = list(paths)
    params = dict(params)
    for n, name in enumerate(given):  # the given paths are parameters, so that each arithmetic reads its own
        params[f"x0_{n}"], params[f"v0_{n}"], params[f"a0_{n}"] = paths[name]

    def place(name, q, t, p):
        if name in bodies:
            k = bodies.index(name)
            return _place_vector(q, k * axes, axes)
        n = given.index(name)
        return getattr(p, f"x0_{n}") + t * getattr(p, f"v0_{n}") + (0.5 * t * t) * getattr(p, f"a0_{n}")

    def flux(i, x, p):
        z = x - getattr(p, f"c{i}")
        a = getattr(p, f"a{i}")
        squared = a * a + z * z
        return p.mu0 * a * a / (2.0 * squared * numbers.sqrt(squared))

    def kinetic(q, q_dot, t, p):
        total = None
        for k in range(count):
            v = _place_vector(q_dot, k * axes, axes)
            term = 0.5 * getattr(p, f"m{k}") * _dot(v, v)
            total = term if total is None else total + term
        for i in range(len(rings)):
            current = q_dot[base + i]
            term = 0.5 * getattr(p, f"L{i}") * current * current
            for name, j in magnets:
                term = term + current * getattr(p, f"p{j}") * flux(i, place(name, q, t, p), p)
            total = term if total is None else total + term
        return total

    def potential(q, t, p):
        return _zero_energy(p)

    def rayleigh(q, q_dot, t, p):
        total = None
        for i in range(len(rings)):
            current = q_dot[base + i]
            term = 0.5 * p.sign * getattr(p, f"R{i}") * current * current
            total = term if total is None else total + term
        for k, j, axis in bars:
            v = _place_vector(q_dot, k * axes, axes)
            along = _dot(v, axis) if axis is not None else None
            speed2 = along * along if along is not None else _dot(v, v)
            term = 0.5 * p.sign * getattr(p, f"k{j}") * speed2
            total = term if total is None else total + term
        return total

    params = dict(params, mu0=MU0)
    made = ActionSystem(coordinates, params, potential, kinetic=kinetic, name=" and ".join(list(bodies) + rings),
                        rayleigh=rayleigh)
    made.lagged = True  # A11.30: the engine's push on a body begins at its first step
    return made


def _zero_energy(p):
    from mathematics.core.units_energy import JOULE
    return Quantity(0.0, JOULE) if isinstance(p.sign, Quantity) else 0.0


class MaxwellLine:
    """Tier 11c (decision A10.4): the field itself as the coordinates of an action, on a line of N cells of side ds.

    In the temporal gauge (phi = 0) the coordinates are A_i = A_y at the nodes of E_y, with E = -dA/dt and
    B_z = dA/dx. The Maxwell density -1/4 F^2 + J . A, summed over the cells, is the discrete Lagrangian

        L = sum_i ds [eps0/2 A_dot_i^2 - 1/(2 mu0) ((A_(i+1) - A_i)/ds)^2] + sum_i ds J_i A_i

    and its Euler-Lagrange equations, each slope -dU/dA_i taken by a Jet on the two terms that hold A_i, are
    eps0 A_ddot_i = (A_(i+1) - 2 A_i + A_(i-1)) / (mu0 ds^2) + J_i, the discrete wave equation. Its Stormer-Verlet step
    (a drift of A by dt A_dot, a kick of p = eps0 ds A_dot by dt (-dU/dA)) is the Yee step: the drift is Faraday's
    half-step, B' = B - dt curl E, and the kick Ampere-Maxwell's, E' = E + c^2 dt curl B - dt J / eps0 (Stern, Tong,
    Desbrun and Marsden, "Geometric computational electrodynamics with variational integrators and discrete
    differential forms", 2015). A on the line is held periodic: the cells wrap."""

    def __init__(self, cells, cell, dt, eps0, mu0):
        self.n, self.ds, self.dt, self.eps0, self.mu0 = int(cells), float(cell), float(dt), float(eps0), float(mu0)
        self.a = [0.0] * self.n  # A at the half-steps, held where B is
        self.a_dot = [0.0] * self.n  # A_dot = -E at the whole steps

    def potential_slope(self, i):
        """dU/dA_i, U = sum ds / (2 mu0) ((A_(j+1) - A_j)/ds)^2, by a Jet seeded on A_i (A10.2): the two terms that hold
        A_i, j = i - 1 and j = i."""
        tag = numbers.new_tag(False)
        here = numbers.seeded(self.a[i], 1.0, tag)
        left, right = self.a[(i - 1) % self.n], self.a[(i + 1) % self.n]
        u = (self.ds / (2.0 * self.mu0)) * (((here - left) / self.ds) * ((here - left) / self.ds)
                                            + ((right - here) / self.ds) * ((right - here) / self.ds))
        return numbers.slope(u, tag)

    def step(self, current=None):
        """One Stormer-Verlet step of the discrete action: drift A, then kick p = eps0 ds A_dot (A10.9)."""
        self.a = [x + self.dt * v for x, v in zip(self.a, self.a_dot)]
        mass = self.eps0 * self.ds
        for i in range(self.n):
            force = -self.potential_slope(i) + (self.ds * current[i] if current else 0.0)
            self.a_dot[i] += self.dt * force / mass

    def fields(self, light):
        """(E_y at the nodes, c B_z at the half nodes), V/m, as the Yee grid holds them."""
        e = [-v for v in self.a_dot]
        cb = [light * (self.a[(i + 1) % self.n] - self.a[i]) / self.ds for i in range(self.n)]
        return e, cb


def yee_against_the_action(cells=64, courant=0.5, steps=40, width=6.0):
    """Tier 11c (decision A10.4): the engine's Yee grid (a line, periodic, E_y and c B_z) and the Stormer-Verlet step of
    the discrete Maxwell action, from the same painted E_y and no B, after `steps` steps: the largest difference of E
    and of c B, each over the largest |E|. Rounding alone separates them."""
    from physics.electromagnetism.fields_that_move.yee import YeeGrid, LIGHT

    grid = YeeGrid((cells,), 1.0, courant, boundary="periodic", polarization="in plane")
    centre = 0.5 * cells

    def bump(place):
        return math.exp(-((place[0] - centre) / width) ** 2)

    grid.paint("E", 1, bump)
    line = MaxwellLine(cells, grid.cell, grid.dt, grid.eps0, 1.0 / (grid.eps0 * LIGHT * LIGHT))
    line.a_dot = [-grid.E[1][i] for i in range(cells)]
    for _ in range(steps):
        grid.step()
        line.step()
    e, cb = line.fields(LIGHT)
    big = max(abs(x) for x in grid.E[1][:cells]) or 1.0
    de = max(abs(x - y) for x, y in zip(e, grid.E[1][:cells])) / big
    db = max(abs(x - y) for x, y in zip(cb, grid.cB[2][:cells])) / big
    return de, db


def optical_length(points, indices):
    """Fermat's action for a ray of straight pieces (decision A10.5): S = sum n_k |P_(k+1) - P_k|, the optical length,
    in either arithmetic, its duals carried (A10.2)."""
    total = None
    for k, n in enumerate(indices):
        d = points[k + 1] - points[k]
        term = n * numbers.sqrt(d.dot(d))
        total = term if total is None else total + term
    return total


def _offset(shape, at):
    """How far `at` lies off a surface: (p - point) . normal for a flat, |p - centre| - radius for a round one."""
    if hasattr(shape, "normal"):
        return abs((at - shape.point).dot(shape.normal).value)
    return abs((at - shape.centre).magnitude().value - shape.radius.value)


def fermat_corners(table):
    """Tier 11d (decision A10.5): each corner of each ray the engine traced on `table`, against Fermat's principle.

    A corner P on a surface is where the ray's optical length S = n_a |P - P_prev| + n_b |P_next - P| is stationary
    for P moved along the surface: dS/dxi = 0 for P + xi t, t the surface's tangent there. That is Snell's law,
    n_a sin(theta_a) = n_b sin(theta_b), and for a mirror the law of reflection. dS/dxi is taken by a dual seeded on xi,
    in the proven arithmetic. Returns [(ray, corner, event, dS/dxi, the larger index)]."""
    surfaces = table.surfaces()
    found = []
    for ray, traced in table.paths().items():
        for _wavelength, paths in traced:
            for path in paths:
                if not hasattr(path, "indices"):  # a ray through the road's strata (A11.61): its own check
                    continue
                for j in range(1, len(path.points) - 1):
                    event = path.events[j - 1]
                    named = event.split(" at ", 1)[1] if " at " in event else None
                    if named is None or event.startswith("absorbed"):
                        continue
                    at = path.points[j]
                    candidates = [s for s in surfaces if s.name == named] or surfaces
                    surface = min(candidates, key=lambda s: _offset(s.shape, at))
                    normal = surface.shape.normal_at(at)
                    tangent = Vector(-normal[1], normal[0]) if at.axes == 2 else None
                    if tangent is None:
                        continue
                    tag = numbers.new_tag(True)
                    xi = numbers.seeded(Quantity(0.0, METRE), Quantity(1.0, DIMENSIONLESS), tag)
                    moved = at + xi * tangent
                    s = optical_length([path.points[j - 1], moved, path.points[j + 1]],
                                       [path.indices[j - 1], path.indices[j]])
                    slope = numbers.slope(s, tag, METRE)
                    larger = max(abs(path.indices[j - 1].value), abs(path.indices[j].value))
                    found.append((ray, j, event, slope, larger, _wavelength))
    return found


def fermat_strata(table):
    """Tier 11d (decision A11.3): each ray through the hot road's strata (A11.61) against Fermat's action. n(y) does not
    change along x, so the shift along x is a symmetry of L = 1/2 n^2 |x'|^2, and its Noether momentum
    p_x = n dx/ds = n cos(theta) is kept along the ray: within a stratum the parabola keeps it (its Euler-Lagrange
    equation), and at each boundary it is Snell's law. At each corner (x, y, theta) of the engine's trace the check takes
    n(y) cos(theta) - beta, beta its value at the start, in the proven arithmetic. Returns
    [(ray, corners, the largest |n cos(theta) - beta| / beta, the corners whose range holds 0)]."""
    from mathematics.special import trigonometric
    from mathematics.core.quantity import sqrt
    from physics.electromagnetism.optics import graded
    road = getattr(table, "road", None)
    if road is None:
        return []
    found = []
    for ray, traced in table.paths().items():
        for _wavelength, paths in traced:
            for path in paths:
                if hasattr(path, "indices") or not hasattr(path, "angles"):
                    continue
                momenta = []
                for point, angle in zip(path.points, path.angles):
                    heading = trigonometric.tan(angle).value
                    try:  # n^2 is continuous across a boundary, so either side gives n there
                        stratum = graded._holding(road.strata, point[1], heading)
                    except ValueError:  # the ground or the top, met heading out: the stratum the ray leaves
                        stratum = graded._holding(road.strata, point[1], -heading)
                    momenta.append(sqrt(stratum.square_at(point[1])) * trigonometric.cos(angle))
                beta = momenta[0]
                gaps = [m - beta for m in momenta[1:]]
                worst = max((max(abs(g.lower), abs(g.upper)) for g in gaps), default=0.0) / beta.value
                held = sum(1 for g in gaps if g.lower <= 0.0 <= g.upper)
                found.append((ray, len(gaps), worst, held))
    return found


def fermat_crossing_check(record):
    """Tier 11d (decision A10.5): the least-time path of a Fermat record (A11.86) against its action,
    S(xi) = |P(xi) - A| / v1 + |B - P(xi)| / v2 with P(xi) = X + xi u on the boundary, at the engine's crossing X:
    (dS/dxi, d2S/dxi2), by nested duals in the proven arithmetic. dS/dxi encloses 0 where X is stationary, and
    d2S/dxi2 > 0 where it is the least time."""
    from simulation.mixins.optics import least_time_crossing
    crossing, _time = least_time_crossing(record)
    along = (1.0 / record["along"].magnitude()) * record["along"]
    slow1, slow2 = (1.0 / v for v in record["speeds"])
    one = Quantity(1.0, DIMENSIONLESS)
    inner = numbers.new_tag(True)
    outer = numbers.new_tag(True)  # a later seed: the outer dual
    xi = numbers.seeded(numbers.seeded(Quantity(0.0, METRE), one, inner), one, outer)
    place = crossing + xi * along
    a, b = place - record["start"], record["end"] - place
    s = slow1 * numbers.sqrt(a.dot(a)) + slow2 * numbers.sqrt(b.dot(b))
    d1 = numbers.slope(s, outer, METRE)  # a dual of the inner seed: its range is dS/dxi
    d2 = numbers.slope(d1, inner, METRE)
    return d1, d2


def _cross(a, b):
    return numbers.vector(a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _turn(v, b, axes):
    """v x B: in a plane B is B_z, and v x B = (v_y B, -v_x B) (A11.7)."""
    if axes == 2:
        return numbers.vector(v[1] * b, -(v[0] * b))
    return _cross(v, b)


def elliptic_pair(m):
    """(K(m), E(m)) in either arithmetic (decision A10.2): a quantity or a Dual by mathematics.elliptic_integrals
    (proven, nested duals by its slopes); a float by Gauss's AGM; a Jet by the slopes dK/dm = (E - (1 - m) K) /
    (2 m (1 - m)) and dE/dm = (E - K) / (2 m) (A11.10)."""
    if isinstance(m, Quantity):
        return elliptic.k_integral(m), elliptic.e_integral(m)
    if isinstance(m, numbers.Jet):
        k0, e0 = elliptic_pair(m.base)
        b = m.base
        dk = (e0 - (1.0 - b) * k0) / (2.0 * b * (1.0 - b))
        de = (e0 - k0) / (2.0 * b)
        return numbers.Jet(k0, dk * m.slope, m.tag), numbers.Jet(e0, de * m.slope, m.tag)
    a, b, c = 1.0, math.sqrt(1.0 - m), math.sqrt(m)
    total, weight = 0.5 * c * c, 0.5
    for _ in range(40):
        a, b, c = 0.5 * (a + b), math.sqrt(a * b), 0.5 * (a - b)
        weight *= 2.0
        total += weight * c * c
        if abs(c) < 1e-17:
            break
    k = math.pi / (2.0 * a)
    return k, k * (1.0 - total)


def regauged(system):
    """The charges' system in a second gauge, A' = A + grad chi with chi = (1 T) x y (decision A9.2): L' = L + q
    d chi/dt, a total time derivative, so its Euler-Lagrange equations are the same; its canonical momenta are not."""
    from physics.electromagnetism.charge.units import TESLA
    made = ActionSystem(system.coordinates, {**system.parameters, "gauge": Quantity(1.0, TESLA)},
                        system.potential, places=system.places_of, kinetic=system.kinetic,
                        masses=system.masses, name=system.name, rayleigh=getattr(system, "rayleigh", None))
    made.generalized = getattr(system, "generalized", None)
    made.linear_in_v = True
    return made


def _clear(r, ell, squared):
    """r + l, written rho^2 / (r - l) where l is negative, so that no digits cancel (as magnetic._sum_clear)."""
    return r + ell if _lowest(ell) >= 0.0 else squared / (r - ell)


def _lowest(x):
    """The lower end of a value's middle: a Quantity's lower end, a float itself, a dual or jet by its value."""
    while not isinstance(x, (float, int, Quantity)):
        x = x.value
    return float(x.lower) if isinstance(x, Quantity) else float(x)


def element_system(names, axes, params, elements, pulled, uniform=False, outside=()):
    """Tier 9 (decision A8.3): particles joined by springs, contact springs and dashpots, one ActionSystem. q the
    places' components in the order of `names`, particle k of mass params m{k}. Each element is (kind, j, bodies,
    law), its numbers params {key}{j} and its fixed point anchor{j} where it has one body:

    - spring: U = 1/2 k (d - l)^2 + 1/4 c (d - l)^4, d the distance between its ends (A9.1; F = -k x - c x^3);
    - contact spring: s = reach - d; U = 1/2 k s^2 (Hooke) or 8/15 E sqrt(R) s^(5/2) (Hertz) where s > 0, else 0
      (A9.12): a potential of the places, its force continuous at s = 0;
    - drive: U = -F0 cos(Omega t + phi) . x (A9.4), so L holds t;
    - given force: U = -F . x (A2.12);
    - dashpot: R = 1/2 b (d_dot)^2, d_dot the rate at which its ends part (A9.3);
    - drag: R = 1/2 b |v|^2 (A9.3).

    The planet pulls each particle where `pulled` (A5.27), and a uniform field g where `uniform`, as forced_system. A
    Rayleigh function makes the system's integrator RK4 (A10.9)."""
    coordinates = Coordinates(*((f"{name}.{AXIS_NAMES[i]}", METRE) for name in names for i in range(axes)))
    count = len(names)
    potentials = [e for e in elements if e[0] in ("spring", "contact spring", "drive", "given force")]
    dissipations = [e for e in elements if e[0] in ("dashpot", "drag")]

    def places(q, t, p):
        return [numbers.vector(*q[k * axes:(k + 1) * axes]) for k in range(count)]

    def other(xs, j, bodies, p):
        return xs[bodies[1]] if len(bodies) > 1 else getattr(p, f"anchor{j}")

    def potential(q, t, p):
        xs = [_place_vector(q, k * axes, axes) for k in range(count)]
        total = 0.0 * (p.m0 * _dot(xs[0], xs[0]) * p.per_s2)  # a zero of the kind and dimension of an energy
        for kind, j, bodies, law in potentials:
            here = xs[bodies[0]]
            if kind == "drive":
                angle = getattr(p, f"angular_frequency{j}") * t + getattr(p, f"phase{j}", 0.0 * p.per_s2 * 0.0)
                total = total - numbers.cos(angle) * _dot(getattr(p, f"amplitude{j}"), here)
                continue
            if kind == "given force":
                total = total - _dot(getattr(p, f"force{j}"), here)
                continue
            gap = here - other(xs, j, bodies, p)
            d = numbers.sqrt(_dot(gap, gap))
            if kind == "spring":
                x = d - getattr(p, f"rest_length{j}")
                total = total + 0.5 * getattr(p, f"stiffness{j}") * x * x
                cubic = getattr(p, f"cubic{j}", None)
                if cubic is not None:
                    total = total + 0.25 * cubic * x * x * x * x
                continue
            squeeze = getattr(p, f"reach{j}") - d
            if _lowest(squeeze) <= 0.0:  # apart, or touching within the rounding: no force, no energy (A9.12); at
                continue  # touching the Hertz force (4/3) E sqrt(R s) s is below 1e-15 N for s within 1e-18 m
            if law == "hertz":
                total = total + (8.0 / 15.0) * getattr(p, f"modulus{j}") \
                    * numbers.sqrt(getattr(p, f"radius{j}") * squeeze) * squeeze * squeeze  # (8/15) E sqrt(R s) s^2
            else:
                total = total + 0.5 * getattr(p, f"stiffness{j}") * squeeze * squeeze
        if pulled and _within(t, p, "pull"):
            for k in range(count):
                if ("planet", k) not in outside:
                    total = total + planet_u(getattr(p, f"m{k}"), xs[k], p)
        if uniform and _within(t, p, "a"):
            for k in range(count):
                if ("uniform field", k) not in outside:
                    total = total - getattr(p, f"m{k}") * _dot(p.a, xs[k])
        return total

    rayleigh = None
    if dissipations:
        def rayleigh(q, q_dot, t, p):
            xs = [_place_vector(q, k * axes, axes) for k in range(count)]
            vs = [_place_vector(q_dot, k * axes, axes) for k in range(count)]
            total = None
            for kind, j, bodies, _law in dissipations:
                b = getattr(p, f"damping{j}")
                if kind == "drag":
                    term = 0.5 * b * _dot(vs[bodies[0]], vs[bodies[0]])
                else:
                    gap = xs[bodies[0]] - other(xs, j, bodies, p)
                    rate = vs[bodies[0]] - (vs[bodies[1]] if len(bodies) > 1 else 0.0 * vs[bodies[0]])
                    parting = _dot(rate, gap) / numbers.sqrt(_dot(gap, gap))
                    term = 0.5 * b * parting * parting
                total = term if total is None else total + term
            return total

    made = ActionSystem(coordinates, params, potential, places=places, masses=tuple(f"m{k}" for k in range(count)),
                        name=" and ".join(names), rayleigh=rayleigh, method="rk4" if rayleigh is not None else None)
    return made


def _dot(a, b):
    return a.dot(b) if hasattr(a, "dot") else a * b


def _middle(x):
    while hasattr(x, "value") and not isinstance(x, (float, int)):
        x = x.value
    return float(x)


def _acts(t, start, until):
    """Whether a scheduled field acts at t (A0.26): from its moment on, until its end if it has one."""
    now = _middle(t)
    if now < _middle(start):
        return False
    return until is None or now < _middle(until)


class ActionSystem(LagrangianSystem):
    """A LagrangianSystem made from a world of the action's rows, with its start, its integrator, its Rayleigh function
    (or None) and the world it was read from (for the principles report)."""

    def __init__(self, *args, rayleigh=None, world=None, start=None, method=None, parts=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.rayleigh, self.world, self.start, self.method = rayleigh, world, start, method
        self.parts = tuple(parts)  # (the subsystem it heats or None, its Rayleigh function) for each dissipation
        self.probed = True  # its symmetries are judged at a generic state beside the start too (A10.6)
        self.theory, self.variants, self.start_theory, self.share = "newtonian", None, None, None
        self.kinds = ()  # A4: each particle's theory (a mixed world steps each particle in its own)
        self.term_forces = None  # A4: (q, t) -> each potential row's force on each coordinate, floats
        self.coulomb = False  # A19.10: R positively homogeneous of degree one in q_dot, stepped event-driven
        self.slip = None  # A19.10: the slip's direction d (floats) while a piece is stepped, else None
        self.events = []  # A19.10: the states at each stop inside the substeps just taken, for the runs' spans
        self.rows_hamiltonian = None  # A2: (q, p, t, params) -> the `hamiltonian` rows' H, or None
        self.generalized = None  # decision A10.2: (q, q_dot, t, p) -> Q, the forces with no potential, or None
        self.holds = []  # decision I1: (name, kind) of each constraint a multiplier holds, "joint" or "unilateral"
        self.g_values = None  # decision I1: (q, t, p) -> [g_k], each held constraint's g, in q's arithmetic
        self.active = set()  # decision I1: the indices of the held constraints that act now
        self.multipliers = {}  # decision I1: index -> lambda (floats) at the last accelerations
        self.impacts = []  # decision I1: (t, name, the energy the impact takes in J, the substep h) of each impact
        self.ideal_values = None  # decision I2: (q, q_dot, t) -> {edge: the small parameter}, floats
        self.gravitation = None  # decision S1: (members, power, metric) of Tier 5's gravitation over the particles

    # -- A2: a world written as H(q, p): Hamilton's equations from H itself, one seed a component (A10.2, A10.5)
    def hamiltonian(self, q, p, t):
        if self.rows_hamiltonian is None:
            return super().hamiltonian(q, p, t)
        par = self.p(numbers.is_proven(q))
        return self.rows_hamiltonian(q, p, t, par) + self.sign * self.potential(q, t, par)

    def velocities(self, q, p, t):
        """q_dot = dH/dp; the potential holds no p."""
        if self.rows_hamiltonian is None:
            return super().velocities(q, p, t)
        proven = numbers.is_proven(q)
        par = self.p(proven)
        one = Quantity(1.0, DIMENSIONLESS) if proven else 1.0
        found = []
        for i in range(len(p)):
            tag = numbers.new_tag(proven)
            ps = list(p)
            ps[i] = numbers.seeded(ps[i], one, tag)
            found.append(numbers.slope(self.rows_hamiltonian(q, ps, t, par), tag,
                                       par.action.dimension if proven else None))
        return found

    def phase_velocity(self, q, p, t):
        """(dH/dp, -dH/dq)."""
        if self.rows_hamiltonian is None:
            return super().phase_velocity(q, p, t)
        proven = numbers.is_proven(q)
        one = Quantity(1.0, DIMENSIONLESS) if proven else 1.0
        forces = []
        for i in range(len(q)):
            tag = numbers.new_tag(proven)
            qs = list(q)
            qs[i] = numbers.seeded(qs[i], one, tag)
            forces.append(-numbers.slope(self.hamiltonian(qs, p, t), tag, q[i].dimension if proven else None))
        return self.velocities(q, p, t), forces

    def accelerations(self, q, q_dot, t, route=None):
        """q_ddot from M q_ddot = f - dR/dq_dot: the Euler-Lagrange equations with the Rayleigh function's force, each
        derivative by nested duals (A10.2)."""
        if self.active and not numbers.is_proven(q):
            return self._held_accelerations(q, q_dot, t, route)
        if self.rayleigh is None and not self.indefinite and self.generalized is None:
            return super().accelerations(q, q_dot, t, route)
        route = route or ("places" if self.from_places else "lagrangian")
        if route == "places":
            mass, right = self._places_equations(q, q_dot, t)
        else:
            mass, right = self._lagrangian_equations(q, q_dot, t)
        proven = numbers.is_proven(q)
        dims = self._dims(q, q_dot, proven)
        p = self.p(proven)
        held = self._held(q_dot, proven)
        at = list(q_dot) if held is None else held
        for i in range(len(q) if self.rayleigh is not None else 0):
            tag = numbers.new_tag(proven)
            v = list(at)
            v[i] = numbers.seeded(v[i], self._unit(proven), tag)
            right[i] = right[i] - numbers.slope(self.rayleigh(q, v, t, p), tag, dims["v"][i])
        if self.generalized is not None:  # decision A10.2: Q of Lagrange-d'Alembert, a force with no potential
            for i, force in enumerate(self.generalized(q, q_dot, t, p)):
                right[i] = right[i] + force
        return self._solve(mass, right)

    # -- decision I1: constraints held by Lagrange multipliers --------------------------------------------------------
    def _free_accelerations(self, q, q_dot, t, route=None):
        """(M, a0): the mass matrix and the accelerations with no multiplier, floats."""
        held, self.active = self.active, set()
        try:
            a0 = [_number(x) for x in self.accelerations(q, q_dot, t, route)]
            zeros = [0.0] * len(q)
            mass = self._lagrangian_equations([_number(x) for x in q], zeros, _number(t))[0]
        finally:
            self.active = held
        return [[_number(x) for x in row] for row in mass], a0

    def _gradients(self, q, t, which):
        """grad g_k for each k in `which`, by one dual a coordinate, floats."""
        p = self.p(False)
        q = [_number(x) for x in q]
        rows = {k: [0.0] * len(q) for k in which}
        for i in range(len(q)):
            tag = numbers.new_tag(False)
            qs = list(q)
            qs[i] = numbers.seeded(q[i], 1.0, tag)
            values = self.g_values(qs, _number(t), p)
            for k in which:
                rows[k][i] = _number(numbers.slope(values[k], tag))
        return rows

    def _curvatures(self, q, q_dot, t, which):
        """q_dot . (d2 g_k/dq2) q_dot for each k in `which`, by nested duals along q_dot (scleronomic g), floats."""
        p = self.p(False)
        inner, outer = numbers.new_tag(False), numbers.new_tag(False)
        qs = [numbers.seeded(numbers.seeded(_number(x), _number(v), inner), _number(v), outer)
              for x, v in zip(q, q_dot)]
        values = self.g_values(qs, _number(t), p)
        return {k: _number(numbers.slope(numbers.slope(values[k], outer), inner)) for k in which}

    def _held_accelerations(self, q, q_dot, t, route=None):
        """M a = f + G^T lambda with G a = -q_dot . H q_dot on the active constraints (index three reduced to index
        one); each lambda is kept in self.multipliers for the release test (a unilateral one acts while it is >= 0)."""
        mass, a0 = self._free_accelerations(q, q_dot, t, route)
        which = sorted(self.active)
        grads = self._gradients(q, t, which)
        curv = self._curvatures(q, q_dot, t, which)
        ys = {k: list(linear.solve(mass, grads[k])) for k in which}
        a_mat = [[sum(g * y for g, y in zip(grads[k], ys[l])) for l in which] for k in which]
        b = [-(sum(g * a for g, a in zip(grads[k], a0)) + curv[k]) for k in which]
        lam = linear.general_solve(a_mat, b)
        self.multipliers = {k: _number(x) for k, x in zip(which, lam)}
        out = list(a0)
        for k, lk in zip(which, lam):
            out = [o + _number(lk) * y for o, y in zip(out, ys[k])]
        return out

    def _project(self, state, which):
        """The state put back on the held constraints: q by Newton's steps along M^-1 G^T, then q_dot onto G q_dot =
        0 (the multiplier's impulse, the least change in the kinetic metric)."""
        if not which:
            return state
        q, v, t = [_number(x) for x in state.q], [_number(x) for x in state.q_dot], state.t
        mass = [[_number(x) for x in row] for row in self._lagrangian_equations(q, [0.0] * len(q), _number(t))[0]]
        for _ in range(4):
            g = self.g_values(q, _number(t), self.p(False))
            if max(abs(_number(g[k])) for k in which) < 1e-13:
                break
            grads = self._gradients(q, t, which)
            ys = {k: list(linear.solve(mass, grads[k])) for k in which}
            a_mat = [[sum(a * y for a, y in zip(grads[k], ys[l])) for l in which] for k in which]
            mu = linear.general_solve(a_mat, [_number(g[k]) for k in which])
            for k, m in zip(which, mu):
                q = [x - _number(m) * y for x, y in zip(q, ys[k])]
        v = self._velocity_onto(q, v, t, which, mass)
        return State(q, v, t)

    def _velocity_onto(self, q, v, t, which, mass=None, keep=()):
        """q_dot with G q_dot = 0 on `which`, by the least change in the kinetic metric (an inelastic impulse)."""
        if not which:
            return v
        if mass is None:
            mass = [[_number(x) for x in row] for row in
                    self._lagrangian_equations(q, [0.0] * len(q), _number(t))[0]]
        grads = self._gradients(q, t, which)
        ys = {k: list(linear.solve(mass, grads[k])) for k in which}
        a_mat = [[sum(a * y for a, y in zip(grads[k], ys[l])) for l in which] for k in which]
        nu = linear.general_solve(a_mat, [sum(g * x for g, x in zip(grads[k], v)) for k in which])
        for k, n in zip(which, nu):
            v = [x - _number(n) * y for x, y in zip(v, ys[k])]
        return v

    def _energy(self, q, v, t):
        return _number(self.energy_function([_number(x) for x in q], [_number(x) for x in v], _number(t)))

    def _settle(self, state, tol=1e-9):
        """The active set at a state: every joint; each unilateral constraint that is closed (g <= tol) and not
        opening (g_dot <= tol); then, one at a time, the unilateral one whose multiplier pulls (lambda < 0) is let go."""
        q, v = [_number(x) for x in state.q], [_number(x) for x in state.q_dot]
        g = [_number(x) for x in self.g_values(q, _number(state.t), self.p(False))]
        which = [k for k, (_name, kind) in enumerate(self.holds) if kind == "joint" or g[k] <= tol]
        if not which:
            self.active = set()
            return
        grads = self._gradients(q, state.t, which)
        active = {k for k in which if self.holds[k][1] == "joint" or
                  sum(a * b for a, b in zip(grads[k], v)) <= tol}
        while True:
            self.active = set(active)
            if not active:
                return
            self.accelerations(q, v, state.t)
            pulling = [k for k in active if self.holds[k][1] == "unilateral" and self.multipliers.get(k, 0.0) < 0.0]
            if not pulling:
                return
            active.discard(min(pulling, key=lambda k: self.multipliers[k]))

    def unilateral_substep(self, step, phase, h):
        """One substep of a world with held constraints (decision I1), event-driven: [the phase at each event, ...,
        the phase at the substep's end]. An event is a unilateral constraint that closes (g falls below 0) or lets go
        (its multiplier falls below 0); each is found by bisection on the step's length, as Coulomb's stops (A19.10)."""
        def advance(state, s):
            if self.coulomb:
                *_, end = self.coulomb_substep(step, self.to_phase(state), s)
                return self.to_state(end)
            return step(self, state, s)

        out, state, left = [], self.to_state(phase), h
        state = State([_number(x) for x in state.q], [_number(x) for x in state.q_dot], state.t)
        for _ in range(64):
            self._settle(state)
            active = set(self.active)

            def event(s):
                self.active = set(active)
                end = advance(state, s)
                g = [_number(x) for x in self.g_values([_number(x) for x in end.q], _number(end.t), self.p(False))]
                closes = [k for k, (_n, kind) in enumerate(self.holds)
                          if kind == "unilateral" and k not in active and g[k] < -1e-12]
                # decision I13: a held set with a corner (max(y, x) >= 0) opens where the motion passes the corner;
                # its g rises above 0 along the held branch, and the constraint lets go there, unprojected
                opened = [k for k in active if self.holds[k][1] == "unilateral" and g[k] > 1e-9]
                lets_go = []
                if active:
                    self.accelerations([_number(x) for x in end.q], [_number(x) for x in end.q_dot], end.t)
                    lets_go = [k for k in active if self.holds[k][1] == "unilateral" and self.multipliers[k] < 0.0]
                self.active = set(active)
                return end, closes, lets_go, opened

            end, closes, lets_go, opened = event(left)
            if not closes and not lets_go and not opened:
                out.append(self.to_phase(self._project(end, sorted(active))))
                return out
            lo, hi = 0.0, left
            for _k in range(60):
                mid = 0.5 * (lo + hi)
                _e, c, l, o = event(mid)
                if c or l or o:
                    hi = mid
                else:
                    lo = mid
                if hi - lo <= 1e-12 * max(left, 1e-300):
                    break
            end, closes, lets_go, opened = event(hi)
            end = self._project(end, sorted(active - set(opened)))
            if closes:  # the impact law: perfectly inelastic on the closing constraints, the held ones kept
                q, v = list(end.q), list(end.q_dot)
                before = self._energy(q, v, end.t)
                g = [_number(x) for x in self.g_values(q, _number(end.t), self.p(False))]
                hit = [k for k in closes if g[k] <= 1e-9]
                q_on = self._project(State(q, v, end.t), sorted(active | set(hit)))
                v = self._velocity_onto(q_on.q, v, end.t, sorted(active | set(hit)))
                after = self._energy(q_on.q, v, end.t)
                for k in hit:
                    self.impacts.append((_number(end.t), self.holds[k][0], (before - after) / len(hit), h))
                end = State(q_on.q, v, end.t)
            out.append(self.to_phase(end))
            state, left = end, left - hi
            if left <= 1e-15 * h:
                return out
        raise ValueError(f"more than 63 events in one substep of {h:.3g} s at t = {_number(state.t):.6g} s: the "
                         "unilateral constraints chatter; take a smaller step (decision I1)")

    def _held(self, q_dot, proven=False):
        """Where R's force is read (A19.10): at q_dot (None), or at the slip's direction d where q_dot . d <= 0. R is
        homogeneous of degree one, so its force is of degree zero and the same at d as at any positive multiple; the
        force held through the stop makes each piece's right side smooth up to the event."""
        if self.slip is None or proven or sum(_number(v) * d for v, d in zip(q_dot, self.slip)) > 0.0:
            return None
        return list(self.slip)

    def coulomb_substep(self, step, phase, h):
        """One substep of a world with Coulomb's friction (A19.10), event-driven: [the phase at each stop, ...,
        the phase at the substep's end]. `step` is the integrator's step on a State."""
        out, state, left = [], self.to_state(phase), h
        for _ in range(16):  # each pass ends the substep or reaches a stop
            v = [_number(x) for x in state.q_dot]
            if any(v):
                size = math.sqrt(sum(x * x for x in v))
                d = [x / size for x in v]
            else:
                d = self.unstick(list(state.q), state.t)
                if d is None:  # f lies in dR(0): friction holds the world at rest
                    out.append(self.to_phase(State(state.q, [0.0 * x for x in state.q_dot], state.t + left)))
                    return out
            self.slip = d
            try:
                end = step(self, state, left)
                if _along(end.q_dot, d) > 0.0:
                    out.append(self.to_phase(end))
                    return out
                tau = _stop(lambda s: _along(step(self, state, s).q_dot, d), left)
                stop = step(self, state, tau)
            finally:
                self.slip = None
            state = State(stop.q, [0.0 * x for x in stop.q_dot], state.t + tau)
            out.append(self.to_phase(state))
            left = left - tau
        raise ValueError(f"more than 15 stops in one substep of {h:.3g} s at t = {_number(state.t):.6g} s: the "
                         "friction chatters; take a smaller step (A19.10)")

    def unstick(self, q, t):
        """At rest (A19.10): None where the other forces f lie in Coulomb's set dR(0), else the direction w of the
        would-be motion, M w = f normalised. The test is f . w <= R(q, w): exact for an isotropic R, c |v| a
        particle in Cartesian coordinates (checked at build)."""
        zeros = [0.0] * len(q)
        if self.from_places:
            mass, right = self._places_equations(q, zeros, t)
        else:
            mass, right = self._lagrangian_equations(q, zeros, t)
        f = [_number(x) for x in right]
        a = [_number(x) for x in self._solve(mass, list(right))]
        size = math.sqrt(sum(x * x for x in a))
        if size == 0.0:
            return None
        w = [x / size for x in a]
        hold = _number(self.rayleigh(q, w, t, self.p(False)))
        return None if sum(fi * wi for fi, wi in zip(f, w)) <= hold else w

    @property
    def indefinite(self):
        """Whether a mass is negative (A2.2 bent): M is then indefinite, solved by elimination with nonzero pivots
        in place of L D L^T, which takes a positive-definite M (A10.3)."""
        p = self.p(False)
        return any(getattr(p, name) < 0.0 for name in self.masses)

    def _solve(self, mass, right):
        return linear.general_solve(mass, right) if self.indefinite else linear.solve(mass, right)

    def velocities(self, q, p, t):
        """q_dot = M^-1 (p - b), M indefinite where a mass is negative (A2.2 bent). Special-relativistic (free particles
        alone, in Cartesian coordinates): p - b = gamma m v inverted in closed form, v = (p - b)/sqrt(m^2 + |p - b|^2/c^2),
        in whichever arithmetic q and p are given; M moves with v there, so M^-1 (p - b) would not invert it."""
        if POST_NEWTONIAN in self.kinds:
            return self._post_newtonian_velocities(q, p, t)
        if "special_relativistic" in self.kinds:
            proven = numbers.is_proven(q)
            par = self.p(proven)
            offset = self.momenta(q, self._zero_velocities(q, proven), t)
            axes = len(q) // len(self.masses)
            out = []
            for k, name in enumerate(self.masses):
                part = [p[k * axes + i] - offset[k * axes + i] for i in range(axes)]
                m = getattr(par, name)
                if self.kinds[k] != "special_relativistic":  # A4: a Newtonian particle of a mixed world, v = p/m
                    out.extend(c / m for c in part)
                    continue
                square = part[0] * part[0]
                for c in part[1:]:
                    square = square + c * c
                scale = numbers.sqrt(m * m + square / (par.c * par.c))
                out.extend(c / scale for c in part)
            return out
        if not self.indefinite:
            return super().velocities(q, p, t)
        mass, offset = self.mass_and_offset(q, t)
        return linear.general_solve(mass, [pi - bi for pi, bi in zip(p, offset)])

    def _post_newtonian_velocities(self, q, p, t):
        """Decision S2: q_dot from p = dL/dq_dot of the first post-Newtonian L, by Newton's method from the Newtonian
        guess M0^-1 (p - b): L's velocity terms beyond the quadratic are of order v^2/c^2 and G M/(r c^2) of it, so
        each iteration gains that factor squared; the iterations stop where the correction is below 4e-16 of |q_dot|
        (floats), or after four (nested duals and ranges); a proven v is then widened by its last correction."""
        proven = numbers.is_proven(q)
        mass, offset = self.mass_and_offset(q, t)
        v = linear.solve(mass, [pi - bi for pi, bi in zip(p, offset)])
        n = len(q)
        dims = self._dims(q, v, proven)
        for _ in range(4 if proven else 8):
            mass = [[None] * n for _ in range(n)]
            for i in range(n):
                for j in range(i, n):
                    inner, outer = numbers.new_tag(proven), numbers.new_tag(proven)
                    w = list(v)
                    w[i] = numbers.seeded(w[i], self._unit(proven), inner)
                    w[j] = numbers.seeded(w[j], self._unit(proven), outer)
                    value = self.lagrangian(q, w, t)
                    mass[i][j] = mass[j][i] = numbers.slope(numbers.slope(value, outer, dims["v"][j]), inner,
                                                            dims["v"][i])
            residual = [m - pi for m, pi in zip(self.momenta(q, v, t), p)]
            correction = linear.solve(mass, residual)
            v = [a - b for a, b in zip(v, correction)]
            size = max((abs(_number(c)) for c in correction), default=0.0)
            scale = max((abs(_number(a)) for a in v), default=0.0) or 1.0
            if not proven and size <= 4e-16 * scale:
                break
        if proven:  # each v is widened by its last correction: Newton's map contracts by kappa <= (v/c)^2 + 3 G M/(r c^2)
            v = [_widened(a, c) for a, c in zip(v, correction)]  # < 1/2 in the domain of 1PN, so the root lies within
        return v  # kappa/(1 - kappa) |c| <= |c| of the last iterate (the contraction mapping theorem)

    def powers(self, q, q_dot, t):
        """[(the subsystem or None, P)]: the power each Rayleigh function takes from the motion, P = q_dot . dR/dq_dot
        (Lagrange-d'Alembert: dE/dt = -P), by one dual along q_dot itself, floats or nested duals as given."""
        p = self.p(False)
        out = []
        held = self._held(q_dot)
        for into, part in self.parts:
            if held is not None:  # A19.10: P = q_dot . dR/dq_dot(d), held through the stop
                total = 0.0
                for i, v in enumerate(q_dot):
                    tag = numbers.new_tag(False)
                    w = list(held)
                    w[i] = numbers.seeded(w[i], 1.0, tag)
                    total = total + v * numbers.slope(part(q, w, t, p), tag)
                out.append((into, total))
                continue
            tag = numbers.new_tag(False)
            out.append((into, numbers.slope(part(q, [numbers.seeded(v, v, tag) for v in q_dot], t, p), tag)))
        return out

    def power_rates(self, q, q_dot, t):
        """[(the subsystem or None, P, dP/dt)] along the motion: the state seeded by its own rates (q_dot, q_ddot, 1).
        At rest with no slip (A19.10: held by friction) P and dP/dt are zero."""
        if self.coulomb and self.slip is None and not any(_number(v) for v in q_dot):
            return [(into, 0.0, 0.0) for into, _ in self.parts]
        a = [_number(x) for x in self.accelerations(list(q), list(q_dot), t)]
        tag = numbers.new_tag(False)
        qs = [numbers.seeded(x, v, tag) for x, v in zip(q, q_dot)]
        vs = [numbers.seeded(v, ai, tag) for v, ai in zip(q_dot, a)]
        return [(into, _number(pw), _number(numbers.slope(pw, tag)))
                for into, pw in self.powers(qs, vs, numbers.seeded(t, 1.0, tag))]

    def rayleigh_value(self, q, q_dot, t):
        """R at the state (zero where the world has none)."""
        if self.rayleigh is None:
            return 0.0
        return self.rayleigh(q, q_dot, t, self.p(numbers.is_proven(q)))


def _widened(value, correction):
    """A proven value moved outward by the upper end of |correction| (a Quantity); nested duals are left as they are."""
    if isinstance(value, Quantity) and isinstance(correction, Quantity):
        size = max(abs(correction.lower), abs(correction.upper))
        return value.widened_by(Quantity(size, correction.dimension))
    return value


SPEED_OF_LIGHT = 299792458.0  # m/s, exact (SI 2019)
ADAPTIVE = "adaptive"  # a world placed on the grid by its states and handed over mid-run (milestone A4)
POST_NEWTONIAN = "post_newtonian"
VARIANTS = ("newtonian", "special_relativistic", POST_NEWTONIAN)  # the theories of axis one an action world is
# stepped in (decision S2: post-Newtonian where the world has gravitation by our law)


def eih(here, velocities, p, members, kinds):
    """Decision S2: the terms of order 1/c^2 of the Einstein-Infeld-Hoffmann Lagrangian of the members' gravitation
    (Einstein, Infeld and Hoffmann, Ann. Math. 39, 65, 1938; Landau and Lifshitz, Fields, section 106, eq. 106.17):

        L_1PN = sum_a m_a v_a^4 / 8c^2
              + sum_{a<b} (G m_a m_b / 2 r_ab c^2) [3 (v_a^2 + v_b^2) - 7 v_a . v_b - (v_a . n_ab)(v_b . n_ab)]
              - sum_a sum_{b != a} sum_{c != a} G^2 m_a m_b m_c / (2 c^2 r_ab r_ac)

    A particle's own kinetic term is taken where the particle is post-Newtonian; a pair's or a triple's term where any
    of its particles is (the coupling lives at the lowest common ancestor, A4.7). Harmonic coordinates; a body held on
    a path (`place_by`) moves at its path's rate."""
    pnk = [kind == POST_NEWTONIAN for kind in kinds]
    c2 = p.c * p.c
    total = 0.0 * p.joule
    for k in members:
        if pnk[k]:
            v2 = velocities[k].dot(velocities[k])
            total = total + getattr(p, f"m{k}") * v2 * v2 / (8.0 * c2)
    distance = {}
    for a, i in enumerate(members):
        for j in members[a + 1:]:
            d = here[i] - here[j]
            r = numbers.sqrt(d.dot(d))
            distance[(i, j)] = distance[(j, i)] = r
            if not (pnk[i] or pnk[j]):
                continue
            vi, vj = velocities[i], velocities[j]
            ni, nj = vi.dot(d) / r, vj.dot(d) / r
            bracket = 3.0 * (vi.dot(vi) + vj.dot(vj)) - 7.0 * vi.dot(vj) - ni * nj
            total = total + p.G * getattr(p, f"m{i}") * getattr(p, f"m{j}") / (2.0 * r * c2) * bracket
    for a in members:
        for b in members:
            for c in members:
                if b == a or c == a or not (pnk[a] or pnk[b] or pnk[c]):
                    continue
                total = total - (p.G * p.G * getattr(p, f"m{a}") * getattr(p, f"m{b}") * getattr(p, f"m{c}")
                                 / (2.0 * c2 * distance[(a, b)] * distance[(a, c)]))
    return total


def build(text):
    """The ActionSystem of a world's JSON text (simulation/language/action.encode). An adaptive world gets one system
    a theory of VARIANTS, sharing `variants`, the one its start lies in first (simulation/handover.py)."""
    world = json.loads(text)
    if world.get("theory") != ADAPTIVE:
        forced = world.get("theory")
        return _build(world, "special_relativistic" if forced in ("special", "special_relativistic")
                      else POST_NEWTONIAN if forced == POST_NEWTONIAN else "newtonian")
    variants = Variants(world)
    from simulation.solvers import handover
    start = handover.start_theory(variants["newtonian"], world.get("precision"))
    variants.start, variants.share = start, world.get("precision")
    for system in variants.values():
        system.start_theory, system.share = start, variants.share
    return variants[start]


class Variants(dict):
    """A4: an adaptive world's systems, one a tuple of the particles' theories (each from VARIANTS), built when a
    handover first needs it; a theory's name alone stands for every particle in it. Each particle of an adaptive
    world is a subsystem of its own on axis one and crosses alone; the rows that join particles couple them."""

    def __init__(self, world):
        super().__init__()
        self.world, self.size = world, max(1, len(world["particles"]))
        self.start, self.share = None, None

    def __missing__(self, key):
        if isinstance(key, str):
            return self[(key,) * self.size]
        system = _build(self.world, key)
        system.variants, system.start_theory, system.share = self, self.start, self.share
        self[key] = system
        return system


def _build(world, theory):
    """The ActionSystem of a world in one theory: Newtonian, 1/2 m |v|^2 a particle, or special-relativistic,
    m c^2 (1 - sqrt(1 - v^2/c^2)) a particle, written beta^2/(1 + sqrt(1 - beta^2)) so no digits cancel at small v."""
    axes = world["axes"]
    params, coordinates, start_q, start_rate = {}, [], [], []
    constants = [value_of(c) for c in world.get("constants", [])]
    for k, c in enumerate(constants):
        params[f"c{k}"] = c
    anchors = {a["name"]: value_of(a["place"]) for a in world["anchors"]}
    for k, (name, place) in enumerate(anchors.items()):
        params[f"anchor{k}"] = place
    anchor_index = {name: k for k, name in enumerate(anchors)}
    rods = {c["bodies"][0]: c for c in world["constraints"] if c["kind"] == "rod"}
    makers = []  # one function a particle: (q, t, p, env) -> its place
    masses = []
    for k, particle in enumerate(world["particles"]):
        name = particle["name"]
        params[f"m{k}"] = quantity(particle["mass"])
        masses.append(f"m{k}")
        weighs = particle.get("data", {}).get("gravitational_mass")  # A5.48: the gravitational mass, where stated apart
        params[f"mg{k}"] = params[f"m{k}"] if weighs is None else value_of(weighs)
        place, velocity = value_of(particle["place"]), value_of(particle["velocity"])
        if particle["held"] == "by":
            makers.append(_by(particle["data"]["tree"]["tree"]))
        elif name in rods:
            rod = rods[name]
            anchor = anchor_index[rod["data"]["anchor"]["text"]]
            length = rod["data"]["length"]["tree"]
            offset = len(coordinates)
            coordinates.append((f"{name}.theta", DIMENSIONLESS))
            theta, rate = _rod_start(place, velocity, anchors[rod["data"]["anchor"]["text"]])
            start_q.append(theta)
            start_rate.append(rate)
            makers.append(_rod(offset, anchor, length))
        else:
            offset = len(coordinates)
            for i in range(axes):
                coordinates.append((f"{name}.{AXIS_NAMES[i]}", METRE))
                start_q.append(place[i] if axes > 1 else place)
                start_rate.append(velocity[i] if axes > 1 else velocity)
            makers.append(_free(offset, axes))
    for c in world.get("coordinates", []):
        start = quantity(c["start"])
        coordinates.append((c["name"], start.dimension))  # decision A8.7: an angle or a length, its start's unit
        start_q.append(start)
        start_rate.append(quantity(c["rate"]))
    names = {p["name"]: k for k, p in enumerate(world["particles"])}
    coordinate_index = {name: i for i, (name, _) in enumerate(coordinates)}
    potentials = [t["data"]["tree"]["tree"] for t in world["terms"] if t["kind"] == "potential"]
    extras = [t["data"]["tree"]["tree"] for t in world["terms"] if t["kind"] == "lagrangian"]
    hamiltonians = [t["data"]["tree"]["tree"] for t in world["terms"] if t["kind"] == "hamiltonian"]
    params["action"] = Quantity(1.0, Dimension(2, -1, mass=1))  # J s, a momentum conjugate to a coordinate (A2)
    planet = next((t["data"]["planet"]["text"] for t in world["terms"] if t["kind"] == "planet field"), None)
    if planet is not None:
        params["gm"], params["radius"] = PLANETS[planet]
    gravitation = None
    found = next((t for t in world["terms"] if t["kind"] == "gravitation"), None)
    if found is not None:  # decision S1: Tier 5's pair potentials over the particles with a mass (A5.8, A5.3, A1.14)
        from mathematics.geometry.metric import METRICS
        from physics.gravitation.units import G
        power = (found["data"].get("power") or {}).get("count", 2)
        params["G"], params["reach"] = G, Quantity(1.0, METRE)
        if found["data"].get("reach") is not None:  # decision S3: where a bent power's pull equals Newton's (A5.3)
            params["reach"] = value_of(found["data"]["reach"])
        gravitation = (tuple(k for k, x in enumerate(world["particles"]) if x["mass"] is not None), power,
                       METRICS["euclidean"])
    field = next((t for t in world["terms"] if t["kind"] == "gravity field"), None)
    if field is not None:
        params["gravity"] = value_of(field["data"]["g"])
    params["joule"] = Quantity(1.0, Dimension(2, -2, mass=1))  # the zero of an energy is 0 J
    params["watt"] = Quantity(1.0, Dimension(2, -3, mass=1))  # the zero of a Rayleigh function is 0 W
    dissipations = [t for t in world["nonvariational"] if t["kind"] == "dissipation"]
    rayleighs = [t["data"]["tree"]["tree"] for t in dissipations]
    context = _Context(names, anchor_index, coordinate_index, makers, axes)

    def places(q, t, p):
        return [maker(q, t, p, context) for maker in makers]

    # Decision A9.1: a turning frame. The rows' places are places in the turning axes; T is read from the places in
    # the frame of the stars, x = R(t) y, so T = 1/2 m |y_dot + Omega x y|^2 and Euler-Lagrange gives the Coriolis and
    # centrifugal forces (A10.12, physics.analytical.frames). U and the rows' expressions read the turning places.
    frame = next((t for t in world["terms"] if t["kind"] == "turning frame"), None)
    seen = places
    if frame is not None:
        rate = frame["data"].get("rate")
        params["spin"] = quantity(rate) if rate is not None else SIDEREAL_RATES[planet]  # A5.30: its sidereal rate
        if frame["data"].get("latitude") is not None:
            params["latitude"] = quantity(frame["data"]["latitude"])
            seen = on_turning_planet(places)  # A10.12: the ground's axes, east, up, north
        else:
            seen = turning(places, "spin")  # A10.12: plane axes turning about the axis out of the plane

    compiled_potentials = [_compile_tree(tree, context) for tree in potentials]
    mg_attrs = tuple(f"mg{k}" for k in range(len(world["particles"])))

    def potential(q, t, p):
        total = 0.0 * p.joule
        here = places(q, t, p)
        for fn in compiled_potentials:
            total = total + fn(q, t, p, here, None, None)
        if planet is not None:
            for attr, x in zip(mg_attrs, here):
                total = total + planet_pull(getattr(p, attr), x, p.gm, p.radius)  # A5.48
        if field is not None:  # A2.14: U = -m g . x on every body
            for attr, x in zip(mg_attrs, here):
                total = total - getattr(p, attr) * _dot(p.gravity, x)  # A5.48
        if gravitation is not None:
            total = total + gravitation_u(here, t, p, gravitation)
        return total

    kinetic = None
    kinds = tuple(theory) if isinstance(theory, tuple) else (theory,) * len(world["particles"])
    special = "special_relativistic" in kinds
    pn = POST_NEWTONIAN in kinds
    if pn and (gravitation is None or gravitation[1] != 2):  # decision S2: the expansion of GR's inverse square
        raise ValueError("post-Newtonian stepping expands general relativity's weak field about Newton's inverse "
                         "square in three axes: it needs `gravitation on` with our law (A5.3, A1.14 unbent)")
    if pn and any(p.get("data", {}).get("gravitational_mass") for p in world["particles"]):
        raise ValueError("post-Newtonian stepping expands general relativity, which holds one mass: a gravitational "
                         "mass apart from the inertial one (A5.48 bent) has no expansion")
    light = next((t for t in world["terms"] if t["kind"] == "speed of light"), None)
    if special or pn or light is not None:  # the world's own c where a `speed_of_light` row sets it, else ours
        params["c"] = quantity(light["data"]["c"]) if light is not None else Quantity(SPEED_OF_LIGHT, Dimension(1, -1))
    by_hand = None
    if hamiltonians:
        compiled_hamiltonians = [_compile_tree(tree, context) for tree in hamiltonians]

        def rows_h(q, momenta, t, p):
            total = 0.0 * p.joule
            for fn in compiled_hamiltonians:
                total = total + fn(q, t, p, None, None, momenta)
            return total
        rows_h.joined = _joined(hamiltonians, coordinate_index)
        by_hand = _legendre(rows_h)

    if extras or special or hamiltonians or pn:
        compiled_extras = [_compile_tree(tree, context) for tree in extras]

        def kinetic(q, q_dot, t, p):
            here = places(q, t, p)
            moving = _velocities(places, q, q_dot, t, p)
            inertial = moving if seen is places else _velocities(seen, q, q_dot, t, p)  # decision A9.1: T, stars
            total = 0.0 * p.joule if by_hand is None else by_hand(q, q_dot, t, p)
            for name, v, kind in zip(masses, inertial, kinds):
                if by_hand is not None:  # A2: H's kinetic part stands for the particles' 1/2 m |v|^2
                    break
                m = getattr(p, name)
                if kind == "special_relativistic":  # A0.1 relaxed: the free particle's action -m c^2 integral of dt/gamma, plus m c^2
                    beta2 = v.dot(v) / (p.c * p.c)
                    total = total + m * p.c * p.c * beta2 / (1.0 + numbers.sqrt(1.0 - beta2))
                else:
                    total = total + 0.5 * m * v.dot(v)
            if pn:  # decision S2: the first post-Newtonian terms of the particles' gravitation (EIH)
                total = total + eih(here, inertial, p, gravitation[0], kinds)
            for fn in compiled_extras:
                total = total + fn(q, t, p, here, moving, None)
            return total

    rayleigh = None
    if rayleighs:
        compiled_rayleighs = [_compile_tree(tree, context) for tree in rayleighs]

        def rayleigh(q, q_dot, t, p):
            here = places(q, t, p)
            moving = _velocities(places, q, q_dot, t, p)
            total = 0.0 * p.watt
            for fn in compiled_rayleighs:
                total = total + fn(q, t, p, here, moving, None)
            return total

    def one(tree):
        fn = _compile_tree(tree, context)

        def part(q, q_dot, t, p):
            here = places(q, t, p)
            return fn(q, t, p, here, _velocities(places, q, q_dot, t, p), None)
        return part

    holds = [c for c in world["constraints"] if c["kind"] in ("joint", "unilateral")]  # decision I1
    hold_trees = [c["data"]["tree"]["tree"] for c in holds]
    ideals = [t for t in world["terms"] if t["kind"] == "idealization"]  # decision I2

    parts = [((d["data"].get("into") or {}).get("text"), one(d["data"]["tree"]["tree"])) for d in dissipations]
    negative = any(quantity(p["mass"]).upper < 0.0 for p in world["particles"])
    method = "rk4" if rayleigh is not None or negative or holds else None  # a variational step needs a positive M
    # (A10.9); a held constraint's multiplier is solved at each stage (decision I1)
    if world.get("integrator"):
        method = world["integrator"]  # decision A9.1: the integrator the `theory` row names
    made = ActionSystem(Coordinates(*coordinates), params, potential, places=seen, masses=tuple(masses),
                        kinetic=kinetic, name=world.get("name", "the world"), rayleigh=rayleigh, world=world,
                        start=(start_q, start_rate), method=method, parts=parts)
    made.theory, made.kinds = theory, kinds

    def term_forces(q, t):
        """A4: each potential row's force on each coordinate, -dU_row/dq_i by one dual a coordinate, floats."""
        par = made.p(False)
        out = []
        for fn in compiled_potentials:
            row = []
            for i in range(len(q)):
                tag = numbers.new_tag(False)
                qs = list(q)
                qs[i] = numbers.seeded(q[i], 1.0, tag)
                row.append(-_number(numbers.slope(fn(qs, t, par, places(qs, t, par), None, None), tag)))
            out.append(row)
        return out

    made.term_forces = term_forces
    if holds:  # decision I1
        compiled_holds = [_compile_tree(tree, context) for tree in hold_trees]

        def g_values(q, t, p):
            here = places(q, t, p)
            return [fn(q, t, p, here, None, None) for fn in compiled_holds]
        made.g_values = g_values
        made.holds = [(c["label"].split(":")[0], c["kind"]) for c in holds]
        made.unilateral = True
    if ideals:  # decision I2
        compiled_ideals = [(i["data"]["edge"]["text"], _compile_tree(i["data"]["tree"]["tree"], context)) for i in ideals]

        def ideal_values(q, q_dot, t):
            par = made.p(False)
            q = [_number(x) for x in q]
            t_num = _number(t)
            here = places(q, t_num, par)
            moving = _velocities(places, q, [_number(v) for v in q_dot], t_num, par)
            return {edge_text: _number(fn(q, t_num, par, here, moving, None)) for edge_text, fn in compiled_ideals}
        made.ideal_values = ideal_values
    if hamiltonians:
        made.rows_hamiltonian = rows_h
        _check_quadratic(made, rows_h, start_q)
    if special and (rods or holds or world.get("coordinates") or any(x["held"] for x in world["particles"])):
        raise ValueError("special-relativistic stepping holds free particles alone (milestone A4): no constraint, "
                         "coordinate or place_by")
    if (special or pn) and method is None:  # A10.9: T is not quadratic in v, so M moves with v and Verlet's split fails
        made.method = "implicit-midpoint"
    made.gravitation = gravitation
    if rayleigh is not None:
        made.coulomb = _coulomb(made, start_q, start_rate)
    return made


def _terms(tree):
    """The additive terms of a tree: its sums and differences opened, a negation kept with its term."""
    if "op" in tree and tree["op"] in "+-":
        return _terms(tree["a"]) + _terms(tree["b"])
    if "neg" in tree:
        return _terms(tree["neg"])
    return [tree]


def _momenta_in(tree):
    if isinstance(tree, dict):
        found = {tree["mom"]} if "mom" in tree else set()
        for value in tree.values():
            found |= _momenta_in(value)
        return found
    if isinstance(tree, list):
        return set().union(*(_momenta_in(v) for v in tree)) if tree else set()
    return set()


def _joined(trees, coordinate_index):
    """The pairs (i, j), i < j, of momenta some one additive term of H holds together: elsewhere d2H/dp_i dp_j = 0."""
    pairs = set()
    for tree in trees:
        for term in _terms(tree):
            held = sorted(coordinate_index[name] for name in _momenta_in(term))
            pairs |= {(a, b) for a in held for b in held if a < b}
    return pairs


def _h_parts(rows_h, q, t, p):
    """(H0, g, K) of the rows' H at p = 0: its value, dH/dp and d2H/dp2, by one and two nested seeds (A10.2)."""
    proven = numbers.is_proven(q)
    one = Quantity(1.0, DIMENSIONLESS) if proven else 1.0
    n = len(q)
    zeros = []
    pers = []
    for qi in q:
        qdim = qi.dimension if proven and hasattr(qi, "dimension") else DIMENSIONLESS
        pdim = p.action.dimension / qdim if proven else None
        zeros.append(Quantity(0.0, pdim) if proven else 0.0)
        pers.append(pdim)
    base = list(zeros)
    h0 = rows_h(q, base, t, p)
    g = []
    for i in range(n):
        tag = numbers.new_tag(proven)
        ps = list(base)
        ps[i] = numbers.seeded(zeros[i], one, tag)
        g.append(numbers.slope(rows_h(q, ps, t, p), tag, pers[i]))
    k = [[None] * n for _ in range(n)]
    for i in range(n):
        for j in range(i, n):
            if j != i and (i, j) not in getattr(rows_h, "joined", {(i, j)}):  # no term holds both: K_ij = 0
                zero_k = Quantity(0.0, p.joule.dimension / (pers[i] * pers[j])) if proven else 0.0
                k[i][j] = k[j][i] = zero_k
                continue
            inner, outer = numbers.new_tag(proven), numbers.new_tag(proven)
            ps = list(base)
            ps[i] = numbers.seeded(zeros[i], one, inner)
            ps[j] = numbers.seeded(ps[j], one, outer)
            value = numbers.slope(numbers.slope(rows_h(q, ps, t, p), outer, pers[j]), inner, pers[i])
            k[i][j] = k[j][i] = value
    return h0, g, k


def _legendre(rows_h):
    """L(q, q_dot, t) of the rows' H by the Legendre transform, H quadratic in p (A10.4, A10.5): with q_dot = K p + g,
    L = p . q_dot - H = 1/2 q_dot . K^-1 q_dot - g . K^-1 q_dot + 1/2 g . K^-1 g - H0."""
    def kinetic(q, q_dot, t, p):
        h0, g, k = _h_parts(rows_h, q, t, p)
        w, u = linear.solve(k, list(q_dot)), linear.solve(k, list(g))
        total = -h0
        for a, b, c in zip(q_dot, w, u):
            total = total + 0.5 * a * b - a * c
        for a, c in zip(g, u):
            total = total + 0.5 * a * c
        return total
    return kinetic


QUADRATIC_SHARE = 1e-9  # A10.4: H's cubic and higher parts in p, as a share of H's scale, that rounding leaves


def _check_quadratic(system, rows_h, start_q):
    """A10.4 on the rows' H at the start: d2H/dp2 positive definite, and H at a probe momentum equal to its quadratic
    form H0 + g . p + 1/2 p . K p to rounding (the probe p = K^-1 (1, 1, ...) / s, s the scale of K's diagonal)."""
    q = [float(x.value) if hasattr(x, "value") else float(x) for x in start_q]
    par = system.p(False)
    h0, g, k = _h_parts(rows_h, q, 0.0, par)
    h0, g, k = _number(h0), [_number(x) for x in g], [[_number(x) for x in row] for row in k]
    try:
        linear.cholesky(k)
    except (ValueError, ArithmeticError, ZeroDivisionError) as reason:
        raise ValueError(f"the hamiltonian's d2H/dp2 = {k} is not positive definite at the start: the kinetic part "
                         f"has no floor (A10.4, {reason})") from reason
    if any(k[i][i] <= 0.0 for i in range(len(k))):  # A10.4: a positive definite d2H/dp2
        raise ValueError(f"the hamiltonian's d2H/dp2 = {k} is not positive definite at the start (A10.4)")
    probe = [math.sqrt(1.0 / k[i][i]) for i in range(len(k))]  # a momentum of kinetic energy ~ 1/2 J a coordinate
    quadratic = h0 + sum(a * b for a, b in zip(g, probe)) + 0.5 * sum(
        probe[i] * k[i][j] * probe[j] for i in range(len(k)) for j in range(len(k)))
    found = _number(rows_h(q, probe, 0.0, par))
    scale = max(abs(h0), abs(quadratic), 1.0)
    if abs(found - quadratic) > QUADRATIC_SHARE * scale:  # A10.4: L (so H) is quadratic in the velocities
        raise ValueError(f"the hamiltonian is not quadratic in the momenta: at p = {probe} it is {found} J, its "
                         f"quadratic part {quadratic} J (A10.4)")


def _coulomb(system, start_q, start_rate):
    """Whether R is positively homogeneous of degree one in q_dot at the start (Coulomb's friction, A19.10): R(0) = 0
    and R(2 w) = 2 R(w) = 2 R(-w) at generic w, to rounding. Such an R must be isotropic, R(w) = R(w') for |w| =
    |w'|, since the stick test reads dR(0) along one direction; else it is refused."""
    q = [_number(x) + 0.0 for x in start_q]
    p, t = system.p(False), 0.0
    w = [0.37 * (i + 1) + _number(v) for i, v in enumerate(start_rate)]
    r = lambda v: _number(system.rayleigh(q, v, t, p))  # noqa: E731
    one = r(w)
    if one == 0.0 or abs(r([2.0 * x for x in w]) - 2.0 * one) > 1e-12 * abs(one) or \
            abs(r([-x for x in w]) - one) > 1e-12 * abs(one):
        return False
    size = math.sqrt(sum(x * x for x in w))
    turned = [w[-1]] + w[:-1]
    enforce("A19.10", abs(r(turned) - one) <= 1e-12 * abs(one) or len(w) == 1 or turned == w,
            f"the Rayleigh function is homogeneous of degree one in q_dot but not isotropic (R = {one:.6g} W at "
            f"|q_dot| = {size:.6g}, {r(turned):.6g} W along another direction): Coulomb's set dR(0) is read along "
            "one direction, so only R = c |v| holds", ValueError)
    return True


def _along(q_dot, d):
    return sum(_number(v) * x for v, x in zip(q_dot, d))


def _stop(g, h):
    """The step's length s in (0, h] where g(s), the velocity along the slip, falls to zero: g > 0 just after the
    start and g(h) <= 0. Bisection to the spacing of floats near h (some 55 RK4 steps, at a stop only)."""
    a, b = 0.0, h
    while b - a > 2.0 * math.ulp(h):
        s = 0.5 * (a + b)
        gs = g(s)
        if gs == 0.0:
            return s
        if gs > 0.0:
            a = s
        else:
            b = s
    return b


class _Context:
    def __init__(self, names, anchors, coordinates, makers, axes):
        self.names, self.anchors, self.coordinates, self.makers, self.axes = names, anchors, coordinates, makers, axes

    def env(self, q, t, p, places, velocities):
        return {"q": q, "t": t, "p": p, "places": places, "velocities": velocities, "context": self}


def _free(offset, axes):
    def place(q, t, p, context):
        return numbers.vector(*q[offset:offset + axes])
    return place


def _rod(offset, anchor, length):
    def place(q, t, p, context):
        theta = q[offset]
        return getattr(p, f"anchor{anchor}") + evaluate(length, {"p": p}) * numbers.vector(numbers.sin(theta),
                                                                                          -numbers.cos(theta))
    return place


def _by(tree):
    def place(q, t, p, context):
        return evaluate(tree, context.env(q, t, p, None, None))
    return place


def _rod_start(place, velocity, anchor):
    """The angle from straight down and its rate of a place and velocity on a rod: theta = atan2(r_x, -r_y),
    theta_dot = (r_x v_y - r_y v_x) / |r|^2, as quantities (the check of the start is the lowering's, E234)."""
    r = place - anchor
    rx, ry = r[0], r[1]
    theta = Quantity(math.atan2(rx.value, -ry.value), DIMENSIONLESS)
    rate = (rx * velocity[1] - ry * velocity[0]) / (rx * rx + ry * ry)
    return theta, Quantity(rate.value, DIMENSIONLESS / SECOND)


def _velocities(places, q, q_dot, t, p):
    """Each particle's velocity, by one seed along (q_dot, 1): x(q + s q_dot, t + s), whose slope in s is x_dot."""
    proven = numbers.is_proven(q)
    tag = numbers.new_tag(proven)
    one = Quantity(1.0, DIMENSIONLESS) if proven else 1.0
    qs = [numbers.seeded(x, v, tag) for x, v in zip(q, q_dot)]
    ts = numbers.seeded(t, one, tag)
    return [numbers.slope(x, tag, SECOND if proven else None) for x in places(qs, ts, p)]


def _compile_tree(tree, context):
    """Compile an action expression dict once into a direct closure (q, t, p, places, velocities, momenta)."""
    if "c" in tree:
        attr = f"c{tree['c']}"
        return lambda q, t, p, pl, v, m, _a=attr: getattr(p, _a)
    if "place" in tree:
        name = tree["place"]
        if name in context.anchors:
            attr = f"anchor{context.anchors[name]}"
            return lambda q, t, p, pl, v, m, _a=attr: getattr(p, _a)
        idx = context.names[name]
        maker = context.makers[idx]
        return lambda q, t, p, pl, v, m, _k=idx, _m=maker, _c=context: (
            pl[_k] if pl is not None else _m(q, t, p, _c)
        )
    if "vel" in tree:
        idx = context.names[tree["vel"]]
        return lambda q, t, p, pl, v, m, _k=idx: v[_k]
    if "coord" in tree:
        idx = context.coordinates[tree["coord"]]
        return lambda q, t, p, pl, v, m, _k=idx: q[_k]
    if "mom" in tree:
        idx = context.coordinates[tree["mom"]]
        return lambda q, t, p, pl, v, m, _k=idx: m[_k]
    if "t" in tree:
        return lambda q, t, p, pl, v, m: t
    if "neg" in tree:
        inner = _compile_tree(tree["neg"], context)
        return lambda q, t, p, pl, v, m, _f=inner: -_f(q, t, p, pl, v, m)
    if "pow" in tree:
        inner = _compile_tree(tree["pow"], context)
        n = tree["n"]
        if "d" in tree:
            d = tree["d"]
            return lambda q, t, p, pl, v, m, _f=inner, _n=n, _d=d: numbers.rational_power(_f(q, t, p, pl, v, m), _n, _d)
        if n == 0:
            def _pow0(q, t, p, pl, v, m, _f=inner):
                b = _f(q, t, p, pl, v, m)
                return b / b
            return _pow0
        if n == 2:
            def _pow2(q, t, p, pl, v, m, _f=inner):
                b = _f(q, t, p, pl, v, m)
                return b * b
            return _pow2
        if n == -1:
            return lambda q, t, p, pl, v, m, _f=inner: 1.0 / _f(q, t, p, pl, v, m)
        if n == -2:
            def _powm2(q, t, p, pl, v, m, _f=inner):
                b = _f(q, t, p, pl, v, m)
                return 1.0 / (b * b)
            return _powm2
        reps = abs(n) - 1
        neg_n = n < 0

        def _pown(q, t, p, pl, v, m, _f=inner, _r=reps, _neg=neg_n):
            b = _f(q, t, p, pl, v, m)
            out = b
            for _ in range(_r):
                out = out * b
            return 1.0 / out if _neg else out
        return _pown
    if "part" in tree:
        inner = _compile_tree(tree["part"], context)
        idx = tree["i"]
        return lambda q, t, p, pl, v, m, _f=inner, _i=idx: _f(q, t, p, pl, v, m)[_i]
    if "vec" in tree:
        fns = tuple(_compile_tree(c, context) for c in tree["vec"])
        return lambda q, t, p, pl, v, m, _fs=fns: numbers.vector(*(_f(q, t, p, pl, v, m) for _f in _fs))
    if "op" in tree:
        fa = _compile_tree(tree["a"], context)
        fb = _compile_tree(tree["b"], context)
        op = tree["op"]
        if op == "+":
            return lambda q, t, p, pl, v, m, _a=fa, _b=fb: _a(q, t, p, pl, v, m) + _b(q, t, p, pl, v, m)
        if op == "-":
            return lambda q, t, p, pl, v, m, _a=fa, _b=fb: _a(q, t, p, pl, v, m) - _b(q, t, p, pl, v, m)
        if op == "*":
            vec_types = (Vector, numbers.Arrow)

            def _mul(q, t, p, pl, v, m, _a=fa, _b=fb, _vt=vec_types):
                va = _a(q, t, p, pl, v, m)
                vb = _b(q, t, p, pl, v, m)
                return vb * va if isinstance(vb, _vt) and not isinstance(va, _vt) else va * vb
            return _mul
        return lambda q, t, p, pl, v, m, _a=fa, _b=fb: _a(q, t, p, pl, v, m) / _b(q, t, p, pl, v, m)
    if "call" in tree:
        fns = tuple(_compile_tree(a, context) for a in tree["args"])
        name = tree["call"]
        if name == "distance":
            f0, f1 = fns[0], fns[1]
            return lambda q, t, p, pl, v, m, _0=f0, _1=f1: numbers.length(_0(q, t, p, pl, v, m) - _1(q, t, p, pl, v, m))
        if name == "norm":
            f0 = fns[0]
            return lambda q, t, p, pl, v, m, _0=f0: numbers.length(_0(q, t, p, pl, v, m))
        if name == "dot":
            f0, f1 = fns[0], fns[1]
            return lambda q, t, p, pl, v, m, _0=f0, _1=f1: _0(q, t, p, pl, v, m).dot(_1(q, t, p, pl, v, m))
        if name in ("larger", "smaller"):
            pick = max if name == "larger" else min
            return lambda q, t, p, pl, v, m, _fs=fns, _pk=pick: _pk((_f(q, t, p, pl, v, m) for _f in _fs), key=_number)
        num_fn = getattr(numbers, name)
        f0 = fns[0]
        return lambda q, t, p, pl, v, m, _nf=num_fn, _0=f0: _nf(_0(q, t, p, pl, v, m))
    raise ValueError(f"not an expression tree of the action: {tree!r}")


def evaluate(tree, env):
    """The value of an expression tree in the environment's arithmetic (see the module's text)."""
    if "c" in tree:
        return getattr(env["p"], f"c{tree['c']}")
    if "place" in tree:
        name = tree["place"]
        context = env["context"]
        if name in context.anchors:
            return getattr(env["p"], f"anchor{context.anchors[name]}")
        places = env["places"]
        if places is None:
            k = context.names[name]
            return context.makers[k](env["q"], env["t"], env["p"], context)
        return places[context.names[name]]
    if "vel" in tree:
        return env["velocities"][env["context"].names[tree["vel"]]]
    if "coord" in tree:
        return env["q"][env["context"].coordinates[tree["coord"]]]
    if "mom" in tree:  # A2: the momentum conjugate to a coordinate, in a `hamiltonian` row
        return env["momenta"][env["context"].coordinates[tree["mom"]]]
    if "t" in tree:
        return env["t"]
    if "neg" in tree:
        return -evaluate(tree["neg"], env)
    if "pow" in tree:
        base, n = evaluate(tree["pow"], env), tree["n"]
        if "d" in tree:  # rule 5.3: a power n/d of a quantity at or above 0
            return numbers.rational_power(base, n, tree["d"])
        out = base
        for _ in range(abs(n) - 1):
            out = out * base
        if n == 0:
            return base / base
        return 1.0 / out if n < 0 else out
    if "part" in tree:
        return evaluate(tree["part"], env)[tree["i"]]
    if "vec" in tree:
        return numbers.vector(*(evaluate(c, env) for c in tree["vec"]))
    if "op" in tree:
        a, b = evaluate(tree["a"], env), evaluate(tree["b"], env)
        op = tree["op"]
        if op == "+":
            return a + b
        if op == "-":
            return a - b
        if op == "*":
            return b * a if isinstance(b, (Vector, numbers.Arrow)) and not isinstance(a, (Vector, numbers.Arrow)) \
                else a * b
        return a / b
    if "call" in tree:
        args = [evaluate(a, env) for a in tree["args"]]
        name = tree["call"]
        if name == "distance":
            return numbers.length(args[0] - args[1])
        if name == "norm":
            return numbers.length(args[0])
        if name == "dot":
            return args[0].dot(args[1])
        if name in ("larger", "smaller"):  # decision I1: the branch the values pick; its duals ride with it
            pick = max if name == "larger" else min
            return pick(args, key=_number)
        return getattr(numbers, name)(args[0])
    raise ValueError(f"not an expression tree of the action: {tree!r}")


# ---- A2: what the sandbox's phase panels read of a run (no physics in viz) -------------------------------------------

STROBE_SHARE = 1e-6  # A10.14: a drive period is a whole number of steps where T/h is within this of an integer


def _drive_rates(tree, constants, found):
    """Each omega of a cos(omega t) or sin(omega t) in a tree, omega a constant (floats, rad/s)."""
    if isinstance(tree, dict):
        if tree.get("call") in ("cos", "sin"):
            arg = tree["args"][0]
            if arg.get("op") == "*":
                pair = (arg["a"], arg["b"])
                for a, b in (pair, pair[::-1]):
                    if "c" in a and "t" in b:
                        found.append(float(_number(constants[a["c"]])))
        for value in tree.values():
            _drive_rates(value, constants, found)
    elif isinstance(tree, list):
        for value in tree:
            _drive_rates(value, constants, found)
    return found


def drive_period(system):
    """T = 2 pi / omega where every periodic factor of t in the world's rows has one omega; else None."""
    world = getattr(system, "world", None)
    if not world:
        return None
    constants = [value_of(c) for c in world.get("constants", [])]
    rates = []
    for term in world["terms"]:
        if "tree" in term.get("data", {}):
            _drive_rates(term["data"]["tree"]["tree"], constants, rates)
    if not rates or max(rates) - min(rates) > 1e-12 * max(rates):
        return None
    return 2.0 * math.pi / rates[0]


def _wrapped(q):
    return (q + math.pi) % (2.0 * math.pi) - math.pi


def section_points(record):
    """A2, `show section`: the stroboscopic section of a periodically driven world, its state at t = k T, each
    coordinate (an angle wrapped to [-pi, pi)) against its momentum. The states are the run's own, where T is a whole
    number of steps; else the reason it is refused. None where the world has no one drive period."""
    period = drive_period(record.system)
    if period is None or len(record.history) < 2:
        return None
    h = record.history[1][0] - record.history[0][0]
    steps = period / h
    if abs(steps - round(steps)) > STROBE_SHARE * steps:  # A10.14: the section reads the run's own states
        return {"period": period, "refused": f"the drive period {period:.6g} s is no whole number of steps of "
                                             f"{h:.6g} s"}
    every = round(steps)
    names = list(record.system.coordinates.names)
    angles = [d == DIMENSIONLESS for d in record.system.coordinates.dimensions]
    points = [[] for _ in names]
    for k in range(0, len(record.history), every):
        _t, phase, _h = record.history[k]
        for i in range(len(names)):
            q = float(phase.q[i])
            points[i].append((_wrapped(q) if angles[i] else q, float(phase.p[i])))
    return {"period": period, "names": names, "points": points, "phase_error": abs(steps - every) * h,
            "refused": None}


def _rest(system, q, t):
    """The momenta of rest, p* = dL/dq_dot at q_dot = 0."""
    return list(system.momenta(q, [0.0] * len(q), t))


def portrait(record, coordinate=0, cells=40, scan=400):
    """A2, `show phase_portrait`: H on a grid of (q_i, p_i), the others held at their values now, wide enough for the
    run's path and the separatrix where one exists. A separatrix passes through a saddle: a state of rest
    (q_dot = 0, p_dot = 0) where p_dot grows with q (an unstable equilibrium, M > 0). The saddles are sought on the
    curve q_dot = 0 by the sign of p_dot, within 2 pi of the path for an angle (three widths of it otherwise), each
    by bisection; the nearest on each side of the path, and any inside it, are kept, and their H are the levels."""
    system, now = record.system, record.phase
    t, i = now.t, coordinate
    path = [(ph.q[i], ph.p[i]) for _, ph, _ in record.history]
    lo, hi = min(q for q, _ in path), max(q for q, _ in path)
    angle = system.coordinates.dimensions[i] == DIMENSIONLESS
    reach = 2.0 * math.pi if angle else 3.0 * max(hi - lo, 1e-9)
    base = list(now.q)

    def at(x):
        q = list(base)
        q[i] = x
        return q

    def force(x):
        q = at(x)
        return system.phase_velocity(q, _rest(system, q, t), t)[1][i]

    saddles = []
    xs = [lo - reach + (hi - lo + 2.0 * reach) * k / scan for k in range(scan + 1)]
    values = [force(x) for x in xs]
    for (a, fa), (b, fb) in zip(zip(xs, values), zip(xs[1:], values[1:])):
        if fa < 0.0 <= fb:  # p_dot from - to +: a saddle
            for _ in range(60):
                m = 0.5 * (a + b)
                if force(m) < 0.0:
                    a = m
                else:
                    b = m
            saddles.append(0.5 * (a + b))
    below = [s for s in saddles if s < lo]
    above = [s for s in saddles if s > hi]
    kept = [s for s in saddles if lo <= s <= hi] + ([max(below)] if below else []) + ([min(above)] if above else [])
    levels = []
    for s in kept:
        rest = _rest(system, at(s), t)
        levels.append((s, float(rest[i]), float(system.hamiltonian(at(s), rest, t))))
    q_lo, q_hi = min([lo] + [s for s, _, _ in levels]), max([hi] + [s for s, _, _ in levels])
    p_lo, p_hi = min(p for _, p in path), max(p for _, p in path)
    if levels:  # the separatrix's widest momentum on the q range: H quadratic in p about p*, its curvature K
        top = max(level for _, _, level in levels)
        for k in range(cells + 1):
            q = at(q_lo + (q_hi - q_lo) * k / cells)
            rest = _rest(system, q, t)
            h0 = float(system.hamiltonian(q, rest, t))
            step = max(abs(float(rest[i])), 1.0) * 1e-3
            up, down = list(rest), list(rest)
            up[i], down[i] = rest[i] + step, rest[i] - step
            curve = (float(system.hamiltonian(q, up, t)) - 2.0 * h0 + float(system.hamiltonian(q, down, t))) / step ** 2
            if curve > 0.0 and top > h0:
                wide = math.sqrt(2.0 * (top - h0) / curve)
                p_lo, p_hi = min(p_lo, float(rest[i]) - wide), max(p_hi, float(rest[i]) + wide)
    pad_q, pad_p = 0.06 * ((q_hi - q_lo) or 1.0), 0.08 * ((p_hi - p_lo) or 1.0)
    q_lo, q_hi, p_lo, p_hi = q_lo - pad_q, q_hi + pad_q, p_lo - pad_p, p_hi + pad_p
    grid = []
    for a in range(cells + 1):
        row = []
        for b in range(cells + 1):
            q, p = at(q_lo + (q_hi - q_lo) * a / cells), list(now.p)
            p[i] = p_lo + (p_hi - p_lo) * b / cells
            try:
                row.append(float(system.hamiltonian(q, p, t)))
            except (ValueError, ArithmeticError):  # A10.3: no H where the mass matrix fails
                row.append(None)
        grid.append(row)
    return {"coordinate": system.coordinates.names[i], "path": path, "q_range": (q_lo, q_hi),
            "p_range": (p_lo, p_hi), "hamiltonian": grid, "separatrix": levels}


def lienard_wiechert_check(q, path, x, t):
    """Tier 11c (decision A11.5): the engine's field of a driven charge against its potentials. The field of a charge q
    on a given path r(t) solves the Euler-Lagrange equations of the field action with the source term J . A - rho phi.
    The retarded solution is Lienard and Wiechert's potentials,

        phi = k q / (R - R . v / c),  A = phi v / c^2,  R = x - r(t_r),  v = v(t_r),  c (t - t_r) = |R|,

    and E = -grad phi - dA/dt. The engine evaluates E directly by its closed form (retarded.lienard_wiechert). This check
    takes grad phi and dA/dt by Jets on x and t; t_r follows by one Newton step of g = c (t - t_r) - |x - r(t_r)| from
    the engine's root, which carries dt_r/dx and dt_r/dt exactly (the implicit function theorem). The arithmetic is
    binary64: a labelled estimate. Returns (E of the engine, E of the potentials), each three floats in V/m."""
    from physics.electromagnetism.fields_that_move import retarded
    c = retarded.LIGHT
    k = retarded.K_RANGE[0]
    x = tuple(float(v) for v in retarded._three(x))
    engine = tuple(e.value for e in retarded.lienard_wiechert(q, path, x, t)[0])
    tr0 = retarded.retarded_time(path, x, t).value
    r0 = tuple(float(v) for v in retarded._three(path.position(tr0)))
    v0 = tuple(float(v) for v in retarded._three(path.velocity(tr0)))
    a0 = tuple(float(v) for v in retarded._three(path.acceleration(tr0)))
    d0 = tuple(a - b for a, b in zip(x, r0))
    big_r0 = math.sqrt(sum(a * a for a in d0))
    g_rate = -c + sum(a * b for a, b in zip(d0, v0)) / big_r0  # dg/dt_r at the root: below zero for v < c

    def potentials(place, now):
        d = [a - b for a, b in zip(place, r0)]
        g = c * (now - tr0) - numbers.sqrt(sum((a * a for a in d), 0.0))
        delta = g * (-1.0 / g_rate)  # t_r - t_r0, to first order
        r = [a + b * delta for a, b in zip(r0, v0)]
        v = [a + b * delta for a, b in zip(v0, a0)]
        big = [a - b for a, b in zip(place, r)]
        size = numbers.sqrt(sum((a * a for a in big), 0.0))
        phi = (k * q) / (size - sum((a * b for a, b in zip(big, v)), 0.0) * (1.0 / c))
        return phi, [phi * (b / (c * c)) for b in v]

    grad = []
    for axis in range(3):
        tag = numbers.new_tag(False)
        place = [numbers.seeded(v, 1.0, tag) if i == axis else v for i, v in enumerate(x)]
        grad.append(numbers.slope(potentials(place, t)[0], tag))
    tag = numbers.new_tag(False)
    rate = [numbers.slope(a, tag) for a in potentials(list(x), numbers.seeded(float(t), 1.0, tag))[1]]
    return engine, tuple(-g - r for g, r in zip(grad, rate))


class MaxwellPlane:
    """Tier 11c (decision A11.7): the discrete Maxwell action on a periodic plane of n x m cells of side ds, the field A
    the coordinates (temporal gauge, phi = 0), for each polarization the Yee grid holds (A11.42).

    across (E_z, B_x, B_y): A_z at the nodes of E_z; B_x = (A_z[i, j+1] - A_z[i, j]) / ds and
    B_y = -(A_z[i+1, j] - A_z[i, j]) / ds, each on its own half node.
    in plane (E_x, E_y, B_z): A_x and A_y at the half nodes of E_x and E_y; B_z = (A_y[i+1, j] - A_y[i, j]) / ds
    - (A_x[i, j+1] - A_x[i, j]) / ds at the cell's centre.

    L = sum ds^2 [eps0/2 |A_dot|^2 - 1/(2 mu0) |B|^2]. Each slope -dU/dA is taken by a Jet on the B cells that hold that
    A, and the Stormer-Verlet step (drift of A, kick of p = eps0 ds^2 A_dot) is the Yee step of the plane."""

    def __init__(self, cells, cell, dt, eps0, mu0, polarization):
        self.n, self.m = int(cells[0]), int(cells[1])
        self.ds, self.dt, self.eps0, self.mu0 = float(cell), float(dt), float(eps0), float(mu0)
        self.across = polarization == "across"
        self.components = (2,) if self.across else (0, 1)
        size = self.n * self.m
        self.a = {c: [0.0] * size for c in self.components}
        self.a_dot = {c: [0.0] * size for c in self.components}

    def at(self, i, j):
        return (i % self.n) * self.m + (j % self.m)

    def _b(self, kind, i, j, value):
        """B on the half node (kind, i, j), with `value(c, i, j)` giving A_c."""
        if kind == "x":
            return (value(2, i, j + 1) - value(2, i, j)) / self.ds
        if kind == "y":
            return -(value(2, i + 1, j) - value(2, i, j)) / self.ds
        return (value(1, i + 1, j) - value(1, i, j)) / self.ds - (value(0, i, j + 1) - value(0, i, j)) / self.ds

    def _cells_of(self, c, i, j):
        """The B cells whose B holds A_c at (i, j)."""
        if c == 2:
            return [("x", i, j), ("x", i, j - 1), ("y", i, j), ("y", i - 1, j)]
        if c == 0:
            return [("z", i, j), ("z", i, j - 1)]
        return [("z", i, j), ("z", i - 1, j)]

    def potential_slope(self, c, i, j):
        """dU/dA_c at (i, j), U = sum ds^2 / (2 mu0) |B|^2, by a Jet seeded on that A (A10.2)."""
        tag = numbers.new_tag(False)
        here = numbers.seeded(self.a[c][self.at(i, j)], 1.0, tag)

        def value(cc, ii, jj):
            if cc == c and ii % self.n == i and jj % self.m == j:
                return here
            return self.a[cc][self.at(ii, jj)]

        u = 0.0
        for kind, ii, jj in self._cells_of(c, i, j):
            b = self._b(kind, ii, jj, value)
            u = b * b * (self.ds * self.ds / (2.0 * self.mu0)) + u
        return numbers.slope(u, tag)

    def step(self):
        """One Stormer-Verlet step of the discrete action: drift A, then kick p = eps0 ds^2 A_dot (A10.9)."""
        for c in self.components:
            self.a[c] = [x + self.dt * v for x, v in zip(self.a[c], self.a_dot[c])]
        mass = self.eps0 * self.ds * self.ds
        slopes = {c: [self.potential_slope(c, i, j) for i in range(self.n) for j in range(self.m)]
                  for c in self.components}
        for c in self.components:
            self.a_dot[c] = [v - self.dt * s / mass for v, s in zip(self.a_dot[c], slopes[c])]

    def fields(self, light):
        """E on its nodes and c B on its half nodes, by component, as the Yee grid's flat arrays (index i m + j)."""
        e = {c: [-v for v in self.a_dot[c]] for c in self.components}

        def value(cc, ii, jj):
            return self.a[cc][self.at(ii, jj)]

        kinds = {0: "x", 1: "y"} if self.across else {2: "z"}
        cb = {c: [light * self._b(k, i, j, value) for i in range(self.n) for j in range(self.m)]
              for c, k in kinds.items()}
        return e, cb


def yee_plane_against_the_action(cells, courant, polarization, steps=20, width=4.0):
    """Tier 11c (decision A11.7): the engine's Yee grid on a periodic plane and the Stormer-Verlet step of the discrete
    Maxwell action (MaxwellPlane), from the same painted E and no B, after `steps` steps: the largest difference of E and
    of c B, each over the largest |E|. In plane, E is painted as the swirl of a bump along z, so div E = 0 (A11.50)."""
    from physics.electromagnetism.fields_that_move.yee import YeeGrid, LIGHT

    n, m = int(cells[0]), int(cells[1])
    grid = YeeGrid((n, m), 1.0, courant, boundary="periodic", polarization=polarization)
    centre = (0.5 * n, 0.5 * m)

    def bump(place):
        return math.exp(-(((place[0] - centre[0]) / width) ** 2 + ((place[1] - centre[1]) / width) ** 2))

    if polarization == "across":
        grid.paint("E", 2, bump)
    else:
        grid.paint_swirl("E", 2, bump)
    plane = MaxwellPlane((n, m), grid.cell, grid.dt, grid.eps0, 1.0 / (grid.eps0 * LIGHT * LIGHT), polarization)
    for c in plane.components:
        plane.a_dot[c] = [-grid.E[c][k] for k in range(n * m)]
    for _ in range(steps):
        grid.step()
        plane.step()
    e, cb = plane.fields(LIGHT)
    big = max(max(abs(x) for x in grid.E[c][: n * m]) for c in plane.components) or 1.0
    de = max(max(abs(x - y) for x, y in zip(e[c], grid.E[c][: n * m])) for c in plane.components) / big
    db = max(max(abs(x - y) for x, y in zip(cb[c], grid.cB[c][: n * m])) for c in cb) / big
    return de, db


class MaxwellSpace:
    """Tier 11c (decision A11.18): the discrete Maxwell action on a periodic box of n x m x l cells of side ds, the field A
    the coordinates (temporal gauge, phi = 0). A_a sits on the node of E_a, half a cell along a. B = curl_h A by forward
    differences sits on the half nodes of B:

        B_a = (A_c[x + e_b] - A_c[x]) / ds - (A_b[x + e_c] - A_b[x]) / ds,   (a, b, c) cyclic

    L = sum ds^3 [eps0/2 |A_dot|^2 - 1/(2 mu0) |B|^2]. A_c enters B_k for each k other than c, by the difference along
    the third axis d, so four cells of B hold it: B_k at x and at x - e_d for the two k. Each slope -dU/dA is taken by a
    Jet on those four cells, and the Stormer-Verlet step (drift of A, kick of p = eps0 ds^3 A_dot) is the Yee step."""

    CYCLIC = ((0, 1, 2), (1, 2, 0), (2, 0, 1))

    def __init__(self, cells, cell, dt, eps0, mu0):
        self.n = tuple(int(k) for k in cells)
        self.ds, self.dt, self.eps0, self.mu0 = float(cell), float(dt), float(eps0), float(mu0)
        size = self.n[0] * self.n[1] * self.n[2]
        self.a = [[0.0] * size for _ in range(3)]
        self.a_dot = [[0.0] * size for _ in range(3)]

    def at(self, x):
        return ((x[0] % self.n[0]) * self.n[1] + (x[1] % self.n[1])) * self.n[2] + (x[2] % self.n[2])

    @staticmethod
    def _moved(x, axis, step):
        moved = list(x)
        moved[axis] += step
        return tuple(moved)

    def _b(self, k, x, value):
        """B_k at the half node x, with `value(c, x)` giving A_c."""
        _, b, c = self.CYCLIC[k]
        return ((value(c, self._moved(x, b, 1)) - value(c, x)) - (value(b, self._moved(x, c, 1)) - value(b, x))) / self.ds

    def potential_slope(self, c, x):
        """dU/dA_c at x, U = sum ds^3 / (2 mu0) |B|^2, by a Jet seeded on that A (A10.2)."""
        tag = numbers.new_tag(False)
        here_index = self.at(x)
        here = numbers.seeded(self.a[c][here_index], 1.0, tag)

        def value(cc, xx):
            index = self.at(xx)
            return here if cc == c and index == here_index else self.a[cc][index]

        u = 0.0
        weight = self.ds ** 3 / (2.0 * self.mu0)
        for k in range(3):
            if k == c:
                continue
            d = 3 - k - c
            for cell in (x, self._moved(x, d, -1)):
                b = self._b(k, cell, value)
                u = b * b * weight + u
        return numbers.slope(u, tag)

    def places(self):
        return [(i, j, k) for i in range(self.n[0]) for j in range(self.n[1]) for k in range(self.n[2])]

    def step(self):
        """One Stormer-Verlet step of the discrete action: drift A, then kick p = eps0 ds^3 A_dot (A10.9)."""
        for c in range(3):
            self.a[c] = [x + self.dt * v for x, v in zip(self.a[c], self.a_dot[c])]
        mass = self.eps0 * self.ds ** 3
        places = self.places()
        slopes = [[self.potential_slope(c, x) for x in places] for c in range(3)]
        for c in range(3):
            self.a_dot[c] = [v - self.dt * s / mass for v, s in zip(self.a_dot[c], slopes[c])]

    def fields(self, light):
        """E on its nodes and c B on its half nodes, by component, as the Yee grid's flat arrays."""
        e = [[-v for v in self.a_dot[c]] for c in range(3)]

        def value(cc, xx):
            return self.a[cc][self.at(xx)]

        places = self.places()
        cb = [[light * self._b(k, x, value) for x in places] for k in range(3)]
        return e, cb


def yee_space_against_the_action(cells, courant, steps=20, width=2.5):
    """Tier 11c (decision A11.18): the engine's Yee grid on a periodic box and the Stormer-Verlet step of the discrete
    Maxwell action (MaxwellSpace), from the same painted E and no B, after `steps` steps: the largest difference of E
    and of c B, each over the largest |E|. E is the sum of two swirls, of bumps along z and along x, so all three
    components are painted and div E = 0 (A11.50)."""
    from physics.electromagnetism.fields_that_move.yee import YeeGrid, LIGHT

    n = tuple(int(k) for k in cells)
    size = n[0] * n[1] * n[2]
    grid = YeeGrid(n, 1.0, courant, boundary="periodic")

    def bump_at(centre):
        def bump(place):
            return math.exp(-sum(((p - q) / width) ** 2 for p, q in zip(place, centre)))
        return bump

    grid.paint_swirl("E", 2, bump_at((0.5 * n[0], 0.5 * n[1], 0.5 * n[2])))
    grid.paint_swirl("E", 0, bump_at((0.4 * n[0], 0.6 * n[1], 0.45 * n[2])))
    space = MaxwellSpace(n, grid.cell, grid.dt, grid.eps0, 1.0 / (grid.eps0 * LIGHT * LIGHT))
    for c in range(3):
        space.a_dot[c] = [-grid.E[c][k] for k in range(size)]
    for _ in range(steps):
        grid.step()
        space.step()
    e, cb = space.fields(LIGHT)
    big = max(max(abs(x) for x in grid.E[c][:size]) for c in range(3)) or 1.0
    de = max(max(abs(x - y) for x, y in zip(e[c], grid.E[c][:size])) for c in range(3)) / big
    db = max(max(abs(x - y) for x, y in zip(cb[c], grid.cB[c][:size])) for c in range(3)) / big
    return de, db


def relativistic(system, c):
    """Tier 13b (decision A11.11): the system's free particles under special relativity. The action of a particle is
    S = -m c^2 integral d tau, so L = -m c^2 sqrt(1 - |v|^2 / c^2) - U (per unit mass where the body has none). The
    places and the masses stay; T is replaced by the sum of these terms, so the Euler-Lagrange equations are
    d/dt (gamma m v) = -grad U, taken by nested duals as for any L (A10.2). The Lagrangian is invariant under the
    Lorentz boosts up to a total derivative (d tau is the invariant interval; Galilean boosts break it)."""
    from mathematics.core.numbers import is_proven

    c_value = c.value if hasattr(c, "value") else float(c)

    def kinetic(q, q_dot, t, p):
        proven = is_proven(q)
        light = c if proven and hasattr(c, "dimension") else c_value
        velocities, _rates = system._motion(q, q_dot, t, proven)
        total = None
        for name, v in zip(system.masses, velocities):
            term = -getattr(p, name) * light * light * numbers.sqrt(1.0 - v.dot(v) / (light * light))
            total = term if total is None else total + term
        return total

    newton = system.velocities

    def velocities(q, p, t):
        """q_dot from the momenta p = gamma m v: Newton's inversion gives u = p / m = gamma v, and
        v = u / sqrt(1 + |u|^2 / c^2) for each particle (its places are its coordinates)."""
        u = newton(q, p, t)
        proven = is_proven(q)
        light = c if proven and hasattr(c, "dimension") else c_value
        axes = len(u) // max(len(system.masses), 1)
        out = []
        for k in range(len(system.masses)):
            part = u[k * axes:(k + 1) * axes]
            size = None
            for x in part:
                size = x * x if size is None else size + x * x
            scale = 1.0 / numbers.sqrt(1.0 + size / (light * light))
            out.extend(x * scale for x in part)
        return out

    system.kinetic = kinetic
    system.velocities = velocities
    system.relativistic = c
    return system
