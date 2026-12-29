"""A field theory from its Lagrangian density: the Euler-Lagrange field equations by the functional derivative, and
their variational discretization on a grid.

A density L(f_a, d_mu f_a, x, t) of field components f_a (a = 1 .. n) on a domain of d axes gives the action
S = int dt int d^d x L. The symbols: a component's name `f`, its time derivative `dt_f`, its derivative along axis k
`dx_f`, `dy_f`, `dz_f` (the names of simulation/numrel and physics/relativity/general/numerical/action.py), the
coordinates `coord_x`, `coord_y`, `coord_z` and the time `time`. Every step below is a symbolic derivative of
mathematics.symbolic, exact.

1. The functional derivative. delta S / delta f_a = dL/df_a - D_t (dL/d(dt_f_a)) - sum_k D_k (dL/d(dk_f_a)), D_mu
   the total derivative by the chain rule through every symbol (`total_derivative`). Its zero is the Euler-Lagrange
   field equation (`Density.euler_lagrange`).
2. The kinetic form. pi_a = dL/d(dt_f_a). M_ab = d pi_a / d(dt_f_b) must hold no velocity: the density is at most
   quadratic in the velocities (refused otherwise, FT1, the code of numrel's FieldTheory). b_a = pi_a at zero
   velocity. With M nonsingular the field is of second order in time (Klein-Gordon, Maxwell in the temporal gauge);
   with M = 0 and b linear in the components it is of first order (Schrodinger, Dirac), and its symplectic form is
   J - J^T, J_ab = d b_a / d f_b, which must be constant and nonsingular (FT4). A component with neither is a
   constraint (the time part of a gauge potential, FT5): the density must be written in a gauge without it.
3. The discrete action (the variational discretization). On a grid of spacing h_k the cell at node i holds
   L(f_i, D+ f_i, x_i, t), D+_k f_i = (f_(i+e_k) - f_i) / h_k, and S_h = int dt sum_i w L_i, w = the cell's volume
   times the section of a domain of fewer than three axes. Its derivative by a node value is exact:
       dS_h / df_(a,j) = w [ (dL/df_a)_j - sum_k ((dL/d(dk_f_a))_j - (dL/d(dk_f_a))_(j-e_k)) / h_k ],
   the functional derivative of rule 1 with D_k replaced by the backward difference D-_k of the spatial momentum taken with D+:
   the summation-by-parts adjoint of D+ (`Density.cell_terms` gives the pieces). The scheme is thus variational in
   space; the integrators of simulation/field_world.py make it variational in time (Stormer-Verlet, the implicit
   midpoint), so a symmetry of S_h gives a conserved quantity of the run (Noether, discrete). For Maxwell's density
   in the temporal gauge, with A_k read at the edge midpoint along k, D+ builds curl A at the cell's faces: the
   scheme is Yee's (1966) staggered grid.

Derivation and checks: docs/notes/tier_notes/tier11c.md, "The density row".
"""

TIER = (10, "")  # the tier that introduced this module: the action of a continuous system (Goldstein, ch. 13)

from mathematics.analysis import symbolic as S

AXES = "xyz"
COORDS = ("coord_x", "coord_y", "coord_z")
TIME = "time"


class FieldTheoryError(ArithmeticError):
    """A density the solver does not take: its code (FT1 to FT6) and the reason."""

    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code = code


def velocity(f):
    """Canonical symbolic name `dt_<f>` for the time derivative d_t f of field component `f`."""
    return "dt_" + f


def gradient(f, k):
    """Canonical symbolic name `d<axis>_<f>` for the spatial derivative d_k f along axis `k` (0..2)."""
    return f"d{AXES[k]}_" + f


def derivative_symbol(name, mu):
    """The symbol of d_mu of a symbol (mu = 0 time, 1 .. 3 the axes), or a number expression for a coordinate.

    `f` -> `dt_f` or `dx_f`; `dx_f` -> `dd{x}{mu}_f` (the axes sorted, `tt` for two time derivatives: `ddtt_f`,
    `ddtx_f`); a coordinate -> 1 along its own axis, else 0; the time -> 1 along time."""
    ax = "t" if mu == 0 else AXES[mu - 1]
    if name == TIME:
        return S.number(1 if mu == 0 else 0)
    if name in COORDS:
        return S.number(1 if mu > 0 and COORDS.index(name) == mu - 1 else 0)
    if name.startswith("d") and len(name) > 2 and name[1] in "txyz" and name[2] == "_":
        order = "txyz"
        a, b = sorted(name[1] + ax, key=order.index)
        return S.variable(f"dd{a}{b}_" + name[3:])
    if name.startswith("dd"):
        raise FieldTheoryError("FT3", "a second derivative under a spatial momentum: the theory is not of first order")
    return S.variable(("dt_" if mu == 0 else f"d{ax}_") + name)


def total_derivative(e, mu, symbol=derivative_symbol):
    """D_mu e: the total derivative along mu by the chain rule through every symbol e holds. `symbol(name, mu)` gives
    the derivative of one symbol (an expression), or None for a symbol the caller writes through others; then the
    caller's `symbol` must not return None (numrel's metric symbols use this hook)."""
    parts = []
    for name in sorted(S.variables(e)):
        inner = symbol(name, mu)
        if inner == S.ZERO:
            continue
        parts.append(S.multiply(S.derivative(e, name), inner))
    return S.add(*parts)


def kinetic_form(L, components, name="the density"):
    """(dynamical, M, b): the components whose velocity L holds, M_ab = d^2 L / d(dt_f_a) d(dt_f_b) (an expression
    with no velocity: FT1 otherwise) and b_a = dL/d(dt_f_a) at zero velocity. Shared with numrel's FieldTheory
    (physics/relativity/general/numerical/action.py, the Lagrangian route), which calls it on alpha sqrt(gamma) L."""
    here = S.variables(L)  # A10.32: at most quadratic in the rates
    dynamical = [f for f in components if velocity(f) in here]
    vel = [velocity(f) for f in dynamical]
    pis = [S.derivative(L, u) for u in vel]
    M = [[S.derivative(pis[a], vel[b]) for b in range(len(vel))] for a in range(len(vel))]
    for row in M:
        for e in row:
            if any(u in S.variables(e) for u in vel):
                raise FieldTheoryError("FT1", f"{name}: the Lagrangian is not quadratic in the velocities")
    zero = {u: S.number(0) for u in vel}
    b = [S.substitute(p, zero) for p in pis]
    return dynamical, M, b


def euler_lagrange(L, f, axes, symbol=derivative_symbol, with_time=True):
    """delta S / delta f: dL/df - D_t dL/d(dt_f) - sum_k D_k dL/d(dk_f), over `axes` spatial axes (rule 1)."""
    parts = [S.derivative(L, f)]
    if with_time:
        parts.append(S.negate(total_derivative(S.derivative(L, velocity(f)), 0, symbol)))
    for k in range(axes):
        parts.append(S.negate(total_derivative(S.derivative(L, gradient(f, k)), k + 1, symbol)))
    return S.add(*parts)


class Density:
    """A density of the components `components` on `axes` axes, read by rules 1 and 2.

    order: "second" (M nonsingular on every component), "first" (M = 0 and constant J - J^T nonsingular).
    euler_lagrange: {f: delta S / delta f}; momentum: {f: dL/d(dt_f)}; source: {f: dL/df}; spatial: {f: [dL/d(dk_f)]}.
    """

    def __init__(self, L, components, axes, name="the density"):
        self.L, self.components, self.axes, self.name = L, list(components), axes, name  # A10.32
        allowed = set(self.components) | {velocity(f) for f in self.components} | {TIME} | set(COORDS[:axes]) \
            | {gradient(f, k) for f in self.components for k in range(axes)}
        stray = sorted(n for n in S.variables(L) if n not in allowed and not n.startswith("@"))
        if stray:
            raise FieldTheoryError("FT6", f"{name} holds {', '.join(stray)}, no symbol of its fields on {axes} axes")
        dynamical, M, b = kinetic_form(L, self.components, name)
        idle = [f for f in self.components if f not in dynamical]
        if idle:
            raise FieldTheoryError("FT5", f"{name}: {', '.join(idle)} has no time derivative, so its field equation "
                                   "is a constraint; write the density in a gauge where that component is absent "
                                   "(the temporal gauge A_t = 0 for a gauge potential)")
        self.M, self.b = M, b
        n = len(self.components)
        fields = set(self.components) | {gradient(f, k) for f in self.components for k in range(axes)}
        for row in M:
            for e in row:
                if S.variables(e) & fields:
                    raise FieldTheoryError("FT1", f"{name}: the kinetic matrix depends on the fields")
        if all(e == S.ZERO for row in M for e in row):
            self.order = "first"
            J = [[S.derivative(b[a], self.components[c]) for c in range(n)] for a in range(n)]
            self.omega = [[S.subtract(J[a][c], J[c][a]) for c in range(n)] for a in range(n)]
            for a in range(n):
                if any(S.variables(S.subtract(b[a], S.add(*[S.multiply(J[a][c], S.variable(self.components[c]))
                                                            for c in range(n)]))) & fields):
                    raise FieldTheoryError("FT4", f"{name}: the term in the velocities is not linear in the fields")
                for c in range(n):
                    if S.variables(self.omega[a][c]) & fields:
                        raise FieldTheoryError("FT4", f"{name}: the symplectic form J - J^T depends on the fields")
        elif any(all(e == S.ZERO for e in row) for row in M):
            raise FieldTheoryError("FT4", f"{name}: some components are of first order in time and some of second; "
                                   "the solver takes one order for a density")
        else:
            self.order = "second"
            self.omega = None
        self.momentum = {f: S.derivative(L, velocity(f)) for f in self.components}
        self.source = {f: S.derivative(L, f) for f in self.components}
        self.spatial = {f: [S.derivative(L, gradient(f, k)) for k in range(axes)] for f in self.components}
        self.euler_lagrange = {f: euler_lagrange(L, f, axes) for f in self.components}

    def cell_terms(self):
        """The expressions a grid evaluates at each cell, in order: the momenta dL/d(dt_f), the sources dL/df, then
        the spatial momenta dL/d(dk_f) for each component and axis (rule 3)."""
        out = [self.momentum[f] for f in self.components] + [self.source[f] for f in self.components]
        for f in self.components:
            out.extend(self.spatial[f])
        return out

    def cell_inputs(self):
        """The symbols a cell reads, in the order cell_terms' code takes them."""
        names = list(COORDS[:self.axes]) + [TIME] + list(self.components)
        names += [velocity(f) for f in self.components]
        names += [gradient(f, k) for f in self.components for k in range(self.axes)]
        return names

    def equations_text(self):
        """Each Euler-Lagrange equation written out, `delta S / delta f = ... = 0`."""
        return {f: S.text(e) + " = 0" for f, e in self.euler_lagrange.items()}
