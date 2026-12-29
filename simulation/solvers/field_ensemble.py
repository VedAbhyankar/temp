"""A Euclidean action on a lattice, implemented as what it is: a sampler of the weight exp(-S_E).

The `euclidean` row (simulation/language/lowering/action.py, annex C of the specification) writes S_E as a density over the
`grid` and `field` rows' domain, in 1/m^3: S_E = sum_cells w L_E(f, D+ f, x), w the cell's volume times the section,
the same discretization as a Lagrangian density's (simulation/field_world.py, forward differences). S_E is the action
in units of hbar of a Euclidean field theory, or the energy over k T of a classical field in equilibrium (a string, a
membrane, a magnet's order parameter): the ensemble is the same, the configurations weighted by exp(-S_E). No closed
form of any theory is held here.

The sampler is Metropolis's (Metropolis, Rosenbluth, Rosenbluth, Teller and Teller, J. Chem. Phys. 21 (1953) 1087):
a sweep visits each free node of each component in order, proposes f -> f + delta (2u - 1), u uniform on [0, 1), and
accepts with probability min(1, exp(-Delta S)), Delta S the change of the cells that hold the node (the node's own
cell and the cell behind it along each axis). The chain satisfies detailed balance with exp(-S_E) for any fixed delta
(A10.39). The random numbers are xoshiro256** seeded by splitmix64 from the program's seed, so a run is reproducible.

The run (A10.39): `thermalise` sweeps from the start, delta tuned every 100 of them toward an acceptance of one half,
then `sweeps` sweeps with delta fixed, each measured: S_E, the site mean of f and of f^2, and on a periodic grid the
two-point function G(r) = < f(x) f(x + r e_k) >, averaged over the sites and the axes, r = 0 .. cells / 2.

The estimates (A10.40): each mean with its statistical error sqrt(2 tau_int var / n), tau_int the integrated
autocorrelation time summed to Sokal's automatic window, the smallest W with W >= 6 tau_int(W) (Madras and Sokal,
J. Stat. Phys. 50 (1988) 109; Wolff, Comput. Phys. Commun. 156 (2004) 143). A window that does not close within the
run's half is refused: the run is too short for its own autocorrelation.

The kernels are C, the cell written by simulation/numrel/emit.py's c_expr and compiled by
simulation/language/emit_targets.build_float_library, as for a density.
"""

import array
import ctypes
import math

from mathematics.analysis import symbolic as S
from physics.analytical import field_theory as FT
from simulation.solvers.field_grid import FieldWorldError, Grid, _f, _to_symbolic
from simulation.solvers.codegen import build_float_library
from simulation.numrel.emit import c_expr

WINDOW = 6.0  # A10.40: Sokal's window, W >= 6 tau_int(W)
TUNE_EVERY = 100  # A10.39: the thermalisation's sweeps between two tunings of delta

_KERNEL = r"""
#include <math.h>
#include <stdint.h>
#include <string.h>
static long N, R; static int D, NC, PER; static const long *SHAPE, *STRIDE; static const double *H, *LO;
static double W; static const char *HELD;
static uint64_t S0, S1, S2, S3;
static void cell(const double *s, double *o) {
%(body)s
}
static uint64_t rotl(uint64_t x, int k) { return (x << k) | (x >> (64 - k)); }
static uint64_t next(void) {
  uint64_t r = rotl(S1 * 5, 7) * 9, t = S1 << 17;
  S2 ^= S0; S3 ^= S1; S1 ^= S2; S0 ^= S3; S2 ^= t; S3 = rotl(S3, 45);
  return r;
}
static double uniform(void) { return (double)(next() >> 11) * (1.0 / 9007199254740992.0); }
static uint64_t splitmix(uint64_t *x) {
  uint64_t z = (*x += 0x9e3779b97f4a7c15ULL);
  z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL; z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
  return z ^ (z >> 31);
}
void setup(long n, int d, int nc, int per, const long *shape, const long *stride, const double *h, const double *lo,
           double w, const char *held, long r) {
  N = n; D = d; NC = nc; PER = per; SHAPE = shape; STRIDE = stride; H = h; LO = lo; W = w; HELD = held; R = r;
}
/* the generator's state from a seed, by splitmix64 */
void seed_state(uint64_t seed, uint64_t *state) {
  int k; for (k = 0; k < 4; k++) state[k] = splitmix(&seed);
}
/* the action of cell c, zero for an edge cell of a fixed grid */
static double cell_at(long c, const double *f) {
  long idx[3], r = c, nb; int k, a; double s[%(nin)d], o[1];
  for (k = 0; k < D; k++) { idx[k] = r / STRIDE[k]; r %%= STRIDE[k]; if (!PER && idx[k] == SHAPE[k] - 1) return 0.0; }
  for (k = 0; k < 3; k++) s[k] = k < D ? LO[k] + idx[k] * H[k] : 0.0;
  for (a = 0; a < NC; a++) s[3 + a] = f[a * N + c];
  for (a = 0; a < NC; a++) for (k = 0; k < D; k++) {
    nb = idx[k] + 1 == SHAPE[k] ? c - (SHAPE[k] - 1) * STRIDE[k] : c + STRIDE[k];
    s[3 + NC + a * D + k] = (f[a * N + nb] - f[a * N + c]) / H[k];
  }
  cell(s, o);
  return W * o[0];
}
/* the action of the cells that hold node i: its own and the one behind it along each axis */
static double local(long i, const double *f) {
  long r = i, idx[3]; int k; double tot = cell_at(i, f);
  for (k = 0; k < D; k++) { idx[k] = r / STRIDE[k]; r %%= STRIDE[k]; }
  for (k = 0; k < D; k++) {
    if (idx[k] > 0) tot += cell_at(i - STRIDE[k], f);
    else if (PER) tot += cell_at(i + (SHAPE[k] - 1) * STRIDE[k], f);
  }
  return tot;
}
double action(const double *f) { long c; double s = 0.0; for (c = 0; c < N; c++) s += cell_at(c, f); return s; }
/* n Metropolis sweeps with step delta; where meas is set, each sweep's S, site means of f and f^2 (per component) and
   G(r), r = 0..R (per component), written to meas (1 + NC (2 + R + 1) doubles a sweep). Returns the acceptances. */
long sweeps(long n, double delta, double *f, double *meas, uint64_t *state) {
  long s, i, acc = 0, r; int a, k;
  long stride_m = 1 + NC * (3 + R);
  S0 = state[0]; S1 = state[1]; S2 = state[2]; S3 = state[3];
  for (s = 0; s < n; s++) {
    for (a = 0; a < NC; a++) for (i = 0; i < N; i++) {
      double old, s0, s1, dS;
      if (HELD[i]) continue;
      old = f[a * N + i];
      s0 = local(i, f);
      f[a * N + i] = old + delta * (2.0 * uniform() - 1.0);
      s1 = local(i, f);
      dS = s1 - s0;
      if (dS > 0.0 && uniform() >= exp(-dS)) f[a * N + i] = old; else acc++;
    }
    if (meas) {
      double *m = meas + s * stride_m;
      m[0] = action(f);
      for (a = 0; a < NC; a++) {
        double sum = 0.0, sq = 0.0; const double *fa = f + a * N;
        for (i = 0; i < N; i++) { sum += fa[i]; sq += fa[i] * fa[i]; }
        m[1 + a * (3 + R)] = sum / N; m[2 + a * (3 + R)] = sq / N;
        for (r = 0; r <= R; r++) m[3 + a * (3 + R) + r] = 0.0;
        if (PER) for (i = 0; i < N; i++) {
          long rr = i, idx[3];
          for (k = 0; k < D; k++) { idx[k] = rr / STRIDE[k]; rr %%= STRIDE[k]; }
          for (k = 0; k < D; k++) {
            long base = i - idx[k] * STRIDE[k], q = idx[k];
            for (r = 0; r <= R; r++, q++) {
              if (q >= SHAPE[k]) q -= SHAPE[k];
              m[3 + a * (3 + R) + r] += fa[i] * fa[base + q * STRIDE[k]];
            }
          }
        }
        for (r = 0; r <= R; r++) m[3 + a * (3 + R) + r] /= (double)(N * D);
      }
    }
  }
  state[0] = S0; state[1] = S1; state[2] = S2; state[3] = S3;
  return acc;
}
/* the integrated autocorrelation time of a series of n, summed to Sokal's window (the smallest W >= c tau(W));
   out[0] = tau, out[1] = W, out[2] = the variance; returns 0, or 1 where no window closes within n / 2 */
int tau_int(const double *x, long n, long stride, double c, double *out) {
  double m = 0.0, var = 0.0, tau = 0.5; long i, t;
  for (i = 0; i < n; i++) m += x[i * stride];
  m /= n;
  for (i = 0; i < n; i++) { double d = x[i * stride] - m; var += d * d; }
  var /= n; out[2] = var; out[0] = 0.5; out[1] = 0;
  if (var <= 0.0) return 0;
  for (t = 1; t < n / 2; t++) {
    double acc = 0.0;
    for (i = 0; i + t < n; i++) acc += (x[i * stride] - m) * (x[(i + t) * stride] - m);
    tau += acc / ((n - t) * var);
    if (t >= c * tau) { out[0] = tau; out[1] = t; return 0; }
  }
  out[0] = tau; out[1] = n / 2;
  return 1;
}
"""


class FieldEnsemble:
    """The fields of one grid sampled with the weight exp(-S_E), S_E = sum_cells w L_E.

    density: L_E, a symbolic expression in the components, their gradients (FT.gradient) and the place (FT.COORDS), in
    1/m^3; start: per component a function of the node's place, the chain's first configuration; units: per component
    its dimension (length, time, mass, temperature, current)."""

    def __init__(self, grid, components, density, start, sweeps, thermalise, seed=1, units=None,
                 name="the world's Euclidean action"):
        if sweeps < 100 or thermalise < 0:  # A10.39: a run of measured sweeps after its thermalisation
            raise FieldWorldError("A10.39", f"an ensemble measures at least 100 sweeps after a thermalisation of 0 or "
                                  f"more, not {sweeps} and {thermalise}")
        self.grid, self.components, self.name = grid, list(components), name
        self.bodies = []
        self.units = dict(units or {})
        self.n_sweeps, self.thermalise, self.seed = int(sweeps), int(thermalise), int(seed)
        rates = {FT.velocity(f) for f in components}
        allowed = set(components) | {FT.gradient(f, k) for f in components for k in range(grid.axes)} | \
            set(FT.COORDS[:grid.axes])
        found = S.variables(density)
        if found & rates or not found <= allowed:  # A10.39: a Euclidean density reads no rate and no time
            raise FieldWorldError("A10.39", f"a Euclidean density reads the fields, their gradients and the place "
                                  f"alone, not {sorted(found - allowed)}")
        self.density = density
        nc, N = len(components), grid.count
        self.nc, self.N = nc, N
        self.f = array.array("d", [0.0] * (nc * N))
        for a, comp in enumerate(components):
            for i in range(N):
                if comp in start:
                    self.f[a * N + i] = float(start[comp](grid.place(i)))
        self.R = min(grid.shape) // 2 if grid.boundary == "periodic" else 0
        self._build()
        self.done = False

    def _build(self):
        g = self.grid
        names = list(FT.COORDS) + list(self.components) + \
            [FT.gradient(f, k) for f in self.components for k in range(g.axes)]
        index = {n: i for i, n in enumerate(names)}
        body = f"  o[0] = {c_expr(self.density, lambda sym: f's[{index[sym]}]')};"
        self.lib = build_float_library(_KERNEL % {"body": body, "nin": len(names)})
        D, L, P = ctypes.c_double, ctypes.c_long, ctypes.POINTER
        self.lib.setup.argtypes = [L, ctypes.c_int, ctypes.c_int, ctypes.c_int, P(L), P(L), P(D), P(D), D,
                                   ctypes.c_char_p, L]
        self.lib.setup.restype = None
        self.lib.seed_state.argtypes = [ctypes.c_uint64, P(ctypes.c_uint64)]
        self.lib.seed_state.restype = None
        self.lib.sweeps.argtypes = [L, D, P(D), P(D), P(ctypes.c_uint64)]
        self.lib.sweeps.restype = L
        self.lib.action.argtypes = [P(D)]
        self.lib.action.restype = D
        self.lib.tau_int.argtypes = [P(D), L, L, D, P(D)]
        self.lib.tau_int.restype = ctypes.c_int
        self._shape = (ctypes.c_long * 3)(*(g.shape + [1] * (3 - g.axes)))
        self._stride = (ctypes.c_long * 3)(*(g.strides + [0] * (3 - g.axes)))
        self._h = (ctypes.c_double * 3)(*(g.h + [1.0] * (3 - g.axes)))
        self._lo = (ctypes.c_double * 3)(*(g.lo + [0.0] * (3 - g.axes)))
        self._held = bytes(1 if x else 0 for x in g.held)
        self._state = (ctypes.c_uint64 * 4)()
        self.lib.seed_state(ctypes.c_uint64(self.seed & (2 ** 64 - 1)), self._state)

    def _setup(self):
        """The kernel's geometry, set before each call: one library serves every ensemble of the same density."""
        g = self.grid
        self.lib.setup(self.N, g.axes, self.nc, 1 if g.boundary == "periodic" else 0, self._shape, self._stride,
                       self._h, self._lo, g.weight, self._held, self.R)

    def _buf(self, a):
        return (ctypes.c_double * len(a)).from_buffer(a)

    def action(self):
        self._setup()
        return self.lib.action(self._buf(self.f))

    def run(self):
        """The thermalisation, delta tuned toward an acceptance of one half, then the measured sweeps (A10.39)."""
        free = sum(1 for x in self.grid.held if not x) * self.nc
        delta = 1.0
        scale = max((abs(x) for x in self.f), default=0.0)
        if scale > 0.0:
            delta = scale
        else:  # a cold start of zeros: a step of the field's natural size, read from the action's curvature
            delta = self._natural_step()
        done = 0
        while done < self.thermalise:
            n = min(TUNE_EVERY, self.thermalise - done)
            self._setup()
            acc = self.lib.sweeps(n, delta, self._buf(self.f), None, self._state)
            rate = acc / (n * free)
            delta *= min(2.0, max(0.5, rate / 0.5))  # A10.39: toward an acceptance of one half, while thermalising
            done += n
        self.delta = delta
        width = 1 + self.nc * (3 + self.R)
        self.meas = array.array("d", [0.0] * (self.n_sweeps * width))
        self._setup()
        acc = self.lib.sweeps(self.n_sweeps, delta, self._buf(self.f), self._buf(self.meas), self._state)
        self.acceptance = acc / (self.n_sweeps * free)
        self.width = width
        self.done = True

    def _natural_step(self):
        """The step at which a single node's change raises S by about 1: from S's change for a trial of 1e-3 of the
        field's unit at the first free node, S quadratic near the start."""
        i = next(k for k, x in enumerate(self.grid.held) if not x)
        s0 = self.action()
        for trial in (1e-6, 1e-3, 1.0, 1e3, 1e6):
            self.f[i] += trial
            ds = abs(self.action() - s0)
            self.f[i] -= trial
            if ds > 1e-9:
                return trial / math.sqrt(ds)
        return 1.0

    # ---- the estimates (A10.40) ------------------------------------------------------------------------------------
    def series(self, k):
        return self.meas[k::self.width]

    def estimate(self, k):
        """(mean, error, tau_int, window) of measurement column k."""
        if not self.done:
            self.run()
        out = (ctypes.c_double * 3)()
        xs = self.meas
        ptr = ctypes.cast(ctypes.addressof((ctypes.c_double * len(xs)).from_buffer(xs)) + 8 * k,
                          ctypes.POINTER(ctypes.c_double))
        failed = self.lib.tau_int(ptr, self.n_sweeps, self.width, WINDOW, out)
        if failed:  # A10.40: the window closes within half the run
            raise FieldWorldError("A10.40", f"the autocorrelation window of {self.name} does not close within half of "
                                  f"its {self.n_sweeps} sweeps (tau_int {out[0]:.4g} so far): run more sweeps")
        n = self.n_sweeps
        mean = sum(xs[k + j * self.width] for j in range(n)) / n
        tau, window, var = out[0], out[1], out[2]
        return mean, math.sqrt(2.0 * tau * var / n), tau, window

    def column(self, member, comp=0, r=0):
        base = 1 + comp * (3 + self.R)
        return {"action": 0, "mean": base, "square": base + 1, "correlation": base + 2 + r}[member]

    def reading(self, f, member):
        """A field's reading of the ensemble, each a Quantity whose radius is its statistical error (one standard
        error): action (S_E, of no unit), mean (the field's unit), square (its square), correlation (a list over
        r = 0 .. cells / 2, the unit squared). None for a member an ensemble does not give."""
        from mathematics.core.quantity import Dimension, Quantity

        if member not in ("action", "mean", "square", "correlation"):
            return None
        a = self.components.index(f)
        d = self.units.get(f, (0, 0, 0, 0, 0))
        unit = Dimension(d[0], d[1], mass=d[2], temperature=d[3], current=d[4])
        if member == "action":
            mean, err, _t, _w = self.estimate(0)
            return Quantity(mean, Dimension(), err)
        if member == "mean":
            mean, err, _t, _w = self.estimate(self.column("mean", a))
            return Quantity(mean, unit, err)
        if member == "square":
            mean, err, _t, _w = self.estimate(self.column("square", a))
            return Quantity(mean, unit * unit, err)
        if not self.R:  # A10.39: the two-point function is measured on a periodic grid
            raise FieldWorldError("A10.39", "the two-point function of an ensemble is measured on a periodic grid")
        out = []
        for r in range(self.R + 1):
            mean, err, _t, _w = self.estimate(self.column("correlation", a, r))
            out.append(Quantity(mean, unit * unit, err))
        return out

    # ---- the scene's clock: an ensemble has none; it runs once, at the scene's first step --------------------------
    method = "metropolis"

    def attach(self, step):
        return self

    def advance(self, t):
        if not self.done:
            self.run()


# ---- the build of a world of the language (simulation/language/lowering/action.py, annex C) -----------------------------------


def build(text):
    """A FieldEnsemble from a world of the language's rows with a `euclidean` row."""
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
    start, units = {}, {}
    for p in fields:
        if "unit" in p.data:
            units[p.label] = tuple(int(v) for v in p.data["unit"].text.split(","))
        e = _to_symbolic(p.data["start"]["tree"], world, axes)
        start[p.label] = (lambda e: lambda x: S.evaluate(e, {FT.COORDS[k]: x[k] for k in range(len(x))}))(e)
    rows = [p for p in world.terms if p.kind == "euclidean"]
    others = [p for p in world.terms if p.kind not in ("grid", "field", "euclidean")]
    if others or world.particles:
        raise FieldWorldError("A10.39", f"a world of a Euclidean action holds its grid, its fields and its "
                              f"`euclidean` rows alone, not {', '.join(p.kind for p in others) or 'bodies'}")
    density = S.add(*[_to_symbolic(p.data["tree"]["tree"], world, axes) for p in rows])
    first = rows[0].data
    return FieldEnsemble(grid, [p.label for p in fields], density, start, first["sweeps"].n, first["thermalise"].n,
                         first["seed"].n, units)
