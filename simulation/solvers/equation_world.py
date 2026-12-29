"""A world of equations with no action (annex C of the language's specification, the `equation` row).

The world's variables split in three by the equations that fix them (A10.41):

- a differential variable has a rate equation, X.t = F (the independent variable the time) or X.Y = F (the independent
  variable Y, an equation of equilibrium such as hydrostatic balance);
- an algebraic variable has no rate: the algebraic equations LEFT = RIGHT and the least values of the rows
  `equation NAME least F` fix it at each value of the independent variable;
- the independent variable is t, or the one variable that stands only after a dot.

The differential variables are stepped by the Radau IIA rule (mathematics/analysis/odes.py), whose Jacobian is derived
symbolically. Where algebraic variables enter the rates, the step reads them through the implicit function:
dz/dy = -R_z^-1 R_y, R the algebraic residuals (an index-1 differential-algebraic system). A least value is solved as its
stationarity, grad F = 0, and its Hessian must be positive definite there (A10.43).

A system in t runs on the scene's clock (attach, advance): each step of the scene integrates it to the scene's time,
with steps of its own chosen by the error estimate (A10.41). An equilibrium system in another variable is solved once,
from the start of its independent variable to its `end` or the first zero of its `until` (A10.42).
"""

import math

from mathematics.analysis import odes
from mathematics.analysis import kronrod
from mathematics.analysis import symbolic as S
from mathematics.core.quantity import Dimension, Quantity
from simulation.solvers.field_grid import _py

TIME = "time"
BOUND = "x_"  # the prefix of an integral's bound variable: no variable's symbol (v_...) begins with it
RTOL = 1e-11  # A10.41: the relative error a step keeps in each component


class EquationWorldError(ValueError):
    """Refusal raised when an `EquationWorld` system violates a solver or well-posedness assumption (A10.41)."""

    def __init__(self, code, message):
        super().__init__(f"{message} ({code})")
        self.assumption_ids = (code,)


class _quadrature:
    """The relative tolerance of every integral evaluated inside the block (mathematics.kronrod.RTOL), restored after:
    a thousandth of the run's own (A10.45). An adaptive rule's value jumps, by up to its tolerance, where its panels
    change with the outer variables; at the run's own tolerance the step control sees those jumps as error and
    shrinks the step without end (a polytrope's luminosity stalled at xi = 0.0016 with steps of 1e-6)."""

    def __init__(self, rtol):
        self.rtol = rtol

    def __enter__(self):
        self.saved = kronrod.RTOL[0]
        kronrod.RTOL[0] = max(min(1e-3 * self.rtol, 1e-8), 1e-15)

    def __exit__(self, *exc):
        kronrod.RTOL[0] = self.saved
        return False


def _sym(name):
    return "v_" + name


class Variable:
    """One scalar unknown or swept coordinate of an `EquationWorld`: name, initial value, dimension, and stop bounds."""

    def __init__(self, name, start, dimension, until=None, end=None):
        self.name, self.start, self.dimension, self.until, self.end = name, start, dimension, until, end


class EquationWorld:
    """Variables, rate equations, algebraic equations and least values (A10.41 to A10.43)."""

    def __init__(self, variables, rates, algebraic, least, independent, name="the world's equations"):
        self.name = name
        self.vars = {v.name: v for v in variables}
        self.independent = independent  # TIME, or a variable's name
        self.diff = list(rates)
        self.alg = [n for n in self.vars if n not in rates and n != independent]
        free_least = []
        in_g = set()
        for g in algebraic:
            in_g |= {s[2:] for s in S.variables(g) if s.startswith("v_")}
        for F in least:
            for s in sorted(S.variables(F)):
                n = s[2:] if s.startswith("v_") else None
                if n in self.alg and n not in in_g and n not in free_least:
                    free_least.append(n)
        if len(algebraic) + len(free_least) != len(self.alg):
            raise EquationWorldError("A10.41", f"{len(self.alg)} variables have no rate ({', '.join(self.alg)}), and "
                                     f"{len(algebraic)} algebraic equations and {len(free_least)} variables of least "
                                     "values fix them: the counts differ")
        if not self.diff and independent == TIME and not self.alg:
            raise EquationWorldError("A10.41", "a world of equations with no unknown")
        self.least_vars = free_least
        residuals = list(algebraic)
        Fsum = S.add(*least) if least else None
        residuals += [S.derivative(Fsum, _sym(n)) for n in free_least]
        ind = TIME if independent == TIME else _sym(independent)
        self.ind_symbol = ind
        ys, zs = [_sym(n) for n in self.diff], [_sym(n) for n in self.alg]
        self._ys, self._zs = ys, zs
        # the algebraic equations that read neither the independent variable nor a rate equation's variable have one
        # solution for the whole run: it is solved once and kept
        self._alg_fixed = not any(S.variables(r) & (set(ys) | {ind}) for r in residuals)
        self._alg_solved = None
        self._rates = [_py(rates[n]) for n in self.diff]
        self._fy = [[_py(S.derivative(rates[n], y)) for y in ys] for n in self.diff]
        self._fz = [[_py(S.derivative(rates[n], z)) for z in zs] for n in self.diff]
        self._res = [_py(r) for r in residuals]
        self._rz = [[_py(S.derivative(r, z)) for z in zs] for r in residuals]
        self._ry = [[_py(S.derivative(r, y)) for y in ys] for r in residuals]
        self._least = _py(Fsum) if Fsum is not None else None
        li = [self.alg.index(n) for n in free_least]
        self._hess = [[_py(S.derivative(S.derivative(Fsum, _sym(a)), _sym(b))) for b in free_least]
                      for a in free_least] if free_least else []
        self._least_index = li
        self.z = [self.vars[n].start for n in self.alg]
        self.y = [self.vars[n].start for n in self.diff]
        self.s = 0.0 if independent == TIME else self.vars[independent].start
        self.error = [0.0] * len(self.diff)
        self.trace = []  # (s, y, z) at each kept step of the scene or of the equilibrium's run
        self.ended = None  # an equilibrium system's end: "end" or "until"
        self.solve_algebraic()

    # -- evaluation
    @staticmethod
    def _call(fn, env):
        return fn[0](env)

    def env(self, s, y, z):
        e = {self.ind_symbol: s}
        e.update(zip(self._ys, y))
        e.update(zip(self._zs, z))
        return e

    def algebraic(self, s, y, z0):
        """The algebraic variables at (s, y): Newton from z0 (A10.41); the least values' Hessian checked (A10.43)."""
        if not self._zs:
            return []
        if self._alg_solved is not None:
            return list(self._alg_solved)
        def g(z):
            e = self.env(s, y, z)
            return [self._call(r, e) for r in self._res]

        def jac(z):
            e = self.env(s, y, z)
            return [[self._call(c, e) for c in row] for row in self._rz]
        try:
            z = odes.newton(g, jac, z0)
        except odes.SolveError as error:
            raise EquationWorldError("A10.41", f"the algebraic variables {', '.join(self.alg)} at {s:.6g}: {error}")
        if self._hess:  # A10.43: positive-definite Hessian ensures a strict local minimum
            e = self.env(s, y, z)
            h = [[self._call(c, e) for c in row] for row in self._hess]
            if not odes.cholesky_ok(h):
                raise EquationWorldError("A10.43", f"the stationary point of the least value at {s:.6g} is no minimum: "
                                         "its Hessian is not positive definite")
        if self._alg_fixed:
            self._alg_solved = list(z)
        return z

    def solve_algebraic(self):
        self.z = self.algebraic(self.s, self.y, self.z)

    def rates(self, s, y):
        self._zcache = self.algebraic(s, y, self._zcache if getattr(self, "_zcache", None) else self.z)
        e = self.env(s, y, self._zcache)
        return [self._call(r, e) for r in self._rates]

    def jacobian(self, s, y):
        z = self.algebraic(s, y, getattr(self, "_zcache", None) or self.z)
        e = self.env(s, y, z)
        fy = [[self._call(c, e) for c in row] for row in self._fy]
        if not self._zs:
            return fy
        fz = [[self._call(c, e) for c in row] for row in self._fz]
        rz = [[self._call(c, e) for c in row] for row in self._rz]
        ry = [[self._call(c, e) for c in row] for row in self._ry]
        factors = odes.lu(rz)
        cols = [odes.lu_solve(factors, [-ry[i][j] for i in range(len(ry))]) for j in range(len(self._ys))]
        return [[fy[i][j] + sum(fz[i][k] * cols[j][k] for k in range(len(self._zs))) for j in range(len(self._ys))]
                for i in range(len(self._rates))]

    # -- stepping
    def _record(self, s, y):
        self.trace.append((s, list(y), list(self.algebraic(s, y, self.z))))

    def advance_to(self, s1):
        """Integrate the rate equations from the present value of the independent variable to s1 (A10.41)."""
        if self.diff and s1 != self.s:
            if not self.trace:
                self.trace.append((self.s, list(self.y), list(self.z)))
            atol = [1e-300 + 1e-14 * abs(v) for v in self.y]
            shadow = getattr(self, "_shadow", None) or list(self.y)
            s, y, err, _ = odes.integrate(
                self.rates, self.jacobian, self.s, self.y, s1, rtol=RTOL, atol=atol, record=self._record
            )
            # A10.41: a shadow run at a tolerance 100 times looser; the gap between the two is the global error's
            # estimate, with the steps' own estimates added
            with _quadrature(100.0 * RTOL):  # A10.45: the shadow's integrals 100 times looser too
                _, self._shadow, _, _ = odes.integrate(self.rates, self.jacobian, self.s, shadow, s1,
                                                       rtol=100.0 * RTOL, atol=[100.0 * a for a in atol])
            self.s, self.y = s, y
            self._local = [a + b for a, b in zip(getattr(self, "_local", [0.0] * len(y)), err)]
            self.error = [a + abs(p - q) for a, p, q in zip(self._local, y, self._shadow)]
        else:
            self.s = s1
        self.solve_algebraic()
        self.trace.append((self.s, list(self.y), list(self.z)))

    def solve_equilibrium(self):
        """An equilibrium system: from the independent variable's start to its end or the first zero of its until
        (A10.42)."""
        v = self.vars[self.independent]
        if v.end is None and v.until is None:
            raise EquationWorldError("A10.42", f"the independent variable {v.name} needs its `end` or its `until`")
        end = v.end if v.end is not None else (v.start + 1e30 * max(1.0, abs(v.start)))
        until = None
        if v.until is not None:
            fn = _py(v.until)

            def until(s, y):
                return self._call(fn, self.env(s, y, self.algebraic(s, y, self.z)))
        self.trace.append((self.s, list(self.y), list(self.z)))
        start, h0 = (self.s, list(self.y)), abs(end - self.s) / 1e3 if v.end is not None else max(abs(v.start), 1e-6) * 0.1
        runs = []
        for rtol in (RTOL, 100.0 * RTOL):  # A10.42: the run at the kept tolerance and at one 100 times looser
            atol = [1e-300 + 1e-3 * rtol * abs(x) for x in start[1]]
            rec = self._record if rtol == RTOL else None
            with _quadrature(rtol):  # A10.45: the integrals at the run's own tolerance, so the gap holds their error
                runs.append(odes.integrate(self.rates, self.jacobian, start[0], start[1], end, rtol=rtol, atol=atol,
                                           h=h0, until=until, record=rec))
        (s, y, err, gap), (s2, y2, _, _) = runs
        # the error estimate: the two runs' gap (the looser run's error, which bounds the kept run's where the error
        # falls with the tolerance), plus the steps' own estimates and the extrapolation to a surface (rule 5)
        self.s_error = gap + abs(s - s2)
        err = [e + abs(a - b) for e, a, b in zip(err, y, y2)]
        self.ended = "end" if s == end else "until"
        self.s, self.y, self.error = s, y, err
        self.solve_algebraic()
        self.trace.append((self.s, list(self.y), list(self.z)))

    # -- readings
    def value(self, name):
        """(value, error estimate) of a variable now: a differential variable with its integration's estimate, the
        independent variable at its end, an algebraic variable from its Newton solve."""
        if name == self.independent:
            return self.s, abs(self.s) * RTOL + getattr(self, "s_error", 0.0)
        if name in self.diff:
            i = self.diff.index(name)
            return self.y[i], self.error[i] + abs(self.y[i]) * 1e-15
        if name in self.alg:
            i = self.alg.index(name)
            return self.z[i], abs(self.z[i]) * 1e-12
        raise EquationWorldError("A10.41", f"{name} is no variable of this world")

    def quantity(self, name):
        value, err = self.value(name)
        return Quantity(value, self.vars[name].dimension, err)


# ---- the language's rows ---------------------------------------------------------------------------------------------


def _to_symbolic(tree, world):
    if "c" in tree:
        v = world.constants[tree["c"]]
        if hasattr(v, "components"):
            raise EquationWorldError("A10.41", "an equation holds scalars alone (got a vector)")
        return S.number(float(v.value))
    if "var" in tree:
        if tree.get("d") is not None:
            raise EquationWorldError("A10.41", f"{tree['var']}.{tree['d']} stands on the left of a rate equation alone")
        return S.variable(_sym(tree["var"]))
    if "t" in tree:
        return S.variable(TIME)
    if "bound" in tree:  # A10.45: the variable of an integral, inside its integrand alone
        return S.variable(BOUND + tree["bound"])
    if "integral" in tree:  # A10.45: an integral by adaptive Gauss-Kronrod, its integrand any term, an integral too
        return S.integral(_to_symbolic(tree["integral"], world), BOUND + tree["over"],
                          _to_symbolic(tree["low"], world), _to_symbolic(tree["high"], world))
    if "series" in tree:  # A10.46: a sum over whole numbers, to its upper limit or to convergence
        high = None if tree["high"] is None else _to_symbolic(tree["high"], world)
        return S.series(_to_symbolic(tree["series"], world), BOUND + tree["over"],
                        _to_symbolic(tree["low"], world), high)
    if "neg" in tree:
        return S.negate(_to_symbolic(tree["neg"], world))
    if "pow" in tree:
        return S.power(_to_symbolic(tree["pow"], world), (tree["n"], tree.get("d", 1)))
    if "op" in tree:
        a, b = _to_symbolic(tree["a"], world), _to_symbolic(tree["b"], world)
        return {"+": S.add, "-": S.subtract, "*": S.multiply, "/": S.divide}[tree["op"]](a, b)
    if "call" in tree:
        args = [_to_symbolic(x, world) for x in tree["args"]]
        if tree["call"] in S.FUNCTIONS and len(args) == 1:
            return S.FUNCTIONS[tree["call"]](args[0])
    raise EquationWorldError("A10.41", f"the term {tree!r} is not built for a world of equations")


def _dimension(qv):
    length, time, mass, temperature, current = qv.dimension
    return Dimension(length, time, mass=mass, temperature=temperature, current=current)


def build(text):
    """An EquationWorld from a world of the language's rows (simulation/action_ir.py, encode)."""
    from simulation.solvers import action_ir

    world = action_ir.decode(text)
    if world.particles:
        raise EquationWorldError("A10.41", "a world of equations holds no body yet: the variables and the bodies "
                                 "are not stepped as one state")
    variables, rates, algebraic, least = [], {}, [], []
    independent = None
    for p in world.terms:
        if p.kind == "variable":
            until = _to_symbolic(p.data["until"]["tree"], world) if "until" in p.data else None
            end = float(p.data["end"].value) if "end" in p.data else None
            variables.append(Variable(p.label, float(p.data["start"].value), _dimension(p.data["start"]), until, end))
    for p in world.terms:
        if p.kind != "equation":
            continue
        kind = p.data["kind"].text
        if kind == "least":
            least.append(_to_symbolic(p.data["f"]["tree"], world))
        elif kind == "rate":
            left = p.data["left"]["tree"]
            by = TIME if left["d"] == "t" else left["d"]
            if independent not in (None, by):
                raise EquationWorldError("A10.41", f"a world of equations has one independent variable, not {independent}"
                                         f" and {by}")
            independent = by
            if left["var"] in rates:
                raise EquationWorldError("A10.41", f"{left['var']} has two rate equations")
            rates[left["var"]] = _to_symbolic(p.data["right"]["tree"], world)
        else:
            algebraic.append(S.subtract(_to_symbolic(p.data["left"]["tree"], world),
                                        _to_symbolic(p.data["right"]["tree"], world)))
    other = [p for p in world.terms if p.kind not in ("variable", "equation")]
    if other:
        raise EquationWorldError("A10.41", f"a world of equations does not hold the term {other[0].kind!r} yet")
    if independent is None:  # A10.42: no rate equation; a variable with an `end` or an `until` is swept
        swept = [v.name for v in variables if v.end is not None or v.until is not None]
        if len(swept) > 1:
            raise EquationWorldError("A10.42", f"a world of equations sweeps one variable, not {', '.join(swept)}")
        independent = swept[0] if swept else None
    eq = EquationWorld(variables, rates, algebraic, least, independent or TIME)
    if eq.independent != TIME:
        eq.solve_equilibrium()
    return eq


# ---- the world on a scene's clock --------------------------------------------------------------------------------------


def attach(world, step):
    """Initialize the solution trace on an `EquationWorld` before attaching it to a scene clock."""
    if not world.trace:
        world.trace = [(world.s, list(world.y), list(world.z))]
    return world


def advance(world, t):
    """A system in t to the scene's time t (A10.41); an equilibrium system is already solved."""
    if world.independent == TIME and t > world.s:
        world.advance_to(t)
