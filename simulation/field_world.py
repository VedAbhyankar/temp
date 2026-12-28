"""A world of fields and bodies from one action: fields from their Lagrangian density on a grid, bodies with their
terms, and the terms that read a field at a body, stepped as one state.

The action is
    S = int dt [ sum_cells w L(f_i, D+ f_i, x_i, t)  +  sum_b 1/2 m_b |V_b|^2  +  sum_terms L_term(X, V, f(X_b), t) ],
the first sum the variational discretization of the density (physics/analytical/field_theory.py, rule 3), the
second the bodies' kinetic terms, the third the program's `potential` (as -U) and `interaction` rows, which may read a
field component at a body, f_a(X_b). The field at a body is the grid's values weighted by the quadratic B-spline
W(X_b - x_i) along each axis of the domain (`spline`): a deposit of three nodes an axis, continuous with its first
derivative. The derivative of S by a node value then holds the body's source, w-free:
dL_term/d f_a(X_b) W(X_b - x_i), and the derivative by X_b holds the force on the body,
dL_term/d f_a(X_b) sum_i f_(a,i) grad W(X_b - x_i): one weight, both ways (A10.33).

The state is one array: every component at every node, then every body's place. Its momenta are p = dS/d(velocity):
p = M v + b(q), M constant (checked: FT1). Three integrators, each variational in time, chosen by the action:

- `leapfrog` (Stormer-Verlet) when b = 0 and the forces hold no velocity: explicit, second order, symplectic.
- `midpoint` (the implicit midpoint rule) otherwise, with M nonsingular: q' = q + dt v(qm, pm), p' = p + dt F(qm, vm)
  at the midpoint, solved by fixed-point iteration to a relative change of 1e-13 (A10.34); symplectic, second order.
- `first order` for a density of first order in time (Schrodinger, Dirac) and no bodies: (w Omega) f_dot = F(f, 0),
  Omega = J - J^T, by the implicit midpoint rule, which keeps every quadratic invariant (the norm) to the
  iteration's tolerance.

The kernels are C: the cell's expressions written by simulation/numrel/emit.py's c_expr (the numerical-relativity
lane's writer, shared) and compiled by simulation/language/emit_targets.build_float_library.

Checks a world enforces (FieldWorldError, each naming its assumption):
- A10.33 a body stays more than 1.5 cells inside a fixed boundary (its spline must lie on the grid).
- A10.34 the midpoint iteration converges within 60 sweeps (else the step is too long for the stiffest mode).
- A10.35 the step is below the stability limit of the leapfrog, dt omega_max < 2, omega_max read by power iteration on
  the linearized forces at the start.
"""

import array
import ctypes
import math

from mathematics import kronrod
from mathematics import series
from mathematics import symbolic as S
from physics.analytical import field_theory as FT
from simulation.codegen import build_float_library
from simulation.numrel.emit import c_expr

TOLERANCE = 1e-13   # A10.34: the midpoint iteration's relative change
SWEEPS = 60


class FieldWorldError(ArithmeticError):
    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code = code


class Grid:
    """The domain: per axis its low and high ends and its cells; boundary "periodic" or "fixed" (the end nodes held
    at their start values)."""

    def __init__(self, lows, highs, cells, boundary="periodic", section=1.0):
        if boundary not in ("periodic", "fixed") or min(cells) < 2:  # A10.30: equal cells, two boundaries
            raise FieldWorldError("A10.30", f"a grid has at least two cells an axis and a boundary periodic or fixed, "
                                  f"not {cells} and {boundary!r}")
        self.axes = len(cells)
        self.lo, self.hi, self.cells = [float(v) for v in lows], [float(v) for v in highs], [int(c) for c in cells]
        self.boundary = boundary
        self.h = [(b - a) / n for a, b, n in zip(self.lo, self.hi, self.cells)]
        self.shape = [n if boundary == "periodic" else n + 1 for n in self.cells]
        self.count = 1
        for n in self.shape:
            self.count *= n
        self.strides = []
        s = 1
        for n in reversed(self.shape):
            self.strides.insert(0, s)
            s *= n
        self.weight = section   # the cell's volume times the section of a domain of fewer than three axes
        for h in self.h:
            self.weight *= h
        self.held = [False] * self.count
        if boundary == "fixed":
            for i in range(self.count):
                idx = self.index(i)
                self.held[i] = any(j == 0 or j == n - 1 for j, n in zip(idx, self.shape))

    def index(self, i):
        out = []
        for s in self.strides:
            out.append(i // s)
            i %= s
        return out

    def place(self, i):
        return [self.lo[k] + j * self.h[k] for k, j in enumerate(self.index(i))]

    def node(self, idx):
        i = 0
        for k, j in enumerate(idx):
            if self.boundary == "periodic":
                j %= self.shape[k]
            elif not 0 <= j < self.shape[k]:
                return None
            i += j * self.strides[k]
        return i


def spline(s):
    """The quadratic B-spline's three weights at the nodes m - 1, m, m + 1 and their derivatives by s, for s in node
    units, m the nearest node: W(-1) = (1/2 - d)^2 / 2, W(0) = 3/4 - d^2, W(1) = (1/2 + d)^2 / 2, d = s - m. The weights
    sum to 1 and their first moment is d, so a sample of a linear field is exact."""
    m = math.floor(s + 0.5)  # A10.33: the nearest node and the two beside it
    d = s - m
    return m, ((0.5 - d) ** 2 / 2, 0.75 - d * d, (0.5 + d) ** 2 / 2), (-(0.5 - d), -2 * d, 0.5 + d)


_KERNEL = r"""
#include <math.h>
#include <string.h>
static void cell(const double *s, double *o) {
%(body)s
}
/* the momenta and the forces dS_h/df at every node (rule 3 of field_theory.py) */
void forces(int d, const long *shape, const long *stride, int periodic, const double *h, const double *lo, double t,
            int nc, long N, const double *f, const double *v, double w, double *mom, double *force, double *lag) {
  double s[%(nin)d], o[%(nout)d]; long i, j; int a, k, edge; long idx[3];
  memset(force, 0, sizeof(double) * nc * N); *lag = 0.0;
  for (i = 0; i < N; i++) {
    long r = i; edge = 0;
    for (k = 0; k < d; k++) { idx[k] = r / stride[k]; r %%= stride[k]; if (!periodic && idx[k] == shape[k] - 1) edge = 1; }
    if (edge) { for (a = 0; a < nc; a++) mom[a * N + i] = 0.0; continue; }
    for (k = 0; k < d; k++) s[k] = lo[k] + idx[k] * h[k];
    s[d] = t;
    for (a = 0; a < nc; a++) { s[d + 1 + a] = f[a * N + i]; s[d + 1 + nc + a] = v[a * N + i]; }
    for (a = 0; a < nc; a++) for (k = 0; k < d; k++) {
      long nb = idx[k] + 1 == shape[k] ? i - (shape[k] - 1) * stride[k] : i + stride[k];
      s[d + 1 + 2 * nc + a * d + k] = (f[a * N + nb] - f[a * N + i]) / h[k];
    }
    cell(s, o);
    *lag += w * o[%(lagi)d];
    for (a = 0; a < nc; a++) { mom[a * N + i] = w * o[a]; force[a * N + i] += w * o[nc + a]; }
    for (a = 0; a < nc; a++) for (k = 0; k < d; k++) {
      long nb = idx[k] + 1 == shape[k] ? i - (shape[k] - 1) * stride[k] : i + stride[k];
      double q = w * o[2 * nc + a * d + k] / h[k];
      force[a * N + i] -= q; force[a * N + nb] += q;
    }
  }
}
/* the inverse matrices applied node by node: out = inv_i . in (nc x nc each), held nodes zero */
static void apply(int nc, long N, const double *inv, const char *held, const double *in, double *out) {
  long i; int a, c;
  for (i = 0; i < N; i++) for (a = 0; a < nc; a++) {
    double acc = 0.0;
    if (!held[i]) for (c = 0; c < nc; c++) acc += inv[(i * nc + a) * nc + c] * in[c * N + i];
    out[a * N + i] = acc;
  }
}
/* n leapfrog steps of a field alone: v += dt/2 a; f += dt v; a = M^-1 F(f); v += dt/2 a. acc holds a on entry and exit */
void leapfrog(int d, const long *shape, const long *stride, int periodic, const double *h, const double *lo, double t,
              int nc, long N, double *f, double *v, double w, const double *minv, const char *held, double dt, long n,
              double *acc, double *mom, double *force) {
  long s, j; double lag;
  for (s = 0; s < n; s++) {
    for (j = 0; j < nc * N; j++) { v[j] += 0.5 * dt * acc[j]; f[j] += dt * v[j]; }
    forces(d, shape, stride, periodic, h, lo, t + (s + 1) * dt, nc, N, f, v, w, mom, force, &lag);
    apply(nc, N, minv, held, force, acc);
    for (j = 0; j < nc * N; j++) v[j] += 0.5 * dt * acc[j];
  }
}
/* one implicit-midpoint step of a field of first order: f1 = f0 + dt (w Omega)^-1 F((f0 + f1)/2, 0), by fixed-point
   sweeps to a relative change tol; returns the sweeps used, or -1 */
int first_order(int d, const long *shape, const long *stride, int periodic, const double *h, const double *lo, double t,
                int nc, long N, double *f, double w, const double *oinv, const char *held, double dt, double tol,
                int sweeps, double *f0, double *mid, double *zero, double *rate, double *mom, double *force) {
  long j; int k; double lag;
  memcpy(f0, f, sizeof(double) * nc * N);
  memset(zero, 0, sizeof(double) * nc * N);
  for (k = 1; k <= sweeps; k++) {
    double change = 0.0, scale = 1e-300;
    for (j = 0; j < nc * N; j++) mid[j] = 0.5 * (f0[j] + f[j]);
    forces(d, shape, stride, periodic, h, lo, t + 0.5 * dt, nc, N, mid, zero, w, mom, force, &lag);
    apply(nc, N, oinv, held, force, rate);
    for (j = 0; j < nc * N; j++) {
      double nf = f0[j] + dt * rate[j];
      double dd = fabs(nf - f[j]);
      if (dd > change) change = dd;
      if (fabs(nf) > scale) scale = fabs(nf);
      f[j] = nf;
    }
    if (change <= tol * scale) return k;
  }
  return -1;
}
/* the field part of one midpoint sweep: fmid, pmid; b = p(fmid, 0); vm = M^-1 (pmid - b); force = F(fmid, vm) */
void mid_sweep(int d, const long *shape, const long *stride, int periodic, const double *h, const double *lo, double t,
               int nc, long N, const double *f0, const double *p0, const double *f1, const double *p1, double w,
               const double *minv, const char *held, double *fmid, double *zero, double *b, double *vm, double *force) {
  long j; double lag; double *pm = zero + nc * N;
  for (j = 0; j < nc * N; j++) { fmid[j] = 0.5 * (f0[j] + f1[j]); pm[j] = 0.5 * (p0[j] + p1[j]); zero[j] = 0.0; }
  forces(d, shape, stride, periodic, h, lo, t, nc, N, fmid, zero, w, b, force, &lag);
  for (j = 0; j < nc * N; j++) b[j] = pm[j] - b[j];
  apply(nc, N, minv, held, b, vm);
  forces(d, shape, stride, periodic, h, lo, t, nc, N, fmid, vm, w, b, force, &lag);
}
/* f1 = f0 + dt vm, p1 = p0 + dt force (held nodes kept); out[0], out[1]: the largest changes, out[2], out[3]: scales */
void mid_update(long n, double dt, const double *f0, const double *p0, const double *vm, const double *force,
                double *f1, double *p1, const char *held, long N, double *out) {
  long j; out[0] = out[1] = 0.0; out[2] = out[3] = 1e-300;
  for (j = 0; j < n; j++) {
    double nf = held[j %% N] ? f0[j] : f0[j] + dt * vm[j], np = p0[j] + dt * force[j];
    if (fabs(nf - f1[j]) > out[0]) out[0] = fabs(nf - f1[j]);
    if (fabs(np - p1[j]) > out[1]) out[1] = fabs(np - p1[j]);
    if (fabs(nf) > out[2]) out[2] = fabs(nf);
    if (fabs(np) > out[3]) out[3] = fabs(np);
    f1[j] = nf; p1[j] = np;
  }
}
"""


def _kernel(density):
    """The C of one density's cell (its momenta, sources, spatial momenta and L) and of the loop over the grid."""
    names = density.cell_inputs()
    index = {n: i for i, n in enumerate(names)}
    outs = density.cell_terms() + [density.L]
    name_of = lambda sym: f"s[{index[sym]}]"  # noqa: E731
    body = "\n".join(f"  o[{k}] = {c_expr(e, name_of)};" for k, e in enumerate(outs))
    text = _KERNEL % {"body": body, "nin": len(names), "nout": len(outs), "lagi": len(outs) - 1}
    lib = build_float_library(text, flags=("-O2", "-std=c99", "-shared", "-fPIC"))
    D, L, P = ctypes.c_double, ctypes.c_long, ctypes.POINTER
    lib.forces.argtypes = [ctypes.c_int, P(L), P(L), ctypes.c_int, P(D), P(D), D, ctypes.c_int, L, P(D), P(D), D,
                           P(D), P(D), P(D)]
    lib.forces.restype = None
    lib.leapfrog.argtypes = [ctypes.c_int, P(L), P(L), ctypes.c_int, P(D), P(D), D, ctypes.c_int, L, P(D), P(D), D,
                             P(D), ctypes.c_char_p, D, L, P(D), P(D), P(D)]
    lib.leapfrog.restype = None
    lib.first_order.argtypes = [ctypes.c_int, P(L), P(L), ctypes.c_int, P(D), P(D), D, ctypes.c_int, L, P(D), D,
                                P(D), ctypes.c_char_p, D, D, ctypes.c_int, P(D), P(D), P(D), P(D), P(D), P(D)]
    lib.first_order.restype = ctypes.c_int
    lib.mid_sweep.argtypes = [ctypes.c_int, P(L), P(L), ctypes.c_int, P(D), P(D), D, ctypes.c_int, L, P(D), P(D), P(D),
                              P(D), D, P(D), ctypes.c_char_p, P(D), P(D), P(D), P(D), P(D)]
    lib.mid_sweep.restype = None
    lib.mid_update.argtypes = [L, D, P(D), P(D), P(D), P(D), P(D), P(D), ctypes.c_char_p, L, P(D)]
    lib.mid_update.restype = None
    return lib


def _py(e):
    """A symbolic expression as a Python function of a dict of its symbols (c_expr's text is Python too: its
    functions are math's)."""
    syms = sorted(S.variables(e))
    code = c_expr(e, lambda n: f"_e[{n!r}]")
    return eval("lambda _e: " + code, {"pow": math.pow, "sqrt": math.sqrt, "sin": math.sin, "cos": math.cos,
                                       "exp": math.exp, "log": math.log, "_integral": kronrod.value, "_series": series.value}), syms


def _invert(m):
    """A small dense matrix's inverse by Gauss-Jordan with partial pivoting; None where it is singular."""
    n = len(m)
    a = [list(row) + [1.0 if i == j else 0.0 for j in range(n)] for i, row in enumerate(m)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(a[r][c]))
        if a[p][c] == 0.0:
            return None
        a[c], a[p] = a[p], a[c]
        piv = a[c][c]
        a[c] = [x / piv for x in a[c]]
        for r in range(n):
            if r != c and a[r][c] != 0.0:
                fac = a[r][c]
                a[r] = [x - fac * y for x, y in zip(a[r], a[c])]
    return [row[n:] for row in a]


class Body:
    def __init__(self, name, mass, place, velocity):
        self.name, self.mass = name, float(mass)
        self.place, self.velocity = [float(c) for c in place], [float(c) for c in velocity]


def place_symbol(body, i):
    return f"X_{body}_{i}"


def velocity_symbol(body, i):
    return f"V_{body}_{i}"


def sample_symbol(component, body):
    return f"S_{component}_{body}"


class FieldWorld:
    """One field (its components on one grid, its density) and the bodies, stepped as one state.

    density: a symbolic L in field_theory's symbols; components: their names; start/rate: per component a function of
    the node's place (list) giving the value and its rate at t = 0; bodies: Body list; terms: symbolic expressions of
    the bodies' symbols (X_b_i, V_b_i, S_comp_b, time), each a term added to the bodies' Lagrangian (a potential enters
    as -U); axes: the scene's axes, the domain's axes the first of them."""

    def __init__(self, grid, components, density, start, rate=None, bodies=(), terms=(), axes=None, name="field"):
        self.grid, self.components, self.name = grid, list(components), name
        self.theory = FT.Density(density, components, grid.axes, name)  # A10.32: the density's form checked
        # A10.31: any start, each component's value and rate at each node from the program's expressions
        self.bodies = list(bodies)
        self.axes = axes or grid.axes
        nc, N = len(components), grid.count
        self.nc, self.N = nc, N
        self.t = 0.0
        self.f = array.array("d", [0.0] * (nc * N))
        self.v = array.array("d", [0.0] * (nc * N))
        for a, comp in enumerate(components):
            for i in range(N):
                x = grid.place(i)
                self.f[a * N + i] = float(start[comp](x)) if comp in start else 0.0
                if rate and comp in rate:
                    self.v[a * N + i] = float(rate[comp](x))
        self.lib = _kernel(self.theory)
        self._shape = (ctypes.c_long * 3)(*(grid.shape + [1] * (3 - grid.axes)))
        self._stride = (ctypes.c_long * 3)(*(grid.strides + [0] * (3 - grid.axes)))
        self._h = (ctypes.c_double * 3)(*(grid.h + [1.0] * (3 - grid.axes)))
        self._lo = (ctypes.c_double * 3)(*(grid.lo + [0.0] * (3 - grid.axes)))
        self._mom = array.array("d", [0.0] * (nc * N))
        self._force = array.array("d", [0.0] * (nc * N))
        self._lag = ctypes.c_double(0.0)
        self._body_terms(terms)
        self._mass_matrix()
        self._choose()
        self.log = []

    # ---- the bodies' Lagrangian -----------------------------------------------------------------------------------
    def _body_terms(self, terms):
        parts = []
        for b in self.bodies:
            vs = [S.variable(velocity_symbol(b.name, i)) for i in range(self.axes)]
            parts.append(S.multiply(S.number(S.rational(1, 2)), S.number(b.mass), S.add(*[S.multiply(u, u) for u in vs])))
        parts.extend(terms)
        self.Lb = S.add(*parts)
        syms = S.variables(self.Lb)
        self.samples = sorted({(c, b.name) for c in self.components for b in self.bodies
                               if sample_symbol(c, b.name) in syms})
        self.bq = [place_symbol(b.name, i) for b in self.bodies for i in range(self.axes)]
        self.bv = [velocity_symbol(b.name, i) for b in self.bodies for i in range(self.axes)]
        self._Lb = _py(self.Lb)
        self._pb = [_py(S.derivative(self.Lb, u)) for u in self.bv]
        self._fb = [_py(S.derivative(self.Lb, q)) for q in self.bq]
        self._sb = {cb: _py(S.derivative(self.Lb, sample_symbol(*cb))) for cb in self.samples}
        hess = [[S.derivative(S.derivative(self.Lb, u), w) for w in self.bv] for u in self.bv]
        for row in hess:
            for e in row:
                if S.variables(e):
                    raise FT.FieldTheoryError("FT1", "the bodies' Lagrangian is not quadratic in their velocities with "
                                              "constant coefficients")
        self.Mb = [[S.evaluate(e, {}) for e in row] for row in hess]

    def _body_env(self, X, V):
        env = {"time": self.t}
        for k, q in enumerate(self.bq):
            env[q] = X[k]
        for k, u in enumerate(self.bv):
            env[u] = V[k]
        for (c, bn) in self.samples:
            env[sample_symbol(c, bn)] = self._sample(c, bn, X)[0]
        return env

    def _weights(self, bn, X):
        """[(node, weight, gradient)] of a body's spline on the grid (A10.33)."""
        g = self.grid
        bi = [b.name for b in self.bodies].index(bn)
        place = X[bi * self.axes: bi * self.axes + g.axes]
        per_axis = []
        for k in range(g.axes):
            s = (place[k] - g.lo[k]) / g.h[k]
            m, w, dw = spline(s)
            if g.boundary != "periodic" and not (1.5 < s < g.cells[k] - 1.5):
                raise FieldWorldError("A10.33", f"{bn} is {s:.3g} cells along axis {k}: a body stays more than 1.5 "
                                      "cells inside the fixed boundary, where its spline lies on the grid")
            per_axis.append([(m - 1 + j, w[j], dw[j] / g.h[k]) for j in range(3)])
        res = []
        combos = [[]]
        for k in range(g.axes):
            combos = [c + [e] for c in combos for e in per_axis[k]]
        for combo in combos:
            idx = [e[0] for e in combo]
            weight = 1.0
            for e in combo:
                weight *= e[1]
            grads = []
            for k in range(g.axes):
                gk = combo[k][2]
                for j in range(g.axes):
                    if j != k:
                        gk *= combo[j][1]
                grads.append(gk)
            res.append((g.node(idx), weight, grads))
        return res

    def _sample(self, comp, bn, X):
        a = self.components.index(comp)
        total, grad = 0.0, [0.0] * self.grid.axes
        for node, w, gr in self._weights(bn, X):
            val = self.f[a * self.N + node]
            total += w * val
            for k in range(self.grid.axes):
                grad[k] += gr[k] * val
        return total, grad

    # ---- the mass matrix and the integrator -----------------------------------------------------------------------
    def _mass_matrix(self):
        th, g = self.theory, self.grid
        self.Minv = []
        self.Oinv = []
        for i in range(self.N):
            x = g.place(i)
            env = {FT.COORDS[k]: x[k] for k in range(g.axes)}
            env[FT.TIME] = 0.0
            if th.order == "second":
                m = [[g.weight * S.evaluate(e, env) for e in row] for row in th.M]
                inv = _invert(m)
                if inv is None:
                    raise FT.FieldTheoryError("FT2", f"{self.name}: the kinetic matrix is singular at {x}")
                self.Minv.append(inv)
            else:
                m = [[g.weight * S.evaluate(e, env) for e in row] for row in th.omega]
                inv = _invert(m)
                if inv is None:
                    raise FT.FieldTheoryError("FT4", f"{self.name}: the symplectic form J - J^T is singular")
                self.Oinv.append(inv)
        nc = self.nc
        flat = [0.0] * (self.N * nc * nc)
        for i, inv in enumerate(self.Minv or self.Oinv):
            for a in range(nc):
                for c in range(nc):
                    flat[(i * nc + a) * nc + c] = inv[a][c]
        self._inv = array.array("d", flat)
        self._held = bytes(1 if x else 0 for x in g.held)
        self.Mbinv = _invert(self.Mb) if self.bodies else []
        if self.bodies and self.Mbinv is None:
            raise FT.FieldTheoryError("FT2", "the bodies' kinetic matrix is singular")
        self.X = array.array("d", [c for b in self.bodies for c in b.place[:self.axes]])
        self.V = array.array("d", [c for b in self.bodies for c in b.velocity[:self.axes]])

    def _choose(self):
        th = self.theory
        fields = set(self.components) | {FT.gradient(f, k) for f in self.components for k in range(self.grid.axes)}
        vels = {FT.velocity(f) for f in self.components}
        b_zero = all(not (S.variables(e) & fields) for e in th.momentum.values())
        forces_free = all(not (S.variables(e) & vels) for e in list(th.source.values())
                          + [x for fl in th.spatial.values() for x in fl])
        body_b = any(S.variables(S.derivative(self.Lb, u)) - set(self.bv) for u in self.bv)
        body_f = any(S.variables(S.derivative(self.Lb, q)) & set(self.bv) for q in self.bq) or \
            any(S.variables(S.derivative(self.Lb, sample_symbol(*cb))) & set(self.bv) for cb in self.samples)
        if th.order == "first":
            if self.bodies:
                raise FT.FieldTheoryError("FT4", f"{self.name}: a field of first order in time with bodies is not "
                                          "built; the solver steps such a field alone")
            self.method = "first order"
        elif b_zero and forces_free and not body_b and not body_f:
            self.method = "leapfrog"
        else:
            self.method = "midpoint"

    # ---- evaluations --------------------------------------------------------------------------------------------
    def _call(self, f, v, t):
        buf = lambda a: (ctypes.c_double * len(a)).from_buffer(a)  # noqa: E731
        self.lib.forces(self.grid.axes, self._shape, self._stride, 1 if self.grid.boundary == "periodic" else 0,
                        self._h, self._lo, t, self.nc, self.N, buf(f), buf(v), self.grid.weight, buf(self._mom),
                        buf(self._force), ctypes.byref(self._lag))

    def evaluate(self, f, v, X, V, t):
        """(field momenta, field forces, body momenta, body forces, L): the action's derivatives at a state."""
        saved = self.f
        self.f = f
        try:
            self._call(f, v, t)
            fm, ff = array.array("d", self._mom), array.array("d", self._force)
            lag = self._lag.value
            pb, fb = [], []
            if self.bodies:
                self.t, t0 = t, self.t
                env = self._body_env(X, V)
                self.t = t0
                pb = [fn(env) for fn, _ in self._pb]
                fb = [fn(env) for fn, _ in self._fb]
                lag += self._Lb[0](env)
                for (c, bn), (fn, _) in self._sb.items():
                    dl = fn(env)
                    if dl == 0.0:
                        continue
                    a = self.components.index(c)
                    bi = [b.name for b in self.bodies].index(bn)
                    for node, w, gr in self._weights(bn, X):
                        ff[a * self.N + node] += dl * w
                        val = f[a * self.N + node]
                        for k in range(self.grid.axes):
                            fb[bi * self.axes + k] += dl * gr[k] * val
        finally:
            self.f = saved
        return fm, ff, pb, fb, lag

    def _rates_of(self, fm, pb, b_f, b_b):
        """v = M^-1 (p - b) node by node, and for the bodies."""
        nc, N = self.nc, self.N
        v = array.array("d", [0.0] * (nc * N))
        for i in range(N):
            if self.grid.held[i]:
                continue
            inv = self.Minv[i]
            r = [fm[a * N + i] - b_f[a * N + i] for a in range(nc)]
            for a in range(nc):
                v[a * N + i] = sum(inv[a][c] * r[c] for c in range(nc))
        V = array.array("d", [sum(self.Mbinv[j][k] * (pb[k] - b_b[k]) for k in range(len(pb))) for j in range(len(pb))])
        return v, V

    # ---- the step ------------------------------------------------------------------------------------------------
    def step(self, dt):
        if self.method == "leapfrog" and not self.bodies:
            return self.run_steps(dt, 1)
        getattr(self, "_" + self.method.replace(" ", "_"))(dt)
        self.t += dt

    def _accel(self, ff, fb):
        nc, N = self.nc, self.N
        acc = array.array("d", [0.0] * (nc * N))
        for i in range(N):
            if self.grid.held[i]:
                continue
            inv = self.Minv[i]
            for a in range(nc):
                acc[a * N + i] = sum(inv[a][c] * ff[c * N + i] for c in range(nc))
        accb = [sum(self.Mbinv[j][k] * fb[k] for k in range(len(fb))) for j in range(len(fb))]
        return acc, accb

    def _buf(self, a):
        return (ctypes.c_double * len(a)).from_buffer(a)

    def _common(self, t):
        g = self.grid
        return (g.axes, self._shape, self._stride, 1 if g.boundary == "periodic" else 0, self._h, self._lo, t, self.nc,
                self.N)

    def run_steps(self, dt, n):
        """n steps of dt; a field alone is stepped in C."""
        if self.method == "leapfrog" and not self.bodies:
            if not hasattr(self, "_acc"):
                _fm, ff, _pb, fb, _l = self.evaluate(self.f, self.v, self.X, self.V, self.t)
                self._acc = self._accel(ff, fb)
            acc = self._acc[0]
            b = self._buf
            self.lib.leapfrog(*self._common(self.t), b(self.f), b(self.v), self.grid.weight, b(self._inv), self._held,
                              dt, n, b(acc), b(self._mom), b(self._force))
            self.t += n * dt
            return
        for _ in range(n):
            self.step(dt)

    def _leapfrog(self, dt):
        if not hasattr(self, "_acc"):
            _fm, ff, _pb, fb, _l = self.evaluate(self.f, self.v, self.X, self.V, self.t)
            self._acc = self._accel(ff, fb)
        acc, accb = self._acc
        h = 0.5 * dt
        f, v, X, V = self.f, self.v, self.X, self.V
        for j in range(len(f)):
            v[j] += h * acc[j]
            f[j] += dt * v[j]
        for j in range(len(X)):
            V[j] += h * accb[j]
            X[j] += dt * V[j]
        _fm, ff, _pb, fb, _l = self.evaluate(f, v, X, V, self.t + dt)
        self._acc = acc, accb = self._accel(ff, fb)
        for j in range(len(f)):
            v[j] += h * acc[j]
        for j in range(len(X)):
            V[j] += h * accb[j]

    def _midpoint(self, dt):
        """The implicit midpoint rule on (q, p), by fixed-point sweeps (A10.34); the field's part of each sweep in C,
        the bodies' in Python (their terms and their splines' deposits)."""
        size, nb = len(self.f), len(self.X)
        if not hasattr(self, "_mwork"):
            self._mwork = [array.array("d", [0.0] * size) for _ in range(5)] + [array.array("d", [0.0] * (2 * size))]
        fmid, bvec, vm, force, f1, zero = self._mwork
        b = self._buf
        fm, _ff, pb, _fb, _l = self.evaluate(self.f, self.v, self.X, self.V, self.t)
        f0, p0, P0, X0 = array.array("d", self.f), array.array("d", fm), list(pb), list(self.X)
        f1[:] = f0
        p1, X1, P1 = array.array("d", p0), list(X0), list(P0)
        out = (ctypes.c_double * 4)()
        tm = self.t + 0.5 * dt
        names = [x.name for x in self.bodies]
        for sweep in range(SWEEPS):
            self.lib.mid_sweep(*self._common(tm), b(f0), b(p0), b(f1), b(p1), self.grid.weight, b(self._inv),
                               self._held, b(fmid), b(zero), b(bvec), b(vm), b(force))
            nX, nP = X1, P1
            if nb:
                Xm = [(a + c) * 0.5 for a, c in zip(X0, X1)]
                Pm = [(a + c) * 0.5 for a, c in zip(P0, P1)]
                saved, self.f, t0 = self.f, fmid, self.t
                self.t = tm
                try:
                    env0 = self._body_env(Xm, [0.0] * nb)
                    bb = [fn(env0) for fn, _ in self._pb]
                    Vm = [sum(self.Mbinv[j][k] * (Pm[k] - bb[k]) for k in range(nb)) for j in range(nb)]
                    env = self._body_env(Xm, Vm)
                    fb = [fn(env) for fn, _ in self._fb]
                    for (comp, bn), (fn, _) in self._sb.items():
                        dl = fn(env)
                        a = self.components.index(comp)
                        bi = names.index(bn)
                        for node, w, gr in self._weights(bn, Xm):
                            force[a * self.N + node] += dl * w
                            val = fmid[a * self.N + node]
                            for k in range(self.grid.axes):
                                fb[bi * self.axes + k] += dl * gr[k] * val
                finally:
                    self.f, self.t = saved, t0
                nX = [a + dt * c for a, c in zip(X0, Vm)]
                nP = [a + dt * c for a, c in zip(P0, fb)]
            self.lib.mid_update(size, dt, b(f0), b(p0), b(vm), b(force), b(f1), b(p1), self._held, self.N, out)
            done = out[0] <= TOLERANCE * out[2] and out[1] <= TOLERANCE * out[3]
            for new, old in ((nX, X1), (nP, P1)):
                if new and max(abs(a - c) for a, c in zip(new, old)) > TOLERANCE * max(max(abs(a) for a in new), 1e-300):
                    done = False
            X1, P1 = nX, nP
            if done and sweep > 0:
                break
        else:
            raise FieldWorldError("A10.34", f"the midpoint iteration did not converge in {SWEEPS} sweeps at t = "
                                  f"{self.t:.6g}: the step is too long for the stiffest mode")
        self.f, self.X = array.array("d", f1), array.array("d", X1)
        zv, zV = array.array("d", [0.0] * size), [0.0] * nb
        bf, _x, bb, _y, _l = self.evaluate(self.f, zv, self.X, zV, self.t + dt)
        self.v, self.V = self._rates_of(p1, P1, bf, bb)

    def _first_order(self, dt):
        size = len(self.f)
        if not hasattr(self, "_work"):
            self._work = [array.array("d", [0.0] * size) for _ in range(4)]
        b = self._buf
        used = self.lib.first_order(*self._common(self.t), b(self.f), self.grid.weight, b(self._inv), self._held, dt,
                                    TOLERANCE, SWEEPS, *[b(w) for w in self._work], b(self._mom), b(self._force))
        if used < 0:
            raise FieldWorldError("A10.34", f"the midpoint iteration did not converge in {SWEEPS} sweeps at t = "
                                  f"{self.t:.6g}: the step is too long for the stiffest mode")
        self.sweeps = used

    # ---- readings ------------------------------------------------------------------------------------------------
    def energy(self):
        """E = sum p . v - L_h, the Noether charge of time translation of the discrete action (exact for a density
        and terms with no explicit t); for a field of first order, the Hamiltonian -L at zero velocity."""
        if self.theory.order == "first":
            _m, _f, _p, _b, lag = self.evaluate(self.f, array.array("d", [0.0] * len(self.f)), [], [], self.t)
            return -lag
        fm, _ff, pb, _fb, lag = self.evaluate(self.f, self.v, self.X, self.V, self.t)
        return sum(a * b for a, b in zip(fm, self.v)) + sum(a * b for a, b in zip(pb, self.V)) - lag

    def norm(self):
        """sum_i w sum_a f_a^2: the integral of |f|^2 over the domain (a wave function's total probability)."""
        return self.grid.weight * sum(x * x for x in self.f)

    def value(self, comp, place):
        """A component at a place, by the bodies' spline."""
        g = self.grid
        a = self.components.index(comp)
        per_axis = []
        for k in range(g.axes):
            m, w, _dw = spline((place[k] - g.lo[k]) / g.h[k])
            per_axis.append([(m - 1 + j, w[j]) for j in range(3)])
        combos = [[]]
        for k in range(g.axes):
            combos = [c + [e] for c in combos for e in per_axis[k]]
        total = 0.0
        for combo in combos:
            node = g.node([e[0] for e in combo])
            if node is None:
                continue
            weight = 1.0
            for e in combo:
                weight *= e[1]
            total += weight * self.f[a * self.N + node]
        return total

    def overlap(self, other):
        """sum_i w f_i . g_i over the components: <g|f> of two real states on one grid."""
        return self.grid.weight * sum(a * b for a, b in zip(self.f, other))

    def omega_max(self, iterations=40):
        """The largest frequency of the linearized forces at the state, by power iteration on M^-1 dF/dq (finite
        differences of the force along the iterate): the leapfrog is stable for dt omega_max < 2 (A10.35)."""
        if self.method != "leapfrog":
            return None
        f0 = array.array("d", self.f)
        _m, F0, _p, _b, _l = self.evaluate(f0, self.v, self.X, self.V, self.t)
        a0, _ = self._accel(F0, [0.0] * len(self.X))
        x = array.array("d", [math.sin(1.3 * j + 0.7) for j in range(len(f0))])
        lam = 0.0
        for _ in range(iterations):
            nrm = math.sqrt(sum(c * c for c in x)) or 1.0
            x = array.array("d", [c / nrm for c in x])
            scale = 1e-6 * (max(abs(c) for c in f0) or 1.0)
            fp = array.array("d", [a + scale * b for a, b in zip(f0, x)])
            _m, F1, _p, _b, _l = self.evaluate(fp, self.v, self.X, self.V, self.t)
            a1, _ = self._accel(F1, [0.0] * len(self.X))
            y = array.array("d", [-(p - q) / scale for p, q in zip(a1, a0)])
            lam = math.sqrt(sum(c * c for c in y))
            x = y
        return math.sqrt(abs(lam))

    def check_step(self, dt):
        w = self.omega_max()
        if w is not None and dt * w >= 2.0 / 1.05:  # 5 per cent for the power iteration's low estimate
            raise FieldWorldError("A10.35", f"the step {dt:.4g} s times the largest frequency {w:.4g} 1/s is "
                                  f"{dt * w:.3g}: the leapfrog is stable below 2")
        return w


# ---- the spectrum of a run -------------------------------------------------------------------------------------------


def _window(kind, k, n):
    """A window's weight at sample k of n: Hann, or Blackman-Harris (its side lobes 92 dB down)."""
    x = 2.0 * math.pi * k / (n - 1)
    if kind == "hann":
        return 0.5 - 0.5 * math.cos(x)
    return 0.35875 - 0.48829 * math.cos(x) + 0.14128 * math.cos(2 * x) - 0.01168 * math.cos(3 * x)


def _transform(samples, dt, omega, kind):
    n = len(samples)
    return abs(sum(_window(kind, k, n) * c * complex(math.cos(omega * k * dt), math.sin(omega * k * dt))
                   for k, c in enumerate(samples)))


def spectrum(samples, dt, floor=1e-3):
    """The angular frequencies of a run's autocorrelation C(t_k) = sum_n |c_n|^2 exp(-i omega_n t_k) (complex, a field
    of first order) or sum_n a_n cos(omega_n t_k) (real, a field of second order released from rest): the peaks of its
    windowed Fourier transform above `floor` of the largest, each found on a zero-padded FFT (Blackman-Harris window)
    and refined by golden-section search on the transform itself. Each peak is given with the gap between its places
    under the Blackman-Harris and the Hann windows, an estimate of its error from the leakage of its neighbours
    (A10.36). Returns [(omega, gap)], omega >= 0, sorted."""
    from mathematics.fft import fft_float

    n = len(samples)
    if n < 16:
        raise FieldWorldError("A10.36", "a spectrum needs at least 16 samples of the run")
    size = 1
    while size < 8 * n:
        size *= 2
    weighted = [_window("bh", k, n) * c for k, c in enumerate(samples)] + [0.0] * (size - n)
    # C(t) ~ exp(-i omega t): the transform sum C_k exp(+i omega t_k) peaks at omega; fft_float takes exp(-i...)
    spec = [abs(z) for z in fft_float([complex(c).conjugate() for c in weighted])]
    top = max(spec) or 1.0
    step = 2.0 * math.pi / (size * dt)
    real = all(abs(complex(c).imag) == 0.0 for c in samples)
    peaks = []
    half = size // 2
    for j in range(1, size - 1):
        if spec[j] > spec[j - 1] and spec[j] >= spec[j + 1] and spec[j] > floor * top:
            omega = j * step if j < half else (j - size) * step
            if real and omega < 0:
                continue
            peaks.append(omega)
    found = []
    for omega in peaks:
        places = []
        for kind in ("bh", "hann"):
            a, b = omega - step, omega + step
            for _ in range(60):
                c1, c2 = a + 0.381966 * (b - a), a + 0.618034 * (b - a)
                if _transform(samples, dt, c1, kind) > _transform(samples, dt, c2, kind):
                    b = c2
                else:
                    a = c1
            places.append(0.5 * (a + b))
        found.append((places[0], abs(places[0] - places[1])))
    return sorted(found)


# ---- the build of a world of the language (simulation/language/action.py, annex C) -----------------------------------


def _to_symbolic(tree, world, axes):
    """An expression tree of the action's rows as a symbolic expression (a scalar) or a list of them (a vector)."""
    if "c" in tree:
        v = world.constants[tree["c"]]
        if hasattr(v, "components"):
            return [S.number(float(c.value)) for c in v.components]
        return S.number(float(v.value))
    if "at" in tree:
        return S.variable(FT.COORDS[tree["at"]])
    if "plaquette" in tree:  # A10.44: a link field's plaquette trace (simulation/gauge_ensemble.py)
        return S.variable("plaquette_trace")
    if "field" in tree and "dd" in tree:  # A10.37: an equation's spatial derivative of any order
        from simulation.field_equation import derivative_symbol
        return S.variable(derivative_symbol(tree["field"], tree["dd"][:axes]))
    if "field" in tree:
        d = tree.get("d")
        name = tree["field"]
        return S.variable(name if d is None else FT.velocity(name) if d == "t" else FT.gradient(name, "xyz".index(d)))
    if "sample" in tree:
        return S.variable(sample_symbol(tree["sample"], tree["body"]))
    if "t" in tree:
        return S.variable(FT.TIME)
    if "place" in tree:
        name = tree["place"]
        anchor = next((a for a in world.anchors if a.name == name), None)
        if anchor is not None:
            comps = anchor.place.components if hasattr(anchor.place, "components") else (anchor.place,)
            return [S.number(float(c.value)) for c in comps]
        return [S.variable(place_symbol(name, i)) for i in range(axes)]
    if "vel" in tree:
        return [S.variable(velocity_symbol(tree["vel"], i)) for i in range(axes)]
    if "part" in tree:
        return _to_symbolic(tree["part"], world, axes)[tree["i"]]
    if "vec" in tree:
        return [_to_symbolic(x, world, axes) for x in tree["vec"]]
    if "neg" in tree:
        x = _to_symbolic(tree["neg"], world, axes)
        return [S.negate(c) for c in x] if isinstance(x, list) else S.negate(x)
    if "pow" in tree:
        return S.power(_to_symbolic(tree["pow"], world, axes), (tree["n"], tree.get("d", 1)))
    if "op" in tree:
        a, b = _to_symbolic(tree["a"], world, axes), _to_symbolic(tree["b"], world, axes)
        op = tree["op"]
        if op in "+-":
            f = S.add if op == "+" else S.subtract
            return [f(x, y) for x, y in zip(a, b)] if isinstance(a, list) else f(a, b)
        if op == "*":
            if isinstance(a, list):
                return [S.multiply(x, b) for x in a]
            if isinstance(b, list):
                return [S.multiply(a, y) for y in b]
            return S.multiply(a, b)
        if isinstance(a, list):
            return [S.divide(x, b) for x in a]
        return S.divide(a, b)
    if "call" in tree:
        fn, args = tree["call"], [_to_symbolic(x, world, axes) for x in tree["args"]]
        if fn == "dot":
            return S.add(*[S.multiply(x, y) for x, y in zip(*args)])
        if fn == "norm":
            return S.sqrt(S.add(*[S.multiply(x, x) for x in args[0]]))
        if fn == "distance":
            return S.sqrt(S.add(*[S.multiply(S.subtract(x, y), S.subtract(x, y)) for x, y in zip(*args)]))
        if fn in S.FUNCTIONS:
            return S.FUNCTIONS[fn](args[0])
    raise FieldWorldError("A10.32", f"the term {tree!r} is not built for a world of fields (a generalized coordinate, "
                          "a momentum or a function the field solver does not hold)")


def _f(v):
    return float(v.value)


def build(text):
    """A FieldWorld from a world of the language's rows (simulation/action_ir.py, encode)."""
    from simulation import action_ir

    world = action_ir.decode(text)
    axes = world.axes
    grids = [p for p in world.terms if p.kind == "grid"]
    fields = [p for p in world.terms if p.kind == "field"]
    if len(grids) != 1:
        raise FieldWorldError("A10.30", f"a world of fields has one grid, not {len(grids)}")
    g = grids[0].data
    lows = [_f(c) for c in g["low"].components]
    highs = [_f(c) for c in g["high"].components]
    section = _f(g["section"]) if "section" in g else 1.0
    grid = Grid(lows, highs, [g["cells"].n] * len(lows), g["boundary"].text, section)
    components = [p.label for p in fields]
    start, rate = {}, {}
    for p in fields:
        for key, out in (("start", start), ("rate", rate)):
            if key in p.data:
                e = _to_symbolic(p.data[key]["tree"], world, axes)
                out[p.label] = (lambda e: lambda x: S.evaluate(e, {FT.COORDS[k]: x[k] for k in range(len(x))}))(e)
    density = S.add(*[_to_symbolic(p.data["tree"]["tree"], world, axes) for p in world.terms if p.kind == "density"])
    terms = []
    for p in world.terms:
        if p.kind == "potential":
            terms.append(S.negate(_to_symbolic(p.data["tree"]["tree"], world, axes)))
        elif p.kind == "lagrangian":
            terms.append(_to_symbolic(p.data["tree"]["tree"], world, axes))
        elif p.kind not in ("grid", "field", "density"):
            raise FieldWorldError("A10.32", f"a world of fields does not hold the term {p.kind!r} yet ({p.label})")
    bodies = []
    for b in world.particles:
        if b.mass is None or b.held:
            raise FieldWorldError("A10.32", f"{b.name}: a body of a world of fields has a mass and no prescribed motion")
        place = b.place.components if hasattr(b.place, "components") else (b.place,)
        vel = b.velocity.components if hasattr(b.velocity, "components") else (b.velocity,)
        bodies.append(Body(b.name, _f(b.mass), [_f(c) for c in place], [_f(c) for c in vel]))
    return FieldWorld(grid, components, density, start, rate, bodies, terms, axes=axes, name="the world's density")


# ---- the world on a scene's clock --------------------------------------------------------------------------------------


class FieldTrace:
    """A body's samples in a world of fields, in the Scene's Trace interface (time, its radius, the columns x, v, a by
    axis and their radii): what simulation/language/answers.py reads. The radii are zero: the run's error is not
    enclosed, and the answers label every reading of a world of fields an estimate."""

    def __init__(self, world, index):
        self.world, self.index = world, index

    @property
    def time(self):
        return self.world.times

    @property
    def time_radius(self):
        return [0.0] * len(self.world.times)

    def column(self, role, axis):
        k = self.index * self.world.axes + axis
        if role == "x":
            return [row[0][k] for row in self.world.states]
        if role == "v":
            return [row[1][k] for row in self.world.states]
        times, vs = self.world.times, [row[1][k] for row in self.world.states]
        out = []
        for i in range(len(vs)):
            a, b = max(i - 1, 0), min(i + 1, len(vs) - 1)
            out.append((vs[b] - vs[a]) / (times[b] - times[a]) if b > a else 0.0)
        return out

    def radii(self, role, axis):
        return [0.0] * len(self.world.times)


class FieldBody:
    """A body of a world of fields as the language names it: its world and its index."""

    def __init__(self, world, name):
        self.world, self.name = world, name
        self.index = [b.name for b in world.bodies].index(name)
        self.field_trace = FieldTrace(world, self.index)

    def __repr__(self):
        return f"FieldBody({self.name!r})"


def _start_recording(world):
    world.times, world.states, world.correlation = [], [], []
    world.f0 = array.array("d", world.f)
    if world.theory.order == "first":
        nc, N = world.nc, world.N
        world.jhat = []
        for i in range(N):
            inv = world.Oinv[i]
            om = _invert(inv)
            top = max(abs(x) for row in om for x in row) or 1.0
            world.jhat.append([[x / top for x in row] for row in om])
    _record(world)


def _record(world):
    world.times.append(world.t)
    world.states.append((list(world.X), list(world.V)))
    w, f0, f = world.grid.weight, world.f0, world.f
    re = w * sum(a * b for a, b in zip(f0, f))
    if world.theory.order == "first":
        nc, N = world.nc, world.N
        im = 0.0
        for i in range(N):
            J = world.jhat[i]
            for a in range(nc):
                for b in range(nc):
                    if J[a][b]:
                        im += J[a][b] * f0[a * N + i] * f[b * N + i]
        world.correlation.append(complex(re, w * im))
    else:
        world.correlation.append(re)


def attach(world, step):
    """Ready a world for a scene whose step is `step` (s): the leapfrog's stability checked (A10.35), the record
    begun. A world with its own clock (simulation/field_equation.py's) readies itself."""
    if hasattr(world, "attach"):
        return world.attach(step)
    world.check_step(step)
    world.dt = step
    _start_recording(world)
    return world


def advance(world, t):
    """Step the world to the scene's time t, one step of the scene's size at a time, recording each."""
    if hasattr(world, "advance"):
        return world.advance(t)
    while world.t < t - 0.5 * world.dt:
        world.step(world.dt)
        _record(world)


def field_spectrum(world):
    """The run's spectrum (spectrum) of its autocorrelation, in 1/s."""
    return spectrum(world.correlation, world.dt)
