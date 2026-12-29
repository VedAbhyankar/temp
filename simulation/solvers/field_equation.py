"""A world of fields from their equations, where no action is written: the method of lines.

The `equation` row (simulation/language/lowering/action.py, annex C of the specification) writes a law as what it is, a field
equation of first or second order in time,
    f_t = E(f, D f, x, t)        or        f_tt = E(f, f_t, D f, x, t),
D f any spatial derivative of any component, f.x, f.x.x, f.x.y, f.x.x.x.x, on the `grid` and `field` rows' domain. A
diffusion, an advection, a reaction-diffusion system, a telegraph equation, a Cahn-Hilliard or Swift-Hohenberg law:
the solver holds none of them by name. It discretizes each derivative by its central difference of second order on
the grid (`central_weights`, Fornberg's algorithm, exact rational weights; a mixed derivative is the tensor product of
the axes' weights), which turns the field into one ordinary system of N nodes, and steps that system by an explicit
integrator of the `theory` row (classical RK4 where it names none, or forward Euler).

The step is checked against the integrator's stability (A10.38): the right side is linearized at the state, frozen
node by node, and its von Neumann symbol A(theta) = sum_k J_k exp(i theta . o_k) (a matrix over the components and
their rates) is formed on a mesh of wave numbers theta; every eigenvalue lambda must have
|R(1.02 dt lambda)| <= max(1, exp(Re(1.02 dt lambda))), R the integrator's amplification polynomial: the step damps
every mode the equation damps and amplifies no mode more than the equation does. The criterion is exact for a linear
equation with constant coefficients on a periodic grid, and the standard frozen-coefficient estimate otherwise; it is
checked at the start and every CHECK_EVERY steps.

A sum over a stencil's weights is zero for every derivative, so on a periodic grid the total sum_i w f_i of an
equation in the form f_t = (derivatives of f) is kept to rounding, as the continuum keeps it (A10.37).

The kernels are C: the right side written by simulation/numrel/emit.py's c_expr and compiled by
simulation/language/emit_targets.build_float_library, as simulation/field_world.py does for a density.
"""

import array
import cmath
import ctypes
import math
from fractions import Fraction

from mathematics.analysis import symbolic as S
from physics.analytical import field_theory as FT
from simulation.solvers.field_grid import (
    FieldWorldError,
    Grid,
    _f,
    _py,
    _to_symbolic,
    derivative_symbol,
)
from simulation.solvers.codegen import build_float_library
from simulation.numrel.emit import c_expr

AXES = "xyz"
CHECK_EVERY = 64  # A10.38: the stability check's interval, in steps
MARGIN = 1.02  # A10.38: the step is refused within 2 per cent of the stability limit
INTEGRATORS = ("rk4", "forward-euler", "implicit-midpoint", "backward-euler")  # A10.37: explicit and stiff implicit integrators


def value_symbol(f):
    return f


def rate_symbol(f):
    return FT.velocity(f)


def derivative_symbol(f, orders):
    """The symbol of the spatial derivative of f of the orders (n_x, n_y, n_z): d_x2_y1_f."""
    return "d_" + "_".join(f"{AXES[k]}{n}" for k, n in enumerate(orders) if n) + "_" + f


def central_weights(order):
    """The weights of the central difference of second order for the order-th derivative on the offsets -p..p,
    p = (order + 1) // 2, by Fornberg's algorithm (Math. Comp. 51 (1988) 699) in exact rationals: f.x (-1/2, 0, 1/2),
    f.x.x (1, -2, 1), f.x.x.x (-1/2, 1, 0, -1, 1/2), f.x.x.x.x (1, -4, 6, -4, 1), each over h^order."""
    p = (order + 1) // 2
    xs = [Fraction(j) for j in range(-p, p + 1)]
    n, m = len(xs), order
    c = [[Fraction(0)] * (m + 1) for _ in range(n)]
    c1, c4 = Fraction(1), xs[0]
    c[0][0] = Fraction(1)
    for i in range(1, n):
        mn, c2, c5, c4 = min(i, m), Fraction(1), c4, xs[i]
        for j in range(i):
            c3 = xs[i] - xs[j]
            c2 *= c3
            if j == i - 1:
                for k in range(mn, 0, -1):
                    c[i][k] = c1 * (k * c[i - 1][k - 1] - c5 * c[i - 1][k]) / c2
                c[i][0] = -c1 * c5 * c[i - 1][0] / c2
            for k in range(mn, 0, -1):
                c[j][k] = (c4 * c[j][k] - k * c[j][k - 1]) / c3
            c[j][0] = c4 * c[j][0] / c3
        c1 = c2
    return list(range(-p, p + 1)), [c[k][m] for k in range(n)]


def stencil(orders, h):
    """[(offset vector, weight)] of a derivative of the orders on spacings h: the tensor product of the axes'."""
    out = [((), 1.0)]
    for k, n in enumerate(orders):
        offs, ws = central_weights(n) if n else ([0], [Fraction(1)])
        out = [(o + (j,), w * float(c) / h[k] ** n) for o, w in out for j, c in zip(offs, ws) if c != 0]
    return out


def amplification(method, z):
    """R(z) of one step of y' = lambda y, z = dt lambda."""
    if method == "forward-euler":
        return 1 + z
    if method == "implicit-midpoint":
        den = 1 - 0.5 * z
        return (1 + 0.5 * z) / den if den != 0 else complex("inf")
    if method == "backward-euler":
        den = 1 - z
        return 1 / den if den != 0 else complex("inf")
    return 1 + z * (1 + z / 2 * (1 + z / 3 * (1 + z / 4)))


def eigenvalues(m):
    """The eigenvalues of a small complex matrix: the characteristic polynomial by Faddeev-LeVerrier, its roots by
    Durand-Kerner's iteration."""
    n = len(m)
    if n == 1:
        return [m[0][0]]
    if n == 2:
        tr, det = m[0][0] + m[1][1], m[0][0] * m[1][1] - m[0][1] * m[1][0]
        root = cmath.sqrt(tr * tr / 4 - det)
        return [tr / 2 + root, tr / 2 - root]
    coeffs = [1.0 + 0j]  # x^n + c1 x^(n-1) + ... + cn
    mk, prev = [[0j] * n for _ in range(n)], 1.0 + 0j
    for k in range(1, n + 1):
        am = [[sum(m[i][l] * mk[l][j] for l in range(n)) for j in range(n)] for i in range(n)]
        mk = [[am[i][j] + (prev if i == j else 0) for j in range(n)] for i in range(n)]
        am = [[sum(m[i][l] * mk[l][j] for l in range(n)) for j in range(n)] for i in range(n)]
        prev = -sum(am[i][i] for i in range(n)) / k
        coeffs.append(prev)
    scale = 1 + max(abs(c) for c in coeffs[1:])
    roots = [scale * cmath.exp(2j * math.pi * (k + 0.25) / n) for k in range(n)]
    for _ in range(500):
        new = []
        for i, r in enumerate(roots):
            p = 0j
            for c in coeffs:
                p = p * r + c
            den = 1 + 0j
            for j, s in enumerate(roots):
                if j != i:
                    den *= r - s
            new.append(r - p / den if den != 0 else r)
        if max(abs(a - b) for a, b in zip(new, roots)) <= 1e-14 * scale:
            return new
        roots = new
    return roots


_KERNEL = r"""
#include <math.h>
#include <stdlib.h>
#include <string.h>
static long N, K; static const long *NB; static const char *HELD; static const double *X;
void setup(long n, long k, const long *nb, const char *held, const double *x) { N = n; K = k; NB = nb; HELD = held; X = x; }
static void rhs(double t, const double *y, double *dy) {
  long i; double s[%(nin)d];
  for (i = 0; i < N; i++) {
    const long *nb = NB + i * K;
    if (HELD[i]) {
%(held)s
      continue;
    }
    s[0] = X[3 * i]; s[1] = X[3 * i + 1]; s[2] = X[3 * i + 2]; s[3] = t;
%(inputs)s
%(outputs)s
  }
}

static double vec_dot(long n, const double *a, const double *b) {
  double s = 0.0;
  for (long i = 0; i < n; i++) s += a[i] * b[i];
  return s;
}

static double vec_norm(long n, const double *a) {
  return sqrt(vec_dot(n, a, a));
}

/* Residual G(y1) = y1 - y0 - dt * rhs(t_mid, (1 - theta) * y0 + theta * y1) */
static void implicit_res(double t_eval, double dt, double theta, long size,
                         const double *y0, const double *y1, double *ym, double *fval, double *out) {
  for (long j = 0; j < size; j++) ym[j] = (1.0 - theta) * y0[j] + theta * y1[j];
  rhs(t_eval, ym, fval);
  for (long j = 0; j < size; j++) out[j] = y1[j] - y0[j] - dt * fval[j];
}

/* Matrix-free Jacobian-vector product J * v = (G(y1 + eps * v) - G(y1)) / eps */
static void jv_prod(double t_eval, double dt, double theta, long size,
                    const double *y0, const double *y1, const double *g0,
                    const double *v, double *ytmp, double *ym, double *fval, double *out) {
  double vn = vec_norm(size, v);
  if (vn == 0.0) { memset(out, 0, sizeof(double) * (size_t)size); return; }
  double yn = vec_norm(size, y1);
  double eps = 1e-7 * (1.0 + yn) / vn;
  for (long j = 0; j < size; j++) ytmp[j] = y1[j] + eps * v[j];
  implicit_res(t_eval, dt, theta, size, y0, ytmp, ym, fval, out);
  for (long j = 0; j < size; j++) out[j] = (out[j] - g0[j]) / eps;
}

/* Restarted matrix-free GMRES(m) solving J * dx = -g0 */
static int gmres_solve(double t_eval, double dt, double theta, long size,
                       const double *y0, const double *y1, const double *g0,
                       double *dx, double *ytmp, double *ym, double *fval, double *w) {
  const int m = 24;
  double *V = (double *)malloc(sizeof(double) * (size_t)(m + 1) * (size_t)size);
  double *H = (double *)calloc((size_t)(m + 1) * (size_t)m, sizeof(double));
  double *cs = (double *)calloc((size_t)m, sizeof(double));
  double *sn = (double *)calloc((size_t)m, sizeof(double));
  double *e1 = (double *)calloc((size_t)(m + 1), sizeof(double));
  double *sol = (double *)calloc((size_t)m, sizeof(double));
  if (!V || !H || !cs || !sn || !e1 || !sol) {
    free(V); free(H); free(cs); free(sn); free(e1); free(sol);
    return 1;
  }
  memset(dx, 0, sizeof(double) * (size_t)size);
  double gnorm = vec_norm(size, g0);
  double tol = 1e-11 * (gnorm + 1.0);
  int converged = 0;
  for (int restart = 0; restart < 6 && !converged; restart++) {
    if (restart == 0) {
      for (long i = 0; i < size; i++) w[i] = -g0[i];
    } else {
      jv_prod(t_eval, dt, theta, size, y0, y1, g0, dx, ytmp, ym, fval, w);
      for (long i = 0; i < size; i++) w[i] = -g0[i] - w[i];
    }
    double beta = vec_norm(size, w);
    if (beta <= tol) { converged = 1; break; }
    for (long i = 0; i < size; i++) V[i] = w[i] / beta;
    memset(e1, 0, sizeof(double) * (size_t)(m + 1));
    e1[0] = beta;
    int k_done = 0;
    for (int k = 0; k < m; k++) {
      jv_prod(t_eval, dt, theta, size, y0, y1, g0, V + (size_t)k * (size_t)size, ytmp, ym, fval, w);
      for (int j = 0; j <= k; j++) {
        double hij = vec_dot(size, w, V + (size_t)j * (size_t)size);
        H[j * m + k] = hij;
        const double *vj = V + (size_t)j * (size_t)size;
        for (long i = 0; i < size; i++) w[i] -= hij * vj[i];
      }
      double hnext = vec_norm(size, w);
      H[(k + 1) * m + k] = hnext;
      if (hnext > 1e-30) {
        double *vk1 = V + (size_t)(k + 1) * (size_t)size;
        for (long i = 0; i < size; i++) vk1[i] = w[i] / hnext;
      }
      for (int j = 0; j < k; j++) {
        double tmp = cs[j] * H[j * m + k] + sn[j] * H[(j + 1) * m + k];
        H[(j + 1) * m + k] = -sn[j] * H[j * m + k] + cs[j] * H[(j + 1) * m + k];
        H[j * m + k] = tmp;
      }
      double a = H[k * m + k], b = H[(k + 1) * m + k];
      double r = hypot(a, b);
      if (r == 0.0) { cs[k] = 1.0; sn[k] = 0.0; } else { cs[k] = a / r; sn[k] = b / r; }
      H[k * m + k] = cs[k] * a + sn[k] * b;
      H[(k + 1) * m + k] = 0.0;
      double e_next = -sn[k] * e1[k];
      e1[k] = cs[k] * e1[k];
      e1[k + 1] = e_next;
      k_done = k + 1;
      if (fabs(e_next) <= tol) { converged = 1; break; }
    }
    for (int i = k_done - 1; i >= 0; i--) {
      double ssum = e1[i];
      for (int j = i + 1; j < k_done; j++) ssum -= H[i * m + j] * sol[j];
      sol[i] = (fabs(H[i * m + i]) > 1e-30) ? (ssum / H[i * m + i]) : 0.0;
    }
    for (int j = 0; j < k_done; j++) {
      const double *vj = V + (size_t)j * (size_t)size;
      for (long i = 0; i < size; i++) dx[i] += sol[j] * vj[i];
    }
  }
  free(V); free(H); free(cs); free(sn); free(e1); free(sol);
  return 0;
}

/* n steps of dt: 0=RK4, 1=forward Euler, 2=implicit midpoint (Crank-Nicolson), 3=backward Euler */
long step(int method, long n, double dt, double t, long size, double *y, double *k1, double *k2, double *k3,
          double *k4, double *w) {
  long s, j;
  for (s = 0; s < n; s++) {
    double t0 = t + s * dt;
    if (method == 2 || method == 3) {
      double theta = (method == 2) ? 0.5 : 1.0;
      double t_eval = t0 + theta * dt;
      double *y0 = k1, *y1 = k2, *g0 = k3, *dx = k4;
      double *ytmp = (double *)malloc(sizeof(double) * (size_t)size);
      double *ym = (double *)malloc(sizeof(double) * (size_t)size);
      double *wbuf = (double *)malloc(sizeof(double) * (size_t)size);
      if (!ytmp || !ym || !wbuf) { free(ytmp); free(ym); free(wbuf); return s + 1; }
      memcpy(y0, y, sizeof(double) * (size_t)size);
      rhs(t0, y0, g0);
      for (j = 0; j < size; j++) y1[j] = y0[j] + dt * g0[j];
      int ok = 0;
      for (int it = 0; it < 20; it++) {
        implicit_res(t_eval, dt, theta, size, y0, y1, ym, w, g0);
        double res_norm = vec_norm(size, g0);
        double scale = 1.0 + vec_norm(size, y1);
        if (res_norm <= 1e-11 * scale) { ok = 1; break; }
        if (gmres_solve(t_eval, dt, theta, size, y0, y1, g0, dx, ytmp, ym, w, wbuf)) break;
        for (j = 0; j < size; j++) y1[j] += dx[j];
        if (vec_norm(size, dx) <= 1e-12 * scale) { ok = 1; break; }
      }
      if (!ok) { free(ytmp); free(ym); free(wbuf); return s + 1; }
      memcpy(y, y1, sizeof(double) * (size_t)size);
      free(ytmp); free(ym); free(wbuf);
    } else {
      rhs(t0, y, k1);
      if (method == 1) {
        for (j = 0; j < size; j++) y[j] += dt * k1[j];
      } else {
        for (j = 0; j < size; j++) w[j] = y[j] + 0.5 * dt * k1[j];
        rhs(t0 + 0.5 * dt, w, k2);
        for (j = 0; j < size; j++) w[j] = y[j] + 0.5 * dt * k2[j];
        rhs(t0 + 0.5 * dt, w, k3);
        for (j = 0; j < size; j++) w[j] = y[j] + dt * k3[j];
        rhs(t0 + dt, w, k4);
        for (j = 0; j < size; j++) y[j] += dt / 6.0 * (k1[j] + 2.0 * k2[j] + 2.0 * k3[j] + k4[j]);
      }
    }
    for (j = 0; j < size; j++) if (!isfinite(y[j])) return s + 1;
  }
  return 0;
}
"""


class FieldEquations:
    """The fields of one grid and their equations, stepped by the method of lines.

    equations: {component: (order in time, symbolic right side)}, the right side in the symbols value_symbol(f),
    rate_symbol(f) (of a component of second order), derivative_symbol(f, orders), FT.COORDS and FT.TIME; start, rate:
    per component a function of the node's place giving the value (and, for second order, its rate) at t = 0;
    units: per component the dimension (length, time, mass, temperature, current) of its value."""

    def __init__(self, grid, equations, start, rate=None, units=None, method="rk4", name="the world's equations"):
        self.grid, self.name, self.method = grid, name, method
        if method not in INTEGRATORS:  # A10.37: an explicit integrator of the method of lines
            raise FieldWorldError("A10.37", f"the method of lines steps an equation by {' or '.join(INTEGRATORS)}, "
                                  f"not {method!r}")
        self.components = list(equations)
        self.units = dict(units or {})
        self.bodies = []
        self.order = {f: equations[f][0] for f in self.components}
        self.rhs = {f: equations[f][1] for f in self.components}
        known = {FT.TIME, *FT.COORDS[:grid.axes]}
        self.derivs = {}  # symbol -> (component, orders)
        for f in self.components:
            if self.order[f] not in (1, 2):
                raise FieldWorldError("A10.37", f"the equation of {f} is of order {self.order[f]} in time, not 1 or 2")
            known.add(value_symbol(f))
            if self.order[f] == 2:
                known.add(rate_symbol(f))
        for f in self.components:
            for sym in S.variables(self.rhs[f]):
                if sym in known:
                    continue
                found = self._parse(sym)
                if found is None:
                    raise FieldWorldError("A10.37", f"the equation of {f} reads {sym}, which is no field, rate, "
                                          "derivative, place or t of this world (a rate is read in an equation of "
                                          "second order alone)")
                self.derivs[sym] = found
        self.reach = max([max(o) // 2 + max(o) % 2 for _c, o in self.derivs.values()] + [0])
        # the state's blocks: each component's values, then the rates of each component of second order
        self.blocks = [("value", f) for f in self.components] + [("rate", f) for f in self.components
                                                                  if self.order[f] == 2]
        N = self.N = grid.count
        self.size = len(self.blocks) * N
        self.held = [False] * N
        if grid.boundary == "fixed":  # A10.37: a node whose stencil reaches past the end is held at its start
            for i in range(N):
                idx = grid.index(i)
                self.held[i] = any(j < self.reach or j > n - 1 - self.reach for j, n in zip(idx, grid.shape))
        self.y = array.array("d", [0.0] * self.size)
        for b, (kind, f) in enumerate(self.blocks):
            source = start if kind == "value" else (rate or {})
            for i in range(N):
                if f in source:
                    self.y[b * N + i] = float(source[f](grid.place(i)))
        self.t = 0.0
        self.steps = 0
        self._build()
        self.start_totals = {f: self.total(f) for f in self.components}

    # ---- the stencils and the kernel ------------------------------------------------------------------------------
    def _parse(self, sym):
        if not sym.startswith("d_"):
            return None
        for f in self.components:
            if sym.endswith("_" + f):
                body = sym[2:-len(f) - 1]
                orders = [0, 0, 0]
                for part in body.split("_"):
                    if len(part) < 2 or part[0] not in AXES[:self.grid.axes] or not part[1:].isdigit():
                        return None
                    orders[AXES.index(part[0])] = int(part[1:])
                if derivative_symbol(f, orders) == sym:
                    return f, tuple(orders[:self.grid.axes])
        return None

    def _block(self, kind, f):
        return self.blocks.index((kind, f))

    def _build(self):
        g, N = self.grid, self.N
        self.stencils = {sym: stencil(orders, g.h) for sym, (_f, orders) in self.derivs.items()}
        offsets = sorted({o for st in self.stencils.values() for o, _w in st} | {(0,) * g.axes})
        self.offsets = offsets
        K = len(offsets)
        nb = array.array("l", [0] * (N * K))
        for i in range(N):
            idx = g.index(i)
            for k, o in enumerate(offsets):
                j = g.node([a + b for a, b in zip(idx, o)])
                nb[i * K + k] = i if j is None else j
        self._nb = nb
        self._heldb = bytes(1 if x else 0 for x in self.held)
        xs = array.array("d", [0.0] * (3 * N))
        for i in range(N):
            for k, c in enumerate(g.place(i)):
                xs[3 * i + k] = c
        self._x = xs
        names = list(FT.COORDS) + [FT.TIME]
        names += [value_symbol(f) for f in self.components]
        names += [rate_symbol(f) for f in self.components if self.order[f] == 2]
        names += sorted(self.derivs)
        self.inputs = names
        index = {n: i for i, n in enumerate(names)}
        lines = []
        for f in self.components:
            lines.append(f"    s[{index[value_symbol(f)]}] = y[{self._block('value', f)} * N + i];")
            if self.order[f] == 2:
                lines.append(f"    s[{index[rate_symbol(f)]}] = y[{self._block('rate', f)} * N + i];")
        for sym in sorted(self.derivs):
            f = self.derivs[sym][0]
            b = self._block("value", f)
            terms = " + ".join(f"({w!r}) * y[{b} * N + nb[{offsets.index(o)}]]" for o, w in self.stencils[sym])
            lines.append(f"    s[{index[sym]}] = {terms};")
        name_of = lambda sym: f"s[{index[sym]}]"  # noqa: E731
        outs, held = [], []
        for f in self.components:
            vb = self._block("value", f)
            if self.order[f] == 1:
                outs.append(f"    dy[{vb} * N + i] = {c_expr(self.rhs[f], name_of)};")
            else:
                rb = self._block("rate", f)
                outs.append(f"    dy[{vb} * N + i] = y[{rb} * N + i];")
                outs.append(f"    dy[{rb} * N + i] = {c_expr(self.rhs[f], name_of)};")
        for b in range(len(self.blocks)):
            held.append(f"      dy[{b} * N + i] = 0.0;")
        text = _KERNEL % {"nin": len(names), "inputs": "\n".join(lines), "outputs": "\n".join(outs),
                          "held": "\n".join(held)}
        lib = build_float_library(text)
        D, L, P = ctypes.c_double, ctypes.c_long, ctypes.POINTER
        lib.setup.argtypes = [L, L, P(L), ctypes.c_char_p, P(D)]
        lib.setup.restype = None
        lib.step.argtypes = [ctypes.c_int, L, D, D, L, P(D), P(D), P(D), P(D), P(D), P(D)]
        lib.step.restype = L
        self.lib = lib
        self._work = [array.array("d", [0.0] * self.size) for _ in range(5)]
        self._setup()
        self._partials = {f: {sym: _py(S.derivative(self.rhs[f], sym)) for sym in self.inputs[4:]
                              if sym in S.variables(self.rhs[f])} for f in self.components}

    def _buf(self, a):
        return (ctypes.c_double * len(a)).from_buffer(a)

    def _setup(self):
        self.lib.setup(self.N, len(self.offsets), (ctypes.c_long * len(self._nb)).from_buffer(self._nb), self._heldb,
                       self._buf(self._x))

    # ---- the step -------------------------------------------------------------------------------------------------
    def run_steps(self, dt, n):
        """n steps of dt; the stability checked first and every CHECK_EVERY steps (A10.38)."""
        done = 0
        while done < n:
            if self.steps % CHECK_EVERY == 0:
                self.check_step(dt)
            chunk = min(n - done, CHECK_EVERY - self.steps % CHECK_EVERY)
            self._setup()
            k1, k2, k3, k4, w = (self._buf(a) for a in self._work)
            method_code = {"rk4": 0, "forward-euler": 1, "implicit-midpoint": 2, "backward-euler": 3}[self.method]
            bad = self.lib.step(method_code, chunk, dt, self.t, self.size, self._buf(self.y),
                                k1, k2, k3, k4, w)
            if bad:
                raise FieldWorldError("A10.38", f"a value of {self.name} is not finite after the step at t = "
                                      f"{self.t + bad * dt:.6g} s: the step is past the equation's stability limit")
            done += chunk
            self.steps += chunk
            self.t += chunk * dt

    def step(self, dt):
        self.run_steps(dt, 1)

    # ---- the stability of the step (A10.38) -----------------------------------------------------------------------
    def values(self, f):
        b = self._block("value", f)
        return self.y[b * self.N:(b + 1) * self.N]

    def _env(self, i):
        g = self.grid
        env = {FT.TIME: self.t}
        for k, c in enumerate(g.place(i)):
            env[FT.COORDS[k]] = c
        idx = g.index(i)
        for f in self.components:
            env[value_symbol(f)] = self.y[self._block("value", f) * self.N + i]
            if self.order[f] == 2:
                env[rate_symbol(f)] = self.y[self._block("rate", f) * self.N + i]
        for sym, (f, _o) in self.derivs.items():
            b = self._block("value", f)
            total = 0.0
            for o, w in self.stencils[sym]:
                j = g.node([a + c for a, c in zip(idx, o)])
                total += w * self.y[b * self.N + (i if j is None else j)]
            env[sym] = total
        return env

    def linearization(self, i):
        """At node i, per component's equation, {input symbol: its partial derivative} (the frozen coefficients)."""
        env = self._env(i)
        return {f: {sym: fn(env) for sym, (fn, _s) in parts.items()} for f, parts in self._partials.items()}

    def symbol(self, coeffs, theta):
        """The von Neumann symbol, a matrix over the blocks, of frozen coefficients at the wave numbers theta."""
        m = len(self.blocks)
        out = [[0j] * m for _ in range(m)]
        phase = {}
        for sym, st in self.stencils.items():
            phase[sym] = sum(w * cmath.exp(1j * sum(t * o for t, o in zip(theta, off))) for off, w in st)
        for f in self.components:
            row = self._block("rate", f) if self.order[f] == 2 else self._block("value", f)
            if self.order[f] == 2:
                out[self._block("value", f)][row] += 1.0
            for sym, c in coeffs[f].items():
                if sym in self.derivs:
                    out[row][self._block("value", self.derivs[sym][0])] += c * phase[sym]
                elif sym.startswith("dt_") and sym[3:] in self.order:
                    out[row][self._block("rate", sym[3:])] += c
                elif sym in self.order:
                    out[row][self._block("value", sym)] += c
        return out

    def check_step(self, dt, nodes=48):
        """A10.38: every eigenvalue lambda of the frozen symbol at the chosen nodes and on a mesh of theta has
        |R(1.02 dt lambda)| <= max(1, exp(Re(1.02 dt lambda))). The nodes: the distinct linearizations, the `nodes`
        of them with the largest coefficients where there are more. Returns the largest dt |lambda| found."""
        seen = {}
        for i in range(self.N):
            if self.held[i]:
                continue
            co = self.linearization(i)
            key = tuple(round(c, 12 - int(math.floor(math.log10(abs(c)))) if c else 0)
                        for f in self.components for c in co[f].values())
            seen.setdefault(key, co)
        chosen = sorted(seen.values(), key=lambda co: -sum(abs(c) * self._size_of(s) for f in co
                                                           for s, c in co[f].items()))[:nodes]
        mesh = {1: 64, 2: 16, 3: 8}[self.grid.axes]
        thetas = [[]]
        for _ in range(self.grid.axes):
            thetas = [t + [2 * math.pi * j / mesh] for t in thetas for j in range(mesh)]
        largest = 0.0
        for co in chosen:
            for theta in thetas:
                for lam in eigenvalues(self.symbol(co, theta)):
                    z = MARGIN * dt * lam
                    largest = max(largest, abs(dt * lam))
                    bound = max(1.0, math.exp(min(z.real, 700.0)))
                    if abs(amplification(self.method, z)) > bound * (1 + 1e-9):
                        raise FieldWorldError("A10.38", f"the step {dt:.4g} s is past the stability limit of "
                                              f"{self.method} for {self.name}: the mode of wave numbers "
                                              f"{[round(t, 3) for t in theta]} per cell has dt lambda = "
                                              f"{dt * lam:.4g}, which the step amplifies more than the equation")
        self.largest = largest
        return largest

    def _size_of(self, sym):
        return sum(abs(w) for _o, w in self.stencils[sym]) if sym in self.stencils else 1.0

    # ---- readings ------------------------------------------------------------------------------------------------
    def weights(self):
        """The quadrature weight of each node: the cell's volume times the section, halved at a fixed end along each
        axis (the trapezoidal rule), zero at no node."""
        g = self.grid
        out = []
        for i in range(self.N):
            w = g.weight
            if g.boundary == "fixed":
                for j, n in zip(g.index(i), g.shape):
                    if j == 0 or j == n - 1:
                        w *= 0.5
            out.append(w)
        return out

    def total(self, f):
        """The integral of f over the domain and the section, sum_i w_i f_i (A10.37)."""
        return sum(w * v for w, v in zip(self.weights(), self.values(f)))

    def centre(self, f):
        """The place of f's mean, sum_i w_i x_i f_i / total, per axis of the domain."""
        tot = self.total(f)
        g, vals, ws = self.grid, self.values(f), self.weights()
        return [sum(w * g.place(i)[k] * vals[i] for i, w in enumerate(ws)) / tot for k in range(g.axes)]

    def width(self, f):
        """The standard deviation of f about its centre, per axis and averaged over the axes:
        sqrt(sum_i w_i |x_i - c|^2 f_i / (axes total))."""
        tot, c = self.total(f), self.centre(f)
        g, vals, ws = self.grid, self.values(f), self.weights()
        second = sum(w * sum((x - ck) ** 2 for x, ck in zip(g.place(i), c)) * vals[i] for i, w in enumerate(ws))
        return math.sqrt(second / (g.axes * tot))

    def peak(self, f):
        return max(self.values(f))

    def reading(self, f, member):
        """A field's reading at the stop as a Quantity (or a list of them), its unit the field's: total (the unit
        times m^3), centre and width (m), peak (the unit). None for a member this world does not give."""
        from mathematics.core.quantity import Dimension, METRE, Quantity

        d = self.units.get(f, (0, 0, 0, 0, 0))
        unit = Dimension(d[0], d[1], mass=d[2], temperature=d[3], current=d[4])
        if member == "total":
            return Quantity(self.total(f), Dimension(d[0] + 3, d[1], mass=d[2], temperature=d[3], current=d[4]))
        if member == "peak":
            return Quantity(self.peak(f), unit)
        if member == "width":
            return Quantity(self.width(f), METRE)
        if member == "centre":
            found = [Quantity(c, METRE) for c in self.centre(f)]
            return found[0] if len(found) == 1 else found
        return None

    # ---- the scene's clock ---------------------------------------------------------------------------------------
    def attach(self, step):
        """Ready the world for a scene whose step is `step` (s): the stability checked (A10.38)."""
        self.check_step(step)
        self.dt = step
        return self

    def advance(self, t):
        """Step to the scene's time t in steps of the scene's size."""
        n = 0
        while self.t + n * self.dt < t - 0.5 * self.dt:
            n += 1
        if n:
            self.run_steps(self.dt, n)


# ---- the build of a world of the language (simulation/language/lowering/action.py, annex C) -----------------------------------


def build(text):
    """A FieldEquations from a world of the language's rows whose fields have `equation` rows."""
    from simulation.solvers import action_ir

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
    start, rate, units = {}, {}, {}
    for p in fields:
        if "unit" in p.data:
            units[p.label] = tuple(int(v) for v in p.data["unit"].text.split(","))
        for key, out in (("start", start), ("rate", rate)):
            if key in p.data:
                e = _to_symbolic(p.data[key]["tree"], world, axes)
                out[p.label] = (lambda e: lambda x: S.evaluate(e, {FT.COORDS[k]: x[k] for k in range(len(x))}))(e)
    equations = {}
    for p in world.terms:
        if p.kind == "equation":
            f = p.data["field"].text
            if f in equations:
                raise FieldWorldError("A10.37", f"the field {f} has two equations")
            equations[f] = (p.data["order"].n, _to_symbolic(p.data["tree"]["tree"], world, axes))
        elif p.kind not in ("grid", "field"):
            raise FieldWorldError("A10.37", f"a world of field equations does not hold the term {p.kind!r} "
                                  f"({p.label}): a density, a body or a potential joins an action; an equation stands alone")
    missing = [p.label for p in fields if p.label not in equations]
    if missing:
        raise FieldWorldError("A10.37", f"the fields {', '.join(missing)} have no equation: each field of a world of "
                              "equations has one")
    if world.particles:
        raise FieldWorldError("A10.37", "a world of field equations holds no bodies yet")
    method = world.integrator or "rk4"
    return FieldEquations(grid, equations, start, rate, units, method=method)
