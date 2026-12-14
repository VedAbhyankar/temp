"""The emit stage (docs/project/plans/action_language.md, section 9): a world's step as straight-line interval code.

The compiler knows each world's equations, types and units before any run. This stage turns them into one step of
the world's integrator, specialized to the world:

1. The model. The world's terms become exact expressions (mathematics.symbolic): the places of its particles as
   functions of the coordinates and t, U, and T (or H's kinetic part). Every constant is the binary64 float the
   reference engine runs with, taken as the exact rational it is (decision E1).
2. The equations. Symbolic differentiation gives the forces Q = -dU/dq, the mass matrix M = d2T/dv2 and, for RK4,
   the accelerations q'' = M(q)^-1 (dL/dq - d2L/dv dq v - d2L/dv dt) of Euler and Lagrange. A constant M is inverted in
   exact rationals; a moving M of up to three coordinates by its adjugate, symbolically.
3. The step. Stormer-Verlet, RK4 or Boris, whichever the world steps by, written as a program of interval operations
   (`Program`): straight-line code, each value a pair (lo, hi) of floats, shared subexpressions computed once.

A back end (simulation.language.emit_targets) prints the program in its language and runs it. No object and no unit
is left at run time: the check stage has proven the units.

Standard library, mathematics/, physics/ and the sibling modules of simulation/language.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field

from mathematics import symbolic as S

AXIS_NAMES = ("x", "y", "z", "w")
METHODS = ("stormer-verlet", "rk4", "boris")


class NotEmitted(Exception):
    """A world the emit stage does not hold yet: the reason names the part (the reference engine runs it)."""


# ---- the program: straight-line interval operations ------------------------------------------------------------------


def enclose(r):
    """(lo, hi) floats around the exact rational r: Python's int / int rounds correctly to the nearest float, so one
    step each way encloses r; an r a float holds exactly is the point (r, r)."""
    p, q = r
    v = p / q
    if v.as_integer_ratio() == (p, q):
        return (v, v)
    return (math.nextafter(v, -math.inf), math.nextafter(v, math.inf))


class Program:
    """Interval operations in order. Each instruction is (op, args...) and makes one value, named by its index:

    in NAME | k LO HI | add A B | sub A B | mul A B | div A B | neg A | sqr A | sqrt A | sin A | cos A

    `value` lowers an expression of mathematics.symbolic into instructions, with every subexpression made once."""

    def __init__(self):
        self.code, self.inputs, self.outputs = [], [], []
        self._made, self._consts, self._cache = {}, {}, {}

    def emit(self, *instruction):
        found = self._made.get(instruction)
        if found is None:
            found = self._made[instruction] = len(self.code)
            self.code.append(instruction)
        return found

    def input(self, name):
        index = self.emit("in", name)
        self.inputs.append(name)
        return index

    def const(self, r):
        lo, hi = enclose(r)
        return self.emit("k", lo, hi)

    def point(self, index):
        """The float of a point constant, else None."""
        ins = self.code[index]
        return ins[1] if ins[0] == "k" and ins[1] == ins[2] else None

    def add(self, a, b):
        return self.emit("add", *sorted((a, b)))

    def sub(self, a, b):
        return self.emit("sub", a, b)

    def mul(self, a, b):
        return self.emit("mul", *sorted((a, b)))

    def div(self, a, b):
        return self.emit("div", a, b)

    def total(self, values):
        out = values[0]
        for v in values[1:]:
            out = self.add(out, v)
        return out

    def value(self, e, env):
        """The instruction that gives expression e, each variable from env (name -> instruction)."""
        key = (e, tuple(sorted(env.items())))
        found = self._cache.get(key)
        if found is not None:
            return found
        if e == S.ZERO:
            found = self.const(S.ZERO_R)
        else:
            plus, minus = [], []
            for coef, mono in e[1]:
                size = (abs(coef[0]), coef[1])
                term = self._monomial(size, mono, env)
                (plus if coef[0] > 0 else minus).append(term)
            if plus:
                found = self.total(plus)
                for m in minus:
                    found = self.sub(found, m)
            else:
                found = self.emit("neg", self.total(minus))
        self._cache[key] = found
        return found

    def _monomial(self, coef, mono, env):
        factors = [self._factor(base, exponent, env) for base, exponent in mono]
        if not factors:
            return self.const(coef)
        out = factors[0]
        for f in factors[1:]:
            out = self.mul(out, f)
        if coef != S.ONE_R:
            if coef[0] == 1 and coef[1] > 1:  # 1/q: one division, tighter than times an enclosed 1/q
                return self.div(out, self.const((coef[1], 1)))
            out = self.mul(self.const(coef), out)
        return out

    def _base(self, base, env):
        if base[0] == "var":
            if base[1] not in env:
                raise NotEmitted(f"the variable {base[1]} has no value in this program")
            return env[base[1]]
        if base[0] == "sum":
            return self.value(base, env)
        return self.emit(base[1], self.value(base[2], env))

    def _factor(self, base, exponent, env):
        b = self._base(base, env)
        p, q = exponent
        if q == 2:
            b, p = self.emit("sqrt", b), p
        elif q != 1:
            raise NotEmitted(f"an exponent {p}/{q}: the emitted arithmetic holds integer and half-integer powers")
        n = abs(p)
        out = self._integer_power(b, n)
        return self.div(self.const(S.ONE_R), out) if p < 0 else out

    def _integer_power(self, b, n):
        if n == 1:
            return b
        if n % 2 == 0:
            return self.emit("sqr", self._integer_power(b, n // 2))
        return self.mul(self._integer_power(b, n - 1), b)


# ---- the model of a world written with the action's rows -------------------------------------------------------------


def _number(obj):
    """The float the reference runs with, from a form value's JSON."""
    from simulation.action_world import value_of
    value = value_of(obj)
    if hasattr(value, "components"):
        return [S.number(float(c.value)) for c in value.components]
    return S.number(float(value.value))


def _vec_add(a, b):
    return [S.add(x, y) for x, y in zip(a, b)]


def _vec_sub(a, b):
    return [S.subtract(x, y) for x, y in zip(a, b)]


def _scale(s, v):
    return [S.multiply(s, x) for x in v]


def _dot(a, b):
    return S.add(*(S.multiply(x, y) for x, y in zip(a, b)))


class Names:
    """The named constants of a world: each a variable in the expressions the stage prints, with its float, and
    its value substituted (exactly) before the step is emitted. A zero is 0 at once."""

    def __init__(self):
        self.values, self.units = {}, {}

    def __call__(self, name, obj):
        from simulation.action_world import value_of
        value = value_of(obj) if isinstance(obj, dict) else obj
        if hasattr(value, "components"):
            return [self(f"{name}.{AXIS_NAMES[i]}", c) for i, c in enumerate(value.components)]
        x = float(value.value)
        if x == 0.0:
            return S.ZERO
        unit = str(getattr(value, "dimension", ""))
        for other, y in self.values.items():  # a value already named (or its negative), in the same unit, keeps that name
            if self.units[other] == unit and abs(y) == abs(x):
                return S.variable(other) if y == x else S.negate(S.variable(other))
        self.values[name] = x
        self.units[name] = unit
        return S.variable(name)

    def numeric(self, e):
        """e with every named constant replaced by its exact rational."""
        if e is None:
            return None
        if isinstance(e, list):
            return [self.numeric(x) for x in e]
        return S.substitute(e, {n: S.number(v) for n, v in self.values.items()})

    def table(self):
        return [f"  {n:<12} {v!r}  {self.units[n]}".rstrip() for n, v in self.values.items()]


@dataclass
class Model:
    """A world as exact expressions: coordinates q0..q(n-1), places, U, and the kinetic part."""

    names: list
    places: list  # one vector of expressions a particle (variables q*, t)
    particles: list
    potential: object
    kinetic: object = None  # T(q, v, t), variables v*
    hamiltonian: object = None  # H's kinetic part in momenta p*, where the world gives H
    start_q: list = field(default_factory=list)
    start_rate: list = field(default_factory=list)
    method: str = ""
    names_table: object = None
    named: object = None  # the same Model in named constants, for the listing


class _Trees:
    """The rows' expression trees (simulation/action_world.evaluate) as exact expressions."""

    def __init__(self, constants, anchors, names, coordinates, places=None, velocities=None):
        self.constants, self.anchors, self.names, self.coordinates = constants, anchors, names, coordinates
        self.places, self.velocities, self.makers = places, velocities, None

    def __call__(self, tree):
        if "c" in tree:
            return self.constants[tree["c"]]
        if "place" in tree:
            name = tree["place"]
            if name in self.anchors:
                return self.anchors[name]
            if self.places is None:
                return self.makers[self.names[name]]()
            return self.places[self.names[name]]
        if "vel" in tree:
            if self.velocities is None:
                raise NotEmitted("a velocity in a potential")
            return self.velocities[self.names[tree["vel"]]]
        if "coord" in tree:
            return S.variable(f"q{self.coordinates[tree['coord']]}")
        if "mom" in tree:
            return S.variable(f"p{self.coordinates[tree['mom']]}")
        if "t" in tree:
            return S.variable("t")
        if "neg" in tree:
            x = self(tree["neg"])
            return [S.negate(c) for c in x] if isinstance(x, list) else S.negate(x)
        if "pow" in tree:
            return S.power(self(tree["pow"]), tree["n"])
        if "part" in tree:
            return self(tree["part"])[tree["i"]]
        if "vec" in tree:
            return [self(c) for c in tree["vec"]]
        if "op" in tree:
            a, b, op = self(tree["a"]), self(tree["b"]), tree["op"]
            va, vb = isinstance(a, list), isinstance(b, list)
            if op in "+-":
                if va != vb:
                    raise NotEmitted("a vector added to a number")
                f = (_vec_add if op == "+" else _vec_sub) if va else (S.add if op == "+" else S.subtract)
                return f(a, b)
            if op == "*":
                if va and vb:
                    raise NotEmitted("a product of two vectors")
                return _scale(b, a) if va else _scale(a, b) if vb else S.multiply(a, b)
            if vb:
                raise NotEmitted("a division by a vector")
            return [S.divide(c, b) for c in a] if va else S.divide(a, b)
        if "call" in tree:
            args = [self(a) for a in tree["args"]]
            name = tree["call"]
            if name == "distance":
                d = _vec_sub(args[0], args[1])
                return S.sqrt(_dot(d, d))
            if name == "norm":
                return S.sqrt(_dot(args[0], args[0]))
            if name == "dot":
                return _dot(args[0], args[1])
            if name in S.FUNCTIONS:
                return S.FUNCTIONS[name](args[0])
            raise NotEmitted(f"the function {name}: the emitted runtime holds sin, cos and sqrt")
        raise NotEmitted(f"an expression tree {tree!r}")


def planet_potential(m, x, gm, radius):
    """U = G M m (r - R) / (r R), written as the reference writes it (physics.analytical.potentials.planet_pull):
    rise = |x|^2 + 2 R y, r = sqrt(rise + R^2), U = G M m rise / (R r (r + R))."""
    rise = S.add(_dot(x, x), S.multiply(S.number(2), radius, x[1]))
    r = S.sqrt(S.add(rise, S.power(radius, 2)))
    return S.divide(S.multiply(gm, m, rise), S.multiply(radius, r, S.add(r, radius)))


def rows_model(text):
    """The Model of a world of the action's rows (its JSON, simulation/language/action.encode)."""
    from physics.gravitation.units import PLANETS
    from simulation import action_world, lagrangian_systems

    world = json.loads(text)
    for key, why in (("bends", "an alternate universe"), ("subsystems", "a subsystem")):
        if world.get(key):
            raise NotEmitted(f"{why} (the emitted step holds our universe's laws alone)")
    if world.get("theory") not in ("newtonian", None):
        raise NotEmitted(f"the theory {world.get('theory')}: the emitted step holds Newtonian worlds")
    if world.get("nonvariational"):
        raise NotEmitted("a non-variational part (a Rayleigh function, an impact)")
    for term in world["terms"]:
        if term["kind"] not in ("potential", "hamiltonian", "lagrangian", "planet field"):
            raise NotEmitted(f"the term {term['kind']}")
    system = action_world.build(text)
    method = getattr(system, "method", None) or lagrangian_systems.default_method(system)
    axes = world["axes"]
    named = Names()
    labels = {}
    for c in world["constraints"]:
        tree = c["data"].get("length", {}).get("tree", {}) if c["kind"] == "rod" else {}
        if set(tree) == {"c"}:
            labels[tree["c"]] = f"l_{c['bodies'][0]}"
    constants = [named(labels.get(k, f"c{k}"), c) for k, c in enumerate(world.get("constants", []))]
    anchors = {a["name"]: named(a["name"], a["place"]) for a in world["anchors"]}
    rods = {c["bodies"][0]: c for c in world["constraints"] if c["kind"] == "rod"}
    for c in world["constraints"]:
        if c["kind"] != "rod":
            raise NotEmitted(f"the constraint {c['kind']}")
    names = {p["name"]: k for k, p in enumerate(world["particles"])}
    coordinates, makers, masses = [], [], []
    for p in world["particles"]:
        if p["held"] == "by":
            continue
        if p["name"] in rods:
            coordinates.append(f"{p['name']}.theta")
        elif p["held"] in ("", "rule"):
            coordinates.extend(f"{p['name']}.{AXIS_NAMES[i]}" for i in range(axes))
        else:
            raise NotEmitted(f"a particle held by {p['held']}")
    coordinates.extend(c["name"] for c in world.get("coordinates", []))
    index = {n: i for i, n in enumerate(coordinates)}
    trees = _Trees(constants, anchors, names, index)
    places = []
    offset = 0
    for p in world["particles"]:
        masses.append(named(f"m_{p['name']}", p["mass"]))
        if p["held"] == "by":
            tree = p["data"]["tree"]["tree"]
            places.append(lambda tree=tree: trees(tree))
        elif p["name"] in rods:
            rod = rods[p["name"]]
            anchor = anchors[rod["data"]["anchor"]["text"]]
            length = trees(rod["data"]["length"]["tree"])
            theta = S.variable(f"q{offset}")
            places.append(lambda a=anchor, l=length, th=theta: _vec_add(a, _scale(l, [S.sin(th),
                                                                                    S.negate(S.cos(th))])))
            offset += 1
        else:
            q = [S.variable(f"q{offset + i}") for i in range(axes)]
            places.append(lambda q=q: q)
            offset += axes
    trees.makers = places
    made = [maker() for maker in places]
    trees.places = made
    potential = S.ZERO
    for term in world["terms"]:
        if term["kind"] == "potential":
            potential = S.add(potential, trees(term["data"]["tree"]["tree"]))
    planet = next((t["data"]["planet"]["text"] for t in world["terms"] if t["kind"] == "planet field"), None)
    if planet is not None:
        gm, radius = named("GM", PLANETS[planet][0]), named("R", PLANETS[planet][1])
        for m, x in zip(masses, made):
            potential = S.add(potential, planet_potential(m, x, gm, radius))
    n = len(coordinates)
    velocities = [velocity(x, n) for x in made]
    model = Model(coordinates, made, [p["name"] for p in world["particles"]], potential, method=method)
    hamiltonians = [t for t in world["terms"] if t["kind"] == "hamiltonian"]
    extras = [t for t in world["terms"] if t["kind"] == "lagrangian"]
    if hamiltonians:
        if extras:
            raise NotEmitted("a world with both a hamiltonian and a lagrangian row")
        model.hamiltonian = S.add(*(trees(t["data"]["tree"]["tree"]) for t in hamiltonians))
    else:
        kinetic = S.add(*(S.multiply(S.number((1, 2)), m, _dot(v, v)) for m, v in zip(masses, velocities)))
        trees.velocities = velocities
        for t in extras:
            kinetic = S.add(kinetic, trees(t["data"]["tree"]["tree"]))
        model.kinetic = kinetic
    start_q, start_rate = system.start
    model.start_q = [float(getattr(x, "value", x)) for x in start_q]
    model.start_rate = [float(getattr(x, "value", x)) for x in start_rate]
    numeric = Model(model.names, named.numeric(model.places), model.particles, named.numeric(model.potential),
                    named.numeric(model.kinetic), named.numeric(model.hamiltonian), model.start_q, model.start_rate,
                    method, named, model)
    return numeric


def velocity(place, n):
    """x_dot = sum_j dx/dq_j v_j + dx/dt, each component an expression in q*, v* and t."""
    return [S.add(*(S.multiply(S.derivative(c, f"q{j}"), S.variable(f"v{j}")) for j in range(n)),
                  S.derivative(c, "t")) for c in place]


# ---- exact linear algebra on constant matrices -----------------------------------------------------------------------


def rational_inverse(matrix):
    """The inverse of a matrix of exact rationals, by Gauss and Jordan in exact arithmetic (no rounding)."""
    n = len(matrix)
    a = [list(row) + [S.ONE_R if i == j else S.ZERO_R for j in range(n)] for i, row in enumerate(matrix)]
    for col in range(n):
        pivot = next((r for r in range(col, n) if a[r][col][0] != 0), None)
        if pivot is None:
            raise NotEmitted("the mass matrix is singular")
        a[col], a[pivot] = a[pivot], a[col]
        inv = S.r_inv(a[col][col])
        a[col] = [S.r_mul(x, inv) for x in a[col]]
        for r in range(n):
            if r != col and a[r][col][0] != 0:
                f = a[r][col]
                a[r] = [S.r_add(x, S.r_neg(S.r_mul(f, y))) for x, y in zip(a[r], a[col])]
    return [row[n:] for row in a]


def constant_matrix(rows, what):
    out = []
    for row in rows:
        if not all(S.is_number(e) for e in row):
            raise NotEmitted(f"{what} moves with the state")
        out.append([S.value_of(e) for e in row])
    return out


# ---- the equations ---------------------------------------------------------------------------------------------------


@dataclass
class Equations:
    """What the stage prints and the step reads: forces, the drift q_dot(p) and, for RK4, the accelerations."""

    forces: list = field(default_factory=list)  # -dU/dq_i in q*, t
    drift: list = field(default_factory=list)  # q_dot_i in p* (Stormer-Verlet)
    accelerations: list = field(default_factory=list)  # q''_i in q*, v*, t (RK4)
    mass: list = field(default_factory=list)
    momenta: list = field(default_factory=list)  # p_i in q*, v*, t
    notes: list = field(default_factory=list)
    flow: list = field(default_factory=list)  # (q', p') in q*, p*, t: Hamilton's equations (implicit midpoint)
    velocity: list = field(default_factory=list)  # q' in q*, p*, t (implicit midpoint)


def equations(model):
    n = len(model.names)
    q = [f"q{i}" for i in range(n)]
    eq = Equations()
    eq.forces = [S.negate(S.derivative(model.potential, name)) for name in q]
    if model.method == "stormer-verlet":
        if model.hamiltonian is not None:
            h = model.hamiltonian
            if S.variables(h) - {f"p{i}" for i in range(n)}:
                raise NotEmitted("H's kinetic part holds the coordinates or t: not separable (A10.9)")
            eq.drift = [S.derivative(h, f"p{i}") for i in range(n)]
            k = constant_matrix([[S.derivative(d, f"p{j}") for j in range(n)] for d in eq.drift], "d2H/dp2")
            g = [S.value_of(S.substitute(d, {f"p{j}": S.ZERO for j in range(n)})) for d in eq.drift]
            kinv = rational_inverse(k)
            eq.mass = kinv
            eq.momenta = [S.add(*(S.multiply(S.number(kinv[i][j]), S.subtract(S.variable(f"v{j}"), S.number(g[j])))
                                  for j in range(n))) for i in range(n)]
            eq.notes.append("q_dot = dH/dp; M = (d2H/dp2)^-1, constant")
        else:
            t = model.kinetic
            first = [S.derivative(t, f"v{i}") for i in range(n)]
            mass = constant_matrix([[S.derivative(f, f"v{j}") for j in range(n)] for f in first], "M = d2T/dv2")
            rest = {f"v{j}": S.ZERO for j in range(n)}
            if any(S.substitute(f, rest) != S.ZERO for f in first) or S.substitute(t, rest) != S.ZERO:
                raise NotEmitted("T has a part linear in v or a part at rest: not separable (A10.9)")
            inv = rational_inverse(mass)
            eq.mass = mass
            eq.drift = [S.add(*(S.multiply(S.number(inv[i][j]), S.variable(f"p{j}")) for j in range(n)))
                        for i in range(n)]
            eq.momenta = first
            eq.notes.append("M = d2T/dv2, constant, inverted in exact rationals")
    elif model.method == "rk4":
        if model.kinetic is None:
            raise NotEmitted("RK4 on a hamiltonian row")
        lag = S.subtract(model.kinetic, model.potential)
        first = [S.derivative(lag, f"v{i}") for i in range(n)]
        mass = [[S.derivative(f, f"v{j}") for j in range(n)] for f in first]
        if any(S.variables(e) & {f"v{j}" for j in range(n)} for row in mass for e in row):
            raise NotEmitted("T is not quadratic in v")
        right = [S.add(S.derivative(lag, f"q{i}"),
                       S.negate(S.add(*(S.multiply(S.derivative(first[i], f"q{j}"), S.variable(f"v{j}"))
                                        for j in range(n)))),
                       S.negate(S.derivative(first[i], "t"))) for i in range(n)]
        eq.accelerations = solve_symbolic(mass, right)
        eq.mass, eq.momenta = mass, first
    elif model.method == "implicit-midpoint":
        _hamilton(model, eq, n)
    else:
        raise NotEmitted(f"the integrator {model.method}: the emitted step holds Stormer-Verlet, RK4, Boris and the "
                         "implicit midpoint rule")
    return eq


def _hamilton(model, eq, n):
    """Hamilton's equations q' = dH/dp, p' = -dH/dq for the implicit midpoint rule. From a Lagrangian with T quadratic
    in v: p = M(q, t) v + b(q, t), so v = M^-1 (p - b) (the adjugate for up to three coordinates), and p' = dL/dq at
    that v (Hamilton's -dH/dq). From a hamiltonian row quadratic in p: v = dH/dp, and p = K^-1 (v - g)."""
    qs, ps, vs = ([f"{c}{i}" for i in range(n)] for c in "qpv")
    if model.hamiltonian is not None:
        h = S.add(model.hamiltonian, model.potential)
        dh = [S.derivative(h, p) for p in ps]
        k = [[S.derivative(d, p) for p in ps] for d in dh]
        if any(S.variables(e) & set(ps) for row in k for e in row):
            raise NotEmitted("H is not quadratic in p: v(p) has no closed form here")
        g = [S.substitute(d, {p: S.ZERO for p in ps}) for d in dh]
        eq.velocity = dh
        eq.flow = dh + [S.negate(S.derivative(h, q)) for q in qs]
        eq.momenta = [S.substitute(e, {p: S.variable(v) for p, v in zip(ps, vs)})
                      for e in solve_symbolic(k, [S.subtract(S.variable(v), gi) for v, gi in zip(vs, g)])]
        eq.mass = k
        eq.notes.append("q' = dH/dp, p' = -dH/dq; the step solved by Newton, enclosed by Krawczyk")
        return
    lag = S.subtract(model.kinetic, model.potential)
    first = [S.derivative(lag, v) for v in vs]
    mass = [[S.derivative(f, v) for v in vs] for f in first]
    if any(S.variables(e) & set(vs) for row in mass for e in row):
        raise NotEmitted("T is not quadratic in v (a relativistic particle): v(p) has no closed form here")
    b = [S.substitute(f, {v: S.ZERO for v in vs}) for f in first]
    vel = solve_symbolic(mass, [S.subtract(S.variable(p), bi) for p, bi in zip(ps, b)])
    to_p = {v: e for v, e in zip(vs, vel)}
    eq.velocity = vel
    eq.flow = vel + [S.substitute(S.derivative(lag, q), to_p) for q in qs]
    eq.momenta, eq.mass = first, mass
    eq.notes.append("v = M^-1 (p - b), p' = dL/dq at v; the step solved by Newton, enclosed by Krawczyk")


def solve_symbolic(mass, right):
    """M^-1 r: exact rationals where M is constant, the adjugate over the determinant for up to three coordinates."""
    n = len(mass)
    if all(S.is_number(e) for row in mass for e in row):
        inv = rational_inverse([[S.value_of(e) for e in row] for row in mass])
        return [S.add(*(S.multiply(S.number(inv[i][j]), right[j]) for j in range(n))) for i in range(n)]
    if n == 1:
        return [S.divide(right[0], mass[0][0])]
    if n == 2:
        (a, b), (c, d) = mass
        det = S.subtract(S.multiply(a, d), S.multiply(b, c))
        return [S.divide(S.subtract(S.multiply(d, right[0]), S.multiply(b, right[1])), det),
                S.divide(S.subtract(S.multiply(a, right[1]), S.multiply(c, right[0])), det)]
    if n == 3:
        m = mass
        cof = [[S.subtract(S.multiply(m[(i + 1) % 3][(j + 1) % 3], m[(i + 2) % 3][(j + 2) % 3]),
                           S.multiply(m[(i + 1) % 3][(j + 2) % 3], m[(i + 2) % 3][(j + 1) % 3])) for j in range(3)]
               for i in range(3)]
        det = S.add(*(S.multiply(m[0][j], cof[0][j]) for j in range(3)))
        return [S.divide(S.add(*(S.multiply(cof[j][i], right[j]) for j in range(3))), det) for i in range(3)]
    raise NotEmitted("a mass matrix of more than three coordinates that moves with the state")


# ---- the emitted world -----------------------------------------------------------------------------------------------


@dataclass
class Emitted:
    """A world's emitted step: the state's names, the programs, and what the run reads."""

    name: str
    method: str
    h: float
    state: list  # names of the state's intervals, in order (the last is t)
    init: Program  # the start's numbers -> the state
    step: Program  # the state -> the state one step on
    observe: Program  # the state -> the watched quantities
    start: list  # the init program's inputs, floats
    observables: list = field(default_factory=list)  # names of observe's outputs
    stop_steps: int = 0  # stop after so many steps (0: by a watch)
    watches: list = field(default_factory=list)  # (label, observable index, value)
    stop_watch: str = ""
    listing: list = field(default_factory=list)  # the equations as text, for `stage emit`
    compare: list = field(default_factory=list)  # the state's indices the reference also reports
    jacobian: Program = None  # the box of states -> the step's Jacobian over it, row-major (Lohner's method);
    # for the implicit midpoint rule, the Jacobian of the field X
    field: Program = None  # the implicit midpoint rule: the state -> X = (q', p'); then `step` is None

    def blocks(self):
        """The coordinates in groups that do not act on one another: the connected parts of the step's Jacobian,
        from its exact zeros. Lohner's frame is carried for each group apart (decision E9)."""
        nc = len(self.state) - 1
        if self.jacobian is None:
            return [list(range(nc))]
        zero = self.jacobian.code
        group = list(range(nc))

        def root(i):
            while group[i] != i:
                group[i] = group[group[i]]
                i = group[i]
            return i

        for i in range(nc):
            for j in range(nc):
                ins = zero[self.jacobian.outputs[i * nc + j]]
                if i != j and not (ins[0] == "k" and ins[1] == 0.0 and ins[2] == 0.0):
                    group[root(i)] = root(j)
        found = {}
        for i in range(nc):
            found.setdefault(root(i), []).append(i)
        return sorted(found.values())

    def source_key(self):
        return json.dumps([self.method, self.h, self.state, self.init.code, self.step.code if self.step else None,
                           self.observe.code, self.jacobian.code if self.jacobian else None,
                           self.field.code if self.field else None, self.start], sort_keys=True)


def _apparatus(form):
    """(dt, stop steps, watches, stop watch) from the form's calls."""
    from simulation.language import form as F
    dt, stop_time, stop_watch, watches = None, None, "", []
    labels = {w.call: w.label for w in form.watches}
    for position, call in enumerate(form.calls):
        args = {k: a.value for k, a in call.args.items()}
        if call.method == "set_step_size":
            dt = float(args["dt"].value) if hasattr(args["dt"], "value") else float(args["dt"].number)
        elif call.method == "stop_at_time":
            stop_time = args["time"]
        elif call.method == "stop_when":
            stop_watch = getattr(args["watch"], "text", None) or getattr(args["watch"], "name", str(args["watch"]))
        elif call.method in ("watch_velocity", "watch_position"):
            key = "v" if call.method == "watch_velocity" else "x"
            axis = args.get("axis")
            target = args.get("object_id")
            watches.append((labels.get(position, f"watch{position}"), call.method,
                            getattr(target, "text", getattr(target, "name", str(target))),
                            _axis(axis), _float(args[key])))
        elif call.method == "watch_meeting":
            names = tuple(getattr(args[k], "text", getattr(args[k], "name", str(args[k])))
                          for k in ("first_id", "second_id"))
            watches.append((labels.get(position, f"watch{position}"), call.method, names,
                            _axis(args.get("axis")), 0.0))
        elif call.method.startswith("watch") or call.method.startswith("stop"):
            raise NotEmitted(f"the call {call.method}")
    if dt is None:
        raise NotEmitted("no step size")
    return dt, (None if stop_time is None else _float(stop_time)), watches, stop_watch


def _axis(value):
    """A watch's axis: a number, a word x, y, z or w, or none (the first axis)."""
    if value is None:
        return 0
    word = getattr(value, "word", None)
    if word is not None:
        return AXIS_NAMES.index(word) if word in AXIS_NAMES else 0
    return int(_float(value))


def _float(value):
    for attr in ("value", "number", "n"):
        if hasattr(value, attr):
            return float(getattr(value, attr))
    return float(value)


def emit_form(form, name="the world"):
    """The Emitted of a lowered form: a world of the action's rows (add_action_system) or charges stepped by Boris."""
    dt, stop_time, watches, stop_watch = _apparatus(form)
    call = next((c for c in form.calls if c.method == "add_action_system"), None)
    if call is not None:
        model = rows_model(call.args["system"].value.args["text"].text)
        made = emit_rows(model, dt, name)
    else:
        from simulation.language import action
        made_form, world = action.through(form)
        if isinstance(world, str):
            raise NotEmitted(world)
        if any(t.kind == "charge" for t in world.terms):
            made = emit_boris(world, dt, name)
        else:
            made = emit_particles(world, made_form, dt, name)
    if stop_time is not None:
        made.stop_steps = int(round(stop_time / dt))
    made.stop_watch = stop_watch
    for label, kind, target, axis, value in watches:
        if kind == "watch_meeting":  # the two bodies at one place on the axis: x_a - x_b reaches 0
            if len(made.state) - 1 > 2 * len(target) and made.observables[0].endswith(".x.x") and \
                    f"{target[0]}.x.y" in made.observables and getattr(made, "axes_given", True) is False:
                raise NotEmitted(f"the meeting {label} on every axis")
            keys = [f"{b}.x.{AXIS_NAMES[axis]}" for b in target]
            if any(k not in made.observables for k in keys):
                raise NotEmitted(f"the watch {label} on {keys}")
            outs = made.observe.outputs
            gap = made.observe.sub(outs[made.observables.index(keys[0])], outs[made.observables.index(keys[1])])
            outs.append(gap)
            made.observables.append(f"{target[0]}-{target[1]}.x.{AXIS_NAMES[axis]}")
            made.watches.append((label, len(made.observables) - 1, 0.0))
            continue
        key = f"{target}.{'v' if kind == 'watch_velocity' else 'x'}.{AXIS_NAMES[axis]}"
        if key not in made.observables:
            raise NotEmitted(f"the watch {label} on {key}")
        made.watches.append((label, made.observables.index(key), value))
    if not made.stop_steps and not made.stop_watch:
        raise NotEmitted("no stop the emitted run holds")
    return made


def emit_rows(model, h, name):
    eq = equations(model)
    n = len(model.names)
    hr = S.from_float(h)
    if model.method == "implicit-midpoint":
        return _emit_implicit(model, eq, h, name)
    if model.method == "stormer-verlet":
        state = [f"q{i}" for i in range(n)] + [f"p{i}" for i in range(n)] + ["t"]
    else:
        state = [f"q{i}" for i in range(n)] + [f"v{i}" for i in range(n)] + ["t"]
    # init: start floats -> state
    init = Program()
    env = {f"q{i}": init.input(f"q{i}") for i in range(n)}
    env.update({f"v{i}": init.input(f"v{i}") for i in range(n)})
    env["t"] = init.input("t")
    if model.method == "stormer-verlet":
        init.outputs = [env[f"q{i}"] for i in range(n)] + [init.value(p, env) for p in eq.momenta] + [env["t"]]
    else:
        init.outputs = [env[s] for s in state]
    step = Program()
    env = {s: step.input(s) for s in state}
    half, full = step.const(S.r_mul(hr, (1, 2))), step.const(hr)
    t0 = env["t"]
    t1 = step.add(t0, full)
    if model.method == "stormer-verlet":
        force = [step.value(f, env) for f in eq.forces]
        p_half = [step.add(env[f"p{i}"], step.mul(half, force[i])) for i in range(n)]
        penv = {f"p{i}": p_half[i] for i in range(n)}
        q1 = [step.add(env[f"q{i}"], step.mul(full, step.value(eq.drift[i], penv))) for i in range(n)]
        env1 = {f"q{i}": q1[i] for i in range(n)}
        env1["t"] = t1
        force1 = [step.value(f, env1) for f in eq.forces]
        p1 = [step.add(p_half[i], step.mul(half, force1[i])) for i in range(n)]
        step.outputs = q1 + p1 + [t1]
    else:
        th = step.add(t0, half)
        sixth = step.const(S.r_mul(hr, (1, 6)))
        two = step.const((2, 1))

        def acc(q, v, t):
            e = {f"q{i}": q[i] for i in range(n)}
            e.update({f"v{i}": v[i] for i in range(n)})
            e["t"] = t
            return [step.value(a, e) for a in eq.accelerations]

        q0 = [env[f"q{i}"] for i in range(n)]
        v0 = [env[f"v{i}"] for i in range(n)]
        a1 = acc(q0, v0, t0)
        q2 = [step.add(q0[i], step.mul(half, v0[i])) for i in range(n)]
        v2 = [step.add(v0[i], step.mul(half, a1[i])) for i in range(n)]
        a2 = acc(q2, v2, th)
        q3 = [step.add(q0[i], step.mul(half, v2[i])) for i in range(n)]
        v3 = [step.add(v0[i], step.mul(half, a2[i])) for i in range(n)]
        a3 = acc(q3, v3, th)
        q4 = [step.add(q0[i], step.mul(full, v3[i])) for i in range(n)]
        v4 = [step.add(v0[i], step.mul(full, a3[i])) for i in range(n)]
        a4 = acc(q4, v4, t1)

        def combine(x, k1, k2, k3, k4):
            s = step.add(step.add(k1, step.mul(two, k2)), step.add(step.mul(two, k3), k4))
            return step.add(x, step.mul(sixth, s))

        step.outputs = ([combine(q0[i], v0[i], v2[i], v3[i], v4[i]) for i in range(n)]
                        + [combine(v0[i], a1[i], a2[i], a3[i], a4[i]) for i in range(n)] + [t1])
    # observe: each particle's place and velocity, from the state
    observe = Program()
    env = {s: observe.input(s) for s in state}
    if model.method == "stormer-verlet":
        penv = {f"p{i}": env[f"p{i}"] for i in range(n)}
        for i in range(n):
            env[f"v{i}"] = observe.value(eq.drift[i], penv)
    names, outs = [], []
    for pname, place in zip(model.particles, model.places):
        for a, c in enumerate(place):
            names.append(f"{pname}.x.{AXIS_NAMES[a]}")
            outs.append(observe.value(c, env))
        for a, c in enumerate(velocity(place, n)):
            names.append(f"{pname}.v.{AXIS_NAMES[a]}")
            outs.append(observe.value(c, env))
    observe.outputs = outs
    listing = _rows_listing(model, eq)
    return Emitted(name, model.method, h, state, init, step, observe,
                   model.start_q + model.start_rate + [0.0], names, listing=listing,
                   compare=list(range(len(state) - 1)), jacobian=_rows_jacobian(eq, state, n, hr, model.method))


def _emit_implicit(model, eq, h, name):
    """The implicit midpoint rule: the field X = (q', p') and its Jacobian dX/dz as programs; the back end's run-time
    solves each step by Newton's method and encloses it by Krawczyk's operator (decision E10)."""
    n = len(model.names)
    state = [f"q{i}" for i in range(n)] + [f"p{i}" for i in range(n)] + ["t"]
    init = Program()
    env = {f"q{i}": init.input(f"q{i}") for i in range(n)}
    env.update({f"v{i}": init.input(f"v{i}") for i in range(n)})
    env["t"] = init.input("t")
    init.outputs = [env[f"q{i}"] for i in range(n)] + [init.value(p, env) for p in eq.momenta] + [env["t"]]
    flow = Program()
    env = {s: flow.input(s) for s in state}
    flow.outputs = [flow.value(f, env) for f in eq.flow]
    jac = Program()
    env = {s: jac.input(s) for s in state}
    jac.outputs = [jac.value(S.derivative(f, z), env) for f in eq.flow for z in state[:-1]]
    observe = Program()
    env = {s: observe.input(s) for s in state}
    for i in range(n):
        env[f"v{i}"] = observe.value(eq.velocity[i], env)
    names, outs = [], []
    for pname, place in zip(model.particles, model.places):
        for a, c in enumerate(place):
            names.append(f"{pname}.x.{AXIS_NAMES[a]}")
            outs.append(observe.value(c, env))
        for a, c in enumerate(velocity(place, n)):
            names.append(f"{pname}.v.{AXIS_NAMES[a]}")
            outs.append(observe.value(c, env))
    observe.outputs = outs
    return Emitted(name, model.method, h, state, init, None, observe, model.start_q + model.start_rate + [0.0], names,
                   listing=_rows_listing(model, eq), compare=list(range(len(state) - 1)), jacobian=jac, field=flow)


def _rows_listing(model, eq):
    """The equations in the world's named constants (the code holds their exact values); each sum under a root or
    a reciprocal is written once, as s1, s2, ..."""
    n = len(model.names)
    table, named = model.names_table, model.named or model
    rows = [("U", named.potential)]
    rows.append(("H_kinetic", named.hamiltonian) if named.hamiltonian is not None else ("T", named.kinetic))
    rows += [(f"Q{i} = -dU/dq{i}", S.negate(S.derivative(named.potential, f"q{i}"))) for i in range(n)]
    if model.method == "stormer-verlet" and named.hamiltonian is not None:
        rows += [(f"q{i}' = dH/dp{i}", S.derivative(named.hamiltonian, f"p{i}")) for i in range(n)]
    rows += [(f"q{i}''", a) for i, a in enumerate(eq.accelerations)]
    if model.method == "implicit-midpoint":
        rows += [(f"q{i}' = dH/dp{i}", e) for i, e in enumerate(eq.flow[:n])]
        rows += [(f"p{i}' = -dH/dq{i}", e) for i, e in enumerate(eq.flow[n:])]
    short = S.abbreviations([e for _, e in rows])
    out = ["coordinates  " + "  ".join(f"q{i} = {name}" for i, name in enumerate(model.names))]
    out += [f"{label} = {S.text(e, short)}" for label, e in rows]
    if model.method == "stormer-verlet" and named.hamiltonian is None:
        first = [S.derivative(named.kinetic, f"v{i}") for i in range(n)]
        m = "; ".join(", ".join(S.text(S.derivative(f, f"v{j}")) for j in range(n)) for f in first)
        out.append(f"M = d2T/dv2 = [{m}], constant; q' = M^-1 p, M^-1 in exact rationals")
    if short:
        out.append("where")
        for base, name in short.items():
            out.append(f"  {name} = {S.text(base, {b: k for b, k in short.items() if b != base})}")
    if table is not None and table.values:
        out += ["constants (the code holds each as its exact binary64 rational)"] + table.table()
    return out


# ---- charges stepped by Boris ----------------------------------------------------------------------------------------


def emit_boris(world, h, name):
    """Charges in uniform E and B and each other's Coulomb field, by Boris's leapfrog as the reference steps them
    (simulation/charges.py, A11.12): x1 = x + h w; E at x1; w1 = Boris(w, q E, B, h). The state is each charge's place
    and half-step velocity w, and t. The turn's numbers, t = q B h / 2m and s = 2t / (1 + t^2), are exact rationals."""
    from physics.electromagnetism.charge.units import COULOMB_CONSTANT
    if world.axes != 2:
        raise NotEmitted("Boris in three axes (the emitted step holds a plane, B across it)")
    charges, e0, b, coulomb = {}, None, S.ZERO, False
    for term in world.terms:
        if term.kind == "charge":
            charges[term.bodies[0]] = S.number(float(term.data["q"].value))
        elif term.kind == "uniform E":
            if e0 is not None:
                raise NotEmitted("two uniform electric fields")
            e0 = [S.number(float(c.value)) for c in term.data["field"].components]
        elif term.kind == "uniform B":
            b = S.add(b, S.number(float(term.data["field"].value)))
        elif term.kind == "coulomb":
            coulomb = True
        else:
            raise NotEmitted(f"the term {term.kind} beside charges")
    if world.constraints or world.nonvariational or world.bends:
        raise NotEmitted("a constraint, a non-variational part or a bend beside charges")
    e0 = e0 or [S.ZERO, S.ZERO]
    bodies = [p for p in world.particles]
    if any(p.name not in charges or p.held for p in bodies):
        raise NotEmitted("a body without a charge, or held, beside charges")
    k = S.number(float(COULOMB_CONSTANT.value))
    masses = [S.number(float(p.mass.value)) for p in bodies]
    qs = [charges[p.name] for p in bodies]
    nb = len(bodies)
    places = [[S.variable(f"X{i}_{a}") for a in range(2)] for i in range(nb)]

    def field_at(i):
        total = list(e0)
        if coulomb:
            for j in range(nb):
                if j != i:
                    d = _vec_sub(places[i], places[j])
                    r2 = _dot(d, d)
                    total = _vec_add(total, _scale(S.multiply(k, qs[j], S.power(r2, (-3, 2))), d))
        return total

    fields = [field_at(i) for i in range(nb)]

    def turned(i, span):
        """Boris's velocity a span later (charges._turn): kick, turn, turn, kick; in W (velocity) and E (field)."""
        w = [S.variable(f"W{i}_{a}") for a in range(2)]
        e = [S.variable(f"E{i}_{a}") for a in range(2)]
        c = S.divide(S.multiply(qs[i], S.number(span), S.number((1, 2))), masses[i])
        kick = _scale(c, e)
        before = _vec_add(w, kick)
        t = S.multiply(c, b)
        s = S.divide(S.multiply(S.number(2), t), S.add(S.ONE, S.power(t, 2)))
        if not S.is_number(s):
            raise NotEmitted("a magnetic field that moves with the place")

        def mag(v, x):
            return [S.multiply(x, v[1]), S.negate(S.multiply(x, v[0]))]

        middle = _vec_add(before, mag(before, t))
        return _vec_add(_vec_add(before, mag(middle, s)), kick)

    state = [f"x{i}_{a}" for i in range(nb) for a in range(2)] + [f"w{i}_{a}" for i in range(nb) for a in range(2)]
    state.append("t")
    # init: x0, v0 -> x0, w_(1/2) by a turn over h/2 (charges._begin)
    init = Program()
    xs = [[init.input(f"x{i}_{a}") for a in range(2)] for i in range(nb)]
    vs = [[init.input(f"v{i}_{a}") for a in range(2)] for i in range(nb)]
    tin = init.input("t")
    init.outputs = [x for row in xs for x in row] + _boris_update(init, xs, vs, fields, turned, h / 2, nb) + [tin]
    step = Program()
    env = {s: step.input(s) for s in state}
    full = step.const(S.from_float(h))
    x1 = [[step.add(env[f"x{i}_{a}"], step.mul(full, env[f"w{i}_{a}"])) for a in range(2)] for i in range(nb)]
    ws = [[env[f"w{i}_{a}"] for a in range(2)] for i in range(nb)]
    step.outputs = [x for row in x1 for x in row] + _boris_update(step, x1, ws, fields, turned, h, nb)
    step.outputs.append(step.add(env["t"], full))
    observe = Program()
    oenv = {s: observe.input(s) for s in state}
    observe.outputs = [oenv[f"x{i}_{a}"] for i in range(nb) for a in range(2)]
    names = [f"{p.name}.x.{AXIS_NAMES[a]}" for p in bodies for a in range(2)]
    start = [float(c.value) for p in bodies for c in p.place.components] + \
            [float(c.value) for p in bodies for c in p.velocity.components] + [0.0]
    listing = ["state  x_i (place), w_i (velocity half a step back), t; i over " + ", ".join(p.name for p in bodies),
               "E_i(x) = E0" + (" + sum_(j != i) k q_j (x_i - x_j) / |x_i - x_j|^3" if coulomb else ""),
               "x_i' = x_i + h w_i",
               "c_i = q_i h / (2 m_i);  t_i = c_i B;  s_i = 2 t_i / (1 + t_i^2)  (exact rationals)",
               "w- = w_i + c_i E_i(x');  w* = w- + w- x t_i;  w_i' = w- + w* x s_i + c_i E_i(x')",
               "v x b = (b v_y, -b v_x) in the plane, B across it",
               "constants (the code holds each as its exact binary64 rational)",
               f"  h            {h!r}  s", f"  E0           ({S.text(e0[0])}, {S.text(e0[1])})  V/m",
               f"  B            {S.text(b)}  T", f"  k            {float(COULOMB_CONSTANT.value)!r}  N m^2/C^2"]
    for p, q, m in zip(bodies, qs, masses):
        listing.append(f"  q_{p.name:<10} {S.evaluate(q, {})!r}  C")
        listing.append(f"  m_{p.name:<10} {S.evaluate(m, {})!r}  kg")
    return Emitted(name, "boris", h, state, init, step, observe, start, names, listing=listing,
                   compare=list(range(len(state) - 1)), jacobian=_boris_jacobian(state, nb, fields, turned, h))


def _boris_update(program, places, velocities, fields, turned, span, nb):
    env = {f"X{i}_{a}": places[i][a] for i in range(nb) for a in range(2)}
    out = []
    for i in range(nb):
        e = [program.value(c, env) for c in fields[i]]
        w = turned(i, span)
        wenv = {f"W{i}_{a}": velocities[i][a] for a in range(2)}
        wenv.update({f"E{i}_{a}": e[a] for a in range(2)})
        out += [program.value(c, wenv) for c in w]
    return out


# ---- the step's Jacobian over a box (Lohner's method, decision E9) ---------------------------------------------------


class _Rows:
    """Rows of derivatives along the state's nc coordinates: each entry an instruction, or None for an exact 0."""

    def __init__(self, program, nc):
        self.p, self.nc = program, nc
        self.one = program.const(S.ONE_R)
        self.zero = program.const(S.ZERO_R)

    def unit(self, j):
        return [self.one if k == j else None for k in range(self.nc)]

    def combine(self, terms):
        """sum of c * row over (c, row); c an instruction, or None for 1."""
        out = [None] * self.nc
        for c, row in terms:
            for j, x in enumerate(row):
                if x is None:
                    continue
                y = x if c is None else (c if x == self.one else self.p.mul(c, x))
                out[j] = y if out[j] is None else self.p.add(out[j], y)
        return out

    def dual(self, e, values, rows):
        """e's value over the box and its row, by the chain rule through e's variables (symbolic derivatives)."""
        terms = []
        for name in sorted(S.variables(e)):
            if rows.get(name) is None:
                continue
            d = S.derivative(e, name)
            if d == S.ZERO:
                continue
            terms.append((None if d == S.ONE else self.p.value(d, values), rows[name]))
        return self.p.value(e, values), self.combine(terms)

    def step(self, base, c, d):
        """(value, row) of base + c d, base and d each (value, row)."""
        return self.p.add(base[0], self.p.mul(c, d[0])), self.combine([(None, base[1]), (c, d[1])])

    def outputs(self, rows):
        return [self.zero if x is None else x for row in rows for x in row]


def _rows_jacobian(eq, state, n, hr, method):
    """The Jacobian of one Stormer-Verlet or RK4 step over a box of states: each stage's value over the box and its
    derivatives along the state, the derivatives of the forces and accelerations taken symbolically."""
    jac = Program()
    env = {s: jac.input(s) for s in state}
    nc = len(state) - 1
    r = _Rows(jac, nc)
    rows = {s: r.unit(j) for j, s in enumerate(state[:-1])}
    half, full = jac.const(S.r_mul(hr, (1, 2))), jac.const(hr)
    t0 = env["t"]
    t1 = jac.add(t0, full)
    if method == "stormer-verlet":
        q = [(env[f"q{i}"], rows[f"q{i}"]) for i in range(n)]
        p = [(env[f"p{i}"], rows[f"p{i}"]) for i in range(n)]
        force = [r.dual(f, env, rows) for f in eq.forces]
        ph = [r.step(p[i], half, force[i]) for i in range(n)]
        penv, prow = {f"p{i}": ph[i][0] for i in range(n)}, {f"p{i}": ph[i][1] for i in range(n)}
        q1 = [r.step(q[i], full, r.dual(eq.drift[i], penv, prow)) for i in range(n)]
        env1, rows1 = {f"q{i}": q1[i][0] for i in range(n)}, {f"q{i}": q1[i][1] for i in range(n)}
        env1["t"] = t1
        p1 = [r.step(ph[i], half, r.dual(f, env1, rows1)) for i, f in enumerate(eq.forces)]
        jac.outputs = r.outputs([x[1] for x in q1 + p1])
        return jac
    th = jac.add(t0, half)
    sixth, two = jac.const(S.r_mul(hr, (1, 6))), jac.const((2, 1))

    def acc(qs, vs, t):
        e = {f"q{i}": qs[i][0] for i in range(n)}
        e.update({f"v{i}": vs[i][0] for i in range(n)})
        e["t"] = t
        rw = {f"q{i}": qs[i][1] for i in range(n)}
        rw.update({f"v{i}": vs[i][1] for i in range(n)})
        return [r.dual(a, e, rw) for a in eq.accelerations]

    q0 = [(env[f"q{i}"], rows[f"q{i}"]) for i in range(n)]
    v0 = [(env[f"v{i}"], rows[f"v{i}"]) for i in range(n)]
    a1 = acc(q0, v0, t0)
    q2, v2 = [r.step(q0[i], half, v0[i]) for i in range(n)], [r.step(v0[i], half, a1[i]) for i in range(n)]
    a2 = acc(q2, v2, th)
    q3, v3 = [r.step(q0[i], half, v2[i]) for i in range(n)], [r.step(v0[i], half, a2[i]) for i in range(n)]
    a3 = acc(q3, v3, th)
    q4, v4 = [r.step(q0[i], full, v3[i]) for i in range(n)], [r.step(v0[i], full, a3[i]) for i in range(n)]
    a4 = acc(q4, v4, t1)

    def combine(x, k1, k2, k3, k4):
        return r.combine([(None, x[1]), (sixth, k1[1]), (jac.mul(sixth, two), k2[1]), (jac.mul(sixth, two), k3[1]),
                          (sixth, k4[1])])

    jac.outputs = r.outputs([combine(q0[i], v0[i], v2[i], v3[i], v4[i]) for i in range(n)]
                            + [combine(v0[i], a1[i], a2[i], a3[i], a4[i]) for i in range(n)])
    return jac


def _boris_jacobian(state, nb, fields, turned, h):
    """The Jacobian of one Boris step over a box: x1 = x + h w; w1 = turn(w, E(x1)), linear in w and E, with E's
    derivatives along the places taken symbolically."""
    jac = Program()
    env = {s: jac.input(s) for s in state}
    r = _Rows(jac, len(state) - 1)
    rows = {s: r.unit(j) for j, s in enumerate(state[:-1])}
    full = jac.const(S.from_float(h))
    x1 = [[r.step((env[f"x{i}_{a}"], rows[f"x{i}_{a}"]), full, (env[f"w{i}_{a}"], rows[f"w{i}_{a}"]))
           for a in range(2)] for i in range(nb)]
    xenv = {f"X{i}_{a}": x1[i][a][0] for i in range(nb) for a in range(2)}
    xrow = {f"X{i}_{a}": x1[i][a][1] for i in range(nb) for a in range(2)}
    w1 = []
    for i in range(nb):
        e = [r.dual(c, xenv, xrow) for c in fields[i]]
        wenv = {f"W{i}_{a}": env[f"w{i}_{a}"] for a in range(2)}
        wrow = {f"W{i}_{a}": rows[f"w{i}_{a}"] for a in range(2)}
        wenv.update({f"E{i}_{a}": e[a][0] for a in range(2)})
        wrow.update({f"E{i}_{a}": e[a][1] for a in range(2)})
        w1 += [r.dual(c, wenv, wrow) for c in turned(i, h)]
    jac.outputs = r.outputs([x[1] for row in x1 for x in row] + [x[1] for x in w1])
    return jac


# ---- free particles of a form: planet, uniform fields, given forces (Tiers 0 to 3) ------------------------------------

PARTICLE_TERMS = ("planet field", "uniform field", "given force", "gravity field", "out of a field", "gravitation")
WORLD_METHODS = {"velocity verlet": "verlet", "explicit euler": "euler", "symplectic euler": "symplectic"}


def _form_vector(value, axes):
    """A form value (a vector, or one quantity on a line) as floats, one an axis."""
    if value is None:
        return [0.0] * axes
    if hasattr(value, "components"):
        return [float(c.value) for c in value.components]
    return [float(value.value)] * axes


def emit_particles(world, through, h, name):
    """Free particles in fields and in Newton's gravitation, as the Scene steps them. A body with a mass steps by its
    action's Stormer-Verlet (Scene.step_by_action, A10.9), or, where the program names an integrator or the body
    feels gravitation, by the World's integrator (velocity Verlet, explicit or symplectic Euler, simulation/world.py).
    U = -m a . x for its uniform field (or the gravity field), minus f . x for each given force, plus the planet's
    pull (A5.27), plus -G m_i m_j / r for each pair in gravitation (A5.8). A body with no mass follows its given
    acceleration: by the closed form (Stormer-Verlet is exact there), or by the integrator the program names. The
    state is each body's place and velocity, and t."""
    from physics.gravitation.units import G, PLANETS
    from simulation.language import action as A
    for key, why in (("bends", "an alternate universe"), ("constraints", "a constraint"),
                     ("nonvariational", "a non-variational part (a contact, an impact, a drag)"),
                     ("subsystems", "a subsystem")):
        if getattr(world, key, ()):
            raise NotEmitted(f"{why} (the emitted step holds free particles in fields and in gravitation)")
    if world.theory not in ("newtonian", None):
        raise NotEmitted(f"the theory {world.theory}: the emitted step holds Newtonian worlds")
    named = A.named_integrator(world)
    if named is not None and named not in WORLD_METHODS:
        raise NotEmitted(f"the integrator {named} of the engine's World")
    if A.relativity_c(world) is not None:
        raise NotEmitted("a relativistic body (Tier 13b): its momentum is not m v")
    for term in world.terms:
        if term.kind not in PARTICLE_TERMS:
            raise NotEmitted(f"the term {term.kind}")
        if term.kind == "given force" and (term.data.get("time") is not None or term.data.get("force") is None):
            raise NotEmitted("a force scheduled at a moment (L holds t; not in the emitted step yet)")
    if any(c.method == "set_metric" for c in through.calls):
        raise NotEmitted("a metric set by the program")
    stepped = {getattr(c.args["object_id"].value, "name", None) for c in through.calls if c.method == "step_by_action"}
    pulled = set(A.in_gravitation(world))
    world_method = WORLD_METHODS.get(named or "explicit euler")
    axes = world.axes
    planet = next((t for t in world.terms if t.kind == "planet field"), None)
    gravity = next((t for t in world.terms if t.kind == "gravity field"), None)
    if planet is not None and axes < 2:
        raise NotEmitted("the planet's pull on a line")
    bodies, methods, masses, places, own, starts = [], [], [], [], [], []
    for k, particle in enumerate(world.particles):
        if particle.held:
            raise NotEmitted(f"{particle.name} is held ({particle.held}): no degree of freedom of its own")
        if particle.place is None or particle.velocity is None:
            raise NotEmitted(f"{particle.name} has no place or no velocity")
        x = [S.variable(f"X{k}_{a}") for a in range(axes)]
        uniform = next((t for t in world.terms if t.kind == "uniform field" and particle.name in t.bodies), None)
        if particle.mass is None:
            methods.append(world_method if named is not None else "verlet")
            masses.append(None)
            own.append([S.number(c) for c in _form_vector(uniform.data["a"] if uniform is not None else None, axes)])
        else:
            if particle.name in stepped:
                methods.append("verlet")
            elif named is not None or particle.name in pulled:
                methods.append(world_method)
            else:
                raise NotEmitted(f"the engine steps {particle.name}, not its action nor the World")
            m = S.number(float(particle.mass.value))
            u = S.ZERO
            field = uniform.data["a"] if uniform is not None else None
            if field is None and gravity is not None and not A._unpulled(world, particle.name, "uniform field"):
                field = gravity.data["g"]
            if field is not None:
                u = S.subtract(u, S.multiply(m, _dot([S.number(c) for c in _form_vector(field, axes)], x)))
            for t in world.terms:
                if t.kind == "given force" and t.bodies[0] == particle.name:
                    u = S.subtract(u, _dot([S.number(c) for c in _form_vector(t.data["force"], axes)], x))
            if planet is not None and not A._unpulled(world, particle.name):
                gm, radius = (S.number(float(q.value)) for q in PLANETS[planet.data["planet"].text])
                if planet.data.get("centred"):
                    u = S.add(u, S.negate(S.divide(S.multiply(gm, m), S.sqrt(_dot(x, x)))))
                else:
                    u = S.add(u, planet_potential(m, x, gm, radius))
            masses.append(m)
            own.append(u)
        bodies.append(particle.name)
        places.append(x)
        starts.append((_form_vector(particle.place, axes), _form_vector(particle.velocity, axes)))
    nb = len(bodies)
    pair = S.ZERO  # A5.8: -S / r for each pair in gravitation, S = G m_i m_j, or k_j m_i where j is given by G M = k_j
    members = [k for k, b in enumerate(bodies) if b in pulled]
    g_const = S.number(float(G.value))
    for a_, i in enumerate(members):
        for j in members[a_ + 1:]:
            gi, gj = (world.particles[i].data.get("gm"), world.particles[j].data.get("gm"))
            if gj is not None:
                strength = S.multiply(S.number(float(gj.value)), masses[i])
            elif gi is not None:
                strength = S.multiply(S.number(float(gi.value)), masses[j])
            else:
                strength = S.multiply(g_const, masses[i], masses[j])
            d = _vec_sub(places[i], places[j])
            pair = S.subtract(pair, S.divide(strength, S.sqrt(_dot(d, d))))
    accelerations = []
    for k in range(nb):
        if masses[k] is None:
            accelerations.append(own[k])
            continue
        u = S.add(own[k], pair) if k in members else own[k]
        accelerations.append([S.negate(S.divide(S.derivative(u, f"X{k}_{a}"), masses[k])) for a in range(axes)])
    xs = [f"x{k}_{a}" for k in range(nb) for a in range(axes)]
    vs = [f"v{k}_{a}" for k in range(nb) for a in range(axes)]
    state = xs + vs + ["t"]
    hr = S.from_float(h)
    each = [methods[k] for k in range(nb) for _ in range(axes)]

    def stepper(program, x0, v0, t, half, full, lift, acc, add):
        """One step of every body by its method: lift(c, value) scales, add(a, b) sums; acc(places, t)."""
        a0 = acc(x0, t)
        t1 = t if t is None else program.add(t, full)
        x1, v1, vh = [None] * len(x0), [None] * len(x0), [None] * len(x0)
        for i, m_ in enumerate(each):
            if m_ == "verlet":
                vh[i] = add(v0[i], lift(half, a0[i]))
                x1[i] = add(x0[i], lift(full, vh[i]))
            elif m_ == "euler":
                x1[i], v1[i] = add(x0[i], lift(full, v0[i])), add(v0[i], lift(full, a0[i]))
            else:
                v1[i] = add(v0[i], lift(full, a0[i]))
                x1[i] = add(x0[i], lift(full, v1[i]))
        if "verlet" in each:
            a1 = acc(x1, t1)
            for i, m_ in enumerate(each):
                if m_ == "verlet":
                    v1[i] = add(vh[i], lift(half, a1[i]))
        return x1, v1, t1

    init = Program()
    init.outputs = [init.input(n_) for n_ in state]
    step = Program()
    env = {n_: step.input(n_) for n_ in state}

    def acc_values(xs_, t):
        e = {f"X{k}_{a}": xs_[k * axes + a] for k in range(nb) for a in range(axes)}
        e["t"] = t
        return [step.value(c, e) for row in accelerations for c in row]

    x1, v1, t1 = stepper(step, [env[n_] for n_ in xs], [env[n_] for n_ in vs], env["t"],
                         step.const(S.r_mul(hr, (1, 2))), step.const(hr), step.mul, acc_values, step.add)
    step.outputs = x1 + v1 + [t1]
    jac = Program()
    env = {n_: jac.input(n_) for n_ in state}
    r = _Rows(jac, len(state) - 1)
    rows = {n_: r.unit(j) for j, n_ in enumerate(state[:-1])}

    def acc_duals(xs_, t):
        values = {f"X{k}_{a}": xs_[k * axes + a][0] for k in range(nb) for a in range(axes)}
        drows = {f"X{k}_{a}": xs_[k * axes + a][1] for k in range(nb) for a in range(axes)}
        values["t"] = t
        return [r.dual(c, values, drows) for row in accelerations for c in row]

    def lift(c, d):
        return jac.mul(c, d[0]), r.combine([(c, d[1])])

    def add(a_, b_):
        return jac.add(a_[0], b_[0]), r.combine([(None, a_[1]), (None, b_[1])])

    dx1, dv1, _ = stepper(jac, [(env[n_], rows[n_]) for n_ in xs], [(env[n_], rows[n_]) for n_ in vs], env["t"],
                          jac.const(S.r_mul(hr, (1, 2))), jac.const(hr), lift, acc_duals, add)
    jac.outputs = r.outputs([d[1] for d in dx1 + dv1])
    observe = Program()
    oenv = {n_: observe.input(n_) for n_ in state}
    names, outs = [], []
    for k, body in enumerate(bodies):
        for key in ("x", "v"):
            for a in range(axes):
                names.append(f"{body}.{key}.{AXIS_NAMES[a]}")
                outs.append(oenv[f"{key}{k}_{a}"])
    observe.outputs = outs
    start = [c for pl, _ in starts for c in pl] + [c for _, ve in starts for c in ve] + [0.0]
    label = {"verlet": "Stormer-Verlet", "euler": "explicit Euler", "symplectic": "symplectic Euler"}
    listing = ["state  x_k (place), v_k (velocity), t; k over " + ", ".join(bodies),
               "a_k = -(1/m_k) dU/dx_k (a body with a mass); its given acceleration (a body without)",
               "Stormer-Verlet: v' = v + (h/2) a(x); x1 = x + h v'; v1 = v' + (h/2) a(x1)",
               "explicit Euler: x1 = x + h v; v1 = v + h a(x).  symplectic Euler: v1 = v + h a(x); x1 = x + h v1"]
    for body, acc, m_ in zip(bodies, accelerations, methods):
        listing.append(f"  a_{body} = (" + ", ".join(S.text(c) for c in acc) + f")  by {label[m_]}")
    method = "stormer-verlet" if set(methods) == {"verlet"} else "+".join(sorted(set(label[m] for m in methods)))
    return Emitted(name, method, h, state, init, step, observe, start, names, listing=listing,
                   compare=list(range(len(state) - 1)), jacobian=jac)
