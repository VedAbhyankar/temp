"""Leaf straight-line interval SSA IR and metric-geodesic program builders.

Zero dependency on the `.scene` compiler (`action`, `pipeline`, `run`) or `Scene`, keeping
`simulation/mixins/spacetime_world.py` and `simulation/language/codegen/emit_scene.py` strictly acyclic.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field

from mathematics.analysis import symbolic as S

AXIS_NAMES = ("x", "y", "z", "w")
METHODS = ("stormer-verlet", "rk4", "boris")


class NotEmitted(Exception):
    """A world the emit stage does not hold yet: the reason names the part (the reference engine runs it)."""


def enclose(r):
    """(lo, hi) floats around exact rational r: exact floats stay points, others widen by one ulp each way."""
    p, q = r
    v = p / q
    if v.as_integer_ratio() == (p, q):
        return (v, v)
    return (math.nextafter(v, -math.inf), math.nextafter(v, math.inf))


class Program:
    """Straight-line interval SSA instruction sequence.

    Each instruction is (op, args...) producing one value indexed by position.
    `value()` lowers expressions of `mathematics.symbolic` with common subexpression sharing.
    """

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

    def unary(self, op, a):
        return self.emit(op, a)

    def binary(self, op, a, b):
        return self.emit(op, a, b)

    def solve_linear(self, n, matrix_indices, rhs_indices):
        """Emit a verified n x n interval linear solve M x = r and return the n output indices."""
        if len(matrix_indices) != n * n or len(rhs_indices) != n:
            raise ValueError(f"solve_linear({n}) expects {n * n} matrix and {n} rhs indices")
        handle = self.emit("lsolve", int(n), *matrix_indices, *rhs_indices)
        return [self.emit("lget", handle, k) for k in range(n)]

    def total(self, values):
        out = values[0]
        for v in values[1:]:
            out = self.add(out, v)
        return out

    def value(self, e, env):
        """The instruction computing symbolic expression e with variable bindings from env."""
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
            if coef[0] == 1 and coef[1] > 1:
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


def _dot(a, b):
    return S.add(*(S.multiply(x, y) for x, y in zip(a, b)))


def planet_potential(m, x, gm, radius):
    """U = G M m (r - R) / (r R) in cancellation-free form matching physics.analytical.potentials."""
    rise = S.add(_dot(x, x), S.multiply(S.number(2), radius, x[1]))
    r = S.sqrt(S.add(rise, S.power(radius, 2)))
    return S.divide(S.multiply(gm, m, rise), S.multiply(radius, r, S.add(r, radius)))


@dataclass
class Emitted:
    """A world's emitted step: the state's names, the programs, and what the run reads."""

    name: str
    method: str
    h: float
    state: list
    init: Program
    step: Program
    observe: Program
    start: list
    observables: list = field(default_factory=list)
    stop_steps: int = 0
    watches: list = field(default_factory=list)
    stop_watch: str = ""
    listing: list = field(default_factory=list)
    compare: list = field(default_factory=list)
    scene_bodies: list = field(default_factory=list)
    phases: list = field(default_factory=list)
    observed_compare: list = field(default_factory=list)
    jacobian: Program = None
    field: Program = None

    def __post_init__(self):
        if not self.phases:
            self.phases = [(0, self.step)]

    def blocks(self):
        """Coordinate groups decoupled by exact zeros in the step Jacobian (decision E9)."""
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
        return json.dumps(
            [
                self.method,
                self.h,
                self.state,
                self.init.code,
                self.step.code if self.step else None,
                self.observe.code,
                self.jacobian.code if self.jacobian else None,
                self.field.code if self.field else None,
                self.start,
            ]
            + [[k, p.code] for k, p in self.phases[1:]],
            sort_keys=True,
        )


def _renamed(metric):
    """Substitute metric parameters and rename coordinates to q0..q3."""
    bound = metric.bound(metric.parameters) if metric.parameters else metric
    return bound, {x: S.variable(f"q{i}") for i, x in enumerate(bound.coordinates)}


def _auxiliaries(program, bound, ren, env):
    """Emit each auxiliary metric expression once into env."""
    for name, (e, _) in bound.auxiliary.items():
        env[name] = program.value(S.substitute(e, ren), env)


def hamilton_program(metric):
    """Geodesic Hamiltonian rates (dx^mu/dlambda, dp_mu/dlambda) as one Program of inputs q0..q3, p0..p3."""
    bound, ren = _renamed(metric)
    mom = [f"p{i}" for i in range(4)]
    dx, dp = bound.hamilton_equations(mom)
    program = Program()
    env = {f"q{i}": program.input(f"q{i}") for i in range(4)}
    env.update({p: program.input(p) for p in mom})
    _auxiliaries(program, bound, ren, env)
    program.outputs = [program.value(S.substitute(e, ren), env) for e in dx + dp]
    return program


def metric_program(metric):
    """Metric components g_mu_nu (row-major, 16 outputs) as one Program of inputs q0..q3."""
    bound, ren = _renamed(metric)
    program = Program()
    env = {f"q{i}": program.input(f"q{i}") for i in range(4)}
    _auxiliaries(program, bound, ren, env)
    program.outputs = [program.value(S.substitute(bound.g[i][j], ren), env) for i in range(4) for j in range(4)]
    return program


def geodesic_rates_program(metric):
    """Geodesic rates (v, -Gamma v v) as one Program of inputs q0..q3, v0..v3."""
    bound, ren = _renamed(metric)
    vel = [f"v{i}" for i in range(4)]
    acc = [S.substitute(a, ren) for a in bound.geodesic_accelerations(vel)]
    program = Program()
    env = {f"q{i}": program.input(f"q{i}") for i in range(4)}
    env.update({v: program.input(v) for v in vel})
    _auxiliaries(program, bound, ren, env)
    program.outputs = [env[v] for v in vel] + [program.value(a, env) for a in acc]
    return program
