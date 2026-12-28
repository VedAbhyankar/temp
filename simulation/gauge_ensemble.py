"""A lattice gauge action, sampled: the `euclidean` row over a `gauge` field (annex C.6 of the specification).

A gauge field on a lattice lives on its links: one group element U_mu(x) for each site x and axis mu (Wilson, Phys.
Rev. D 10 (1974) 2445). The plaquette of a site and a plane mu < nu is the product around the square,
U_p = U_mu(x) U_nu(x + mu) U_mu(x + nu)^-1 U_nu(x)^-1, and a gauge-invariant action is a sum over the plaquettes of a
function of P = Re tr U_p / n, the plaquette's normalized trace. The program writes that function as the Euclidean
density of the row, in 1/m^3, reading `NAME.plaquette` for P; each plaquette carries the weight w of a cell (its
volume times the section), as a site field's cell does (simulation/field_ensemble.py). Wilson's action is
beta (1 - P) per plaquette.

The groups (A10.44):

- u1: U = exp(i theta), P = cos(theta_p), theta_p the sum of the four angles around the square with their signs;
- zN (z2, z3, ...): the angles theta = 2 pi k / N alone;
- su2: U a unit quaternion (a0, a), P = a0 of the product, half the trace.

The samplers (A10.44): a sweep visits each link in order. For u1 and su2 it is Metropolis's: it proposes U -> R U, R
near the identity (an angle step delta (2u - 1) for u1, a rotation by an angle up to delta about a random axis for
su2); the proposal is symmetric, so the chain keeps detailed balance with exp(-S_E). Delta is tuned toward an
acceptance of one half during the thermalisation and fixed while measuring. For zN it is the heat-bath: the link takes
each of the N values with probability exp(-S_k) / sum_j exp(-S_j), S_k the action of its plaquettes. A Metropolis flip
of z2 is deterministic, and a fixed sweep order then keeps the chain in one class. The random numbers are a
xoshiro256** generator seeded by splitmix64, compiled to C99 via `simulation.codegen.build_float_library` with a
reference Python fallback, so a run is reproducible.

Each sweep measures the mean P over the plaquettes and S_E over the plaquettes' count. The estimates carry the error
sqrt(2 tau_int var / n), tau_int summed to Sokal's window (mathematics/montecarlo.py); a window that does not close
within half the run is refused (A10.40).
"""

from __future__ import annotations

import ctypes
import math

from mathematics import montecarlo
from mathematics import symbolic as S
from simulation.codegen import build_float_library
from simulation.field_world import FieldWorldError, _py
from simulation.numrel.emit import c_expr

GROUPS = ("u1", "su2")  # and zN for any N >= 2
PLAQUETTE = "plaquette_trace"  # the symbol of P in the compiled density
MASK = (1 << 64) - 1

_C_KERNEL = r"""
#include <math.h>
#include <stdint.h>
#include <stdlib.h>

#ifndef M_PI
#define M_PI 3.14159265358979323846
#endif

static uint64_t S0, S1, S2, S3;

static uint64_t rotl64(uint64_t x, int k) {
  return (x << k) | (x >> (64 - k));
}

static uint64_t next64(void) {
  uint64_t r = rotl64(S1 * 5ULL, 7) * 9ULL;
  uint64_t t = S1 << 17;
  S2 ^= S0; S3 ^= S1; S1 ^= S2; S0 ^= S3; S2 ^= t; S3 = rotl64(S3, 45);
  return r;
}

static double uniform01(void) {
  return (double)(next64() >> 11) * (1.0 / 9007199254740992.0);
}

static uint64_t splitmix64(uint64_t *x) {
  uint64_t z = (*x += 0x9e3779b97f4a7c15ULL);
  z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
  z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
  return z ^ (z >> 31);
}

static double action_of(double p) {
  return %(action_expr)s;
}

static void qmul(const double *a, const double *b, double *out) {
  double a0 = a[0], a1 = a[1], a2 = a[2], a3 = a[3];
  double b0 = b[0], b1 = b[1], b2 = b[2], b3 = b[3];
  out[0] = a0 * b0 - a1 * b1 - a2 * b2 - a3 * b3;
  out[1] = a0 * b1 + a1 * b0 + a2 * b3 - a3 * b2;
  out[2] = a0 * b2 - a1 * b3 + a2 * b0 + a3 * b1;
  out[3] = a0 * b3 + a1 * b2 - a2 * b1 + a3 * b0;
}

static void qinv(const double *a, double *out) {
  out[0] = a[0]; out[1] = -a[1]; out[2] = -a[2]; out[3] = -a[3];
}

static double trace_u1(const double *u, const long *fwd, long sites, long x, int mu, int nu) {
  long xm = fwd[(long)mu * sites + x];
  long xn = fwd[(long)nu * sites + x];
  return cos(u[(long)mu * sites + x] + u[(long)nu * sites + xm]
             - u[(long)mu * sites + xn] - u[(long)nu * sites + x]);
}

static double trace_su2(const double *u, const long *fwd, long sites, long x, int mu, int nu) {
  long xm = fwd[(long)mu * sites + x];
  long xn = fwd[(long)nu * sites + x];
  const double *u1 = u + 4L * ((long)mu * sites + x);
  const double *u2 = u + 4L * ((long)nu * sites + xm);
  const double *u3 = u + 4L * ((long)mu * sites + xn);
  const double *u4 = u + 4L * ((long)nu * sites + x);
  double t1[4], i3[4], i4[4], t2[4], res[4];
  qmul(u1, u2, t1);
  qinv(u3, i3);
  qinv(u4, i4);
  qmul(i3, i4, t2);
  qmul(t1, t2, res);
  return res[0];
}

static double local_u1(const double *u, const long *fwd, const long *bwd, int dims, long sites, long x, int mu) {
  double total = 0.0;
  for (int nu = 0; nu < dims; nu++) {
    if (nu == mu) continue;
    int a = mu < nu ? mu : nu;
    int b = mu < nu ? nu : mu;
    total += action_of(trace_u1(u, fwd, sites, x, a, b));
    total += action_of(trace_u1(u, fwd, sites, bwd[(long)nu * sites + x], a, b));
  }
  return total;
}

static double local_su2(const double *u, const long *fwd, const long *bwd, int dims, long sites, long x, int mu) {
  double total = 0.0;
  for (int nu = 0; nu < dims; nu++) {
    if (nu == mu) continue;
    int a = mu < nu ? mu : nu;
    int b = mu < nu ? nu : mu;
    total += action_of(trace_su2(u, fwd, sites, x, a, b));
    total += action_of(trace_su2(u, fwd, sites, bwd[(long)nu * sites + x], a, b));
  }
  return total;
}

static long sweep_u1(double *u, const long *fwd, const long *bwd, int dims, long sites, double delta) {
  long accepted = 0;
  for (int mu = 0; mu < dims; mu++) {
    double *row = u + (long)mu * sites;
    for (long x = 0; x < sites; x++) {
      double before = local_u1(u, fwd, bwd, dims, sites, x, mu);
      double old = row[x];
      row[x] = old + delta * (2.0 * uniform01() - 1.0);
      double after = local_u1(u, fwd, bwd, dims, sites, x, mu);
      double diff = after - before;
      if (diff <= 0.0 || uniform01() < exp(-diff)) {
        accepted++;
      } else {
        row[x] = old;
      }
    }
  }
  return accepted;
}

static long sweep_zn(double *u, const long *fwd, const long *bwd, int dims, long sites, int zn,
                     double *local_buf, double *weights_buf) {
  long accepted = 0;
  const double step = 2.0 * M_PI / (double)zn;
  for (int mu = 0; mu < dims; mu++) {
    double *row = u + (long)mu * sites;
    for (long x = 0; x < sites; x++) {
      double old = row[x];
      double low = 1e300;
      for (int k = 0; k < zn; k++) {
        row[x] = step * (double)k;
        double val = local_u1(u, fwd, bwd, dims, sites, x, mu);
        local_buf[k] = val;
        if (val < low) low = val;
      }
      double wsum = 0.0;
      for (int k = 0; k < zn; k++) {
        weights_buf[k] = exp(low - local_buf[k]);
        wsum += weights_buf[k];
      }
      double draw = uniform01() * wsum;
      int chosen = 0;
      double acc = weights_buf[0];
      while (acc < draw && chosen < zn - 1) {
        chosen++;
        acc += weights_buf[chosen];
      }
      row[x] = step * (double)chosen;
      if (fabs(remainder(row[x] - old, 2.0 * M_PI)) > 1e-9) {
        accepted++;
      }
    }
  }
  return accepted;
}

static long sweep_su2(double *u, const long *fwd, const long *bwd, int dims, long sites, double delta) {
  long accepted = 0;
  for (int mu = 0; mu < dims; mu++) {
    for (long x = 0; x < sites; x++) {
      double *slot = u + 4L * ((long)mu * sites + x);
      double before = local_su2(u, fwd, bwd, dims, sites, x, mu);
      double old[4] = {slot[0], slot[1], slot[2], slot[3]};
      double ru = uniform01();
      double rv = uniform01();
      double rw = uniform01();
      double z = 2.0 * rv - 1.0;
      double phi = 2.0 * M_PI * rw;
      double q = 1.0 - z * z;
      q = q > 0.0 ? sqrt(q) : 0.0;
      double angle = delta * (2.0 * ru - 1.0);
      double c = cos(angle), s = sin(angle);
      double rot[4] = {c, s * q * cos(phi), s * q * sin(phi), s * z};
      double prop[4];
      qmul(rot, old, prop);
      double norm = sqrt(prop[0] * prop[0] + prop[1] * prop[1] + prop[2] * prop[2] + prop[3] * prop[3]);
      slot[0] = prop[0] / norm;
      slot[1] = prop[1] / norm;
      slot[2] = prop[2] / norm;
      slot[3] = prop[3] / norm;
      double after = local_su2(u, fwd, bwd, dims, sites, x, mu);
      double diff = after - before;
      if (diff <= 0.0 || uniform01() < exp(-diff)) {
        accepted++;
      } else {
        slot[0] = old[0]; slot[1] = old[1]; slot[2] = old[2]; slot[3] = old[3];
      }
    }
  }
  return accepted;
}

long gauge_run(int mode, int zn, int dims, long sites, const long *fwd, const long *bwd,
               long thermalise, long n_sweeps, uint64_t seed,
               double *u, double *plaquettes, double *actions, double *delta_out) {
  uint64_t seed_state = seed;
  S0 = splitmix64(&seed_state);
  S1 = splitmix64(&seed_state);
  S2 = splitmix64(&seed_state);
  S3 = splitmix64(&seed_state);

  double *local_buf = NULL;
  double *weights_buf = NULL;
  if (mode == 1) {
    local_buf = (double *)malloc(sizeof(double) * (size_t)zn);
    weights_buf = (double *)malloc(sizeof(double) * (size_t)zn);
    if (!local_buf || !weights_buf) {
      free(local_buf);
      free(weights_buf);
      return -1;
    }
  }

  double delta = 1.0;
  long links = (long)dims * sites;
  long done = 0;
  while (done < thermalise) {
    long chunk = thermalise - done;
    if (chunk > 50) chunk = 50;
    long acc = 0;
    for (long k = 0; k < chunk; k++) {
      if (mode == 0) acc += sweep_u1(u, fwd, bwd, dims, sites, delta);
      else if (mode == 1) acc += sweep_zn(u, fwd, bwd, dims, sites, zn, local_buf, weights_buf);
      else acc += sweep_su2(u, fwd, bwd, dims, sites, delta);
    }
    if (mode != 1) {
      double ratio = ((double)acc / (double)(chunk * links)) / 0.5;
      if (ratio < 0.5) ratio = 0.5;
      if (ratio > 2.0) ratio = 2.0;
      delta *= ratio;
      if (delta > M_PI) delta = M_PI;
    }
    done += chunk;
  }

  *delta_out = delta;
  long nplanes = (long)dims * (dims - 1) / 2;
  double count = (double)(sites * nplanes);
  long total_acc = 0;
  for (long s = 0; s < n_sweeps; s++) {
    if (mode == 0) total_acc += sweep_u1(u, fwd, bwd, dims, sites, delta);
    else if (mode == 1) total_acc += sweep_zn(u, fwd, bwd, dims, sites, zn, local_buf, weights_buf);
    else total_acc += sweep_su2(u, fwd, bwd, dims, sites, delta);

    double psum = 0.0, asum = 0.0;
    for (long x = 0; x < sites; x++) {
      for (int m = 0; m < dims; m++) {
        for (int n = m + 1; n < dims; n++) {
          double tr = (mode == 2) ? trace_su2(u, fwd, sites, x, m, n) : trace_u1(u, fwd, sites, x, m, n);
          psum += tr;
          asum += action_of(tr);
        }
      }
    }
    plaquettes[s] = psum / count;
    actions[s] = asum / count;
  }

  free(local_buf);
  free(weights_buf);
  return total_acc;
}
"""


def _splitmix(x):
    x = (x + 0x9E3779B97F4A7C15) & MASK
    z = x
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK
    return x, z ^ (z >> 31)


class _Random:
    """xoshiro256** (Blackman and Vigna 2018), seeded by splitmix64."""

    def __init__(self, seed):
        x, self.s = seed & MASK, []
        for _ in range(4):
            x, z = _splitmix(x)
            self.s.append(z)

    def next(self):
        s0, s1, s2, s3 = self.s
        rot = lambda v, k: ((v << k) | (v >> (64 - k))) & MASK  # noqa: E731
        r = (rot((s1 * 5) & MASK, 7) * 9) & MASK
        t = (s1 << 17) & MASK
        s2 ^= s0
        s3 ^= s1
        s1 ^= s2
        s0 ^= s3
        s2 ^= t
        s3 = rot(s3, 45)
        self.s = [s0, s1, s2, s3]
        return r

    def uniform(self):
        return (self.next() >> 11) * (1.0 / 9007199254740992.0)


def _qmul(a, b):
    a0, a1, a2, a3 = a
    b0, b1, b2, b3 = b
    return (
        a0 * b0 - a1 * b1 - a2 * b2 - a3 * b3,
        a0 * b1 + a1 * b0 + a2 * b3 - a3 * b2,
        a0 * b2 - a1 * b3 + a2 * b0 + a3 * b1,
        a0 * b3 + a1 * b2 - a2 * b1 + a3 * b0,
    )


def _qinv(a):
    return (a[0], -a[1], -a[2], -a[3])


def _compile_kernel(expr):
    """Compile the plaquette action expression and sweep loops into a cached C99 shared library."""
    action_expr = c_expr(expr, lambda _: "p")
    source = _C_KERNEL % {"action_expr": action_expr}
    lib = build_float_library(source)
    fn = lib.gauge_run
    fn.argtypes = [
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_long,
        ctypes.POINTER(ctypes.c_long),
        ctypes.POINTER(ctypes.c_long),
        ctypes.c_long,
        ctypes.c_long,
        ctypes.c_uint64,
        ctypes.POINTER(ctypes.c_double),
        ctypes.POINTER(ctypes.c_double),
        ctypes.POINTER(ctypes.c_double),
        ctypes.POINTER(ctypes.c_double),
    ]
    fn.restype = ctypes.c_long
    return fn


class GaugeEnsemble:
    """Links of one periodic lattice, sampled with exp(-S_E), S_E = sum over the plaquettes of w L_E(P)."""

    method = "metropolis"

    def __init__(
        self,
        side,
        dims,
        group,
        density,
        weight,
        sweeps,
        thermalise,
        seed=1,
        name="the lattice gauge field",
        link="U",
        *,
        use_c=True,
    ):
        if dims < 2:  # A10.44: a plaquette needs two axes
            raise FieldWorldError("A10.44", f"a lattice gauge field needs two axes or more, not {dims}")
        if sweeps < 100 or thermalise < 0:  # A10.39: a run of measured sweeps after its thermalisation
            raise FieldWorldError("A10.39", f"an ensemble measures at least 100 sweeps, not {sweeps}")
        self.N = None
        if group.startswith("z") and group[1:].isdigit() and int(group[1:]) >= 2:
            self.N = int(group[1:])
        elif group not in GROUPS:  # A10.44: the groups the code supports
            raise FieldWorldError("A10.44", f"the gauge groups are u1, zN (N >= 2) and su2, not {group!r}")
        found = S.variables(density)
        if not found <= {PLAQUETTE}:  # A10.44: the action is a function of the plaquette's trace alone
            raise FieldWorldError(
                "A10.44",
                f"a gauge action reads NAME.plaquette alone, not {sorted(found - {PLAQUETTE})}",
            )
        self.side, self.dims, self.group, self.name, self.link = side, dims, group, name, link
        self.sites = side ** dims
        self._weighted_expr = S.multiply(S.number(weight), density)
        self.term = _py(self._weighted_expr)
        self.n_sweeps, self.thermalise, self.seed = int(sweeps), int(thermalise), int(seed)
        self.use_c = bool(use_c)
        self.backend = "python"
        self.random = _Random(self.seed)
        unit = (1.0, 0.0, 0.0, 0.0) if group == "su2" else 0.0
        self.U = [[unit] * self.sites for _ in range(dims)]  # a cold start: every link the identity
        self.planes = [(m, n) for m in range(dims) for n in range(m + 1, dims)]
        self.done = False
        self.bodies, self.components = [], [link]

    # -- the lattice
    def shift(self, x, mu, step=1):
        coords = []
        for _ in range(self.dims):
            coords.append(x % self.side)
            x //= self.side
        coords[mu] = (coords[mu] + step) % self.side
        out = 0
        for c in reversed(coords):
            out = out * self.side + c
        return out

    def trace(self, x, mu, nu):
        """P of the plaquette at x in the plane (mu, nu): Re tr U_p / n."""
        U = self.U
        xm, xn = self.shift(x, mu), self.shift(x, nu)
        if self.group == "su2":
            p = _qmul(_qmul(U[mu][x], U[nu][xm]), _qmul(_qinv(U[mu][xn]), _qinv(U[nu][x])))
            return p[0]
        return math.cos(U[mu][x] + U[nu][xm] - U[mu][xn] - U[nu][x])

    def _s(self, p):
        return self.term[0]({PLAQUETTE: p})

    def _staples(self, x, mu):
        """The plaquettes that hold the link (x, mu): (site, plane) pairs, 2 (d - 1) of them."""
        out = []
        for nu in range(self.dims):
            if nu == mu:
                continue
            a, b = (mu, nu) if mu < nu else (nu, mu)
            out.append((x, a, b))
            out.append((self.shift(x, nu, -1), a, b))
        return out

    def action(self):
        return math.fsum(self._s(self.trace(x, m, n)) for x in range(self.sites) for m, n in self.planes)

    def _propose(self, old, delta):
        r = self.random
        if self.group == "su2":
            u, v, w = r.uniform(), r.uniform(), r.uniform()
            z = 2.0 * v - 1.0
            phi = 2.0 * math.pi * w
            q = math.sqrt(max(0.0, 1.0 - z * z))
            angle = delta * (2.0 * u - 1.0)
            c, s = math.cos(angle), math.sin(angle)
            rot = (c, s * q * math.cos(phi), s * q * math.sin(phi), s * z)
            new = _qmul(rot, old)
            norm = math.sqrt(sum(t * t for t in new))
            return tuple(t / norm for t in new)
        return old + delta * (2.0 * r.uniform() - 1.0)

    def _heat_bath(self, row, x, held):
        """The link (row, x) of a Z_N field set to 2 pi k / N with probability exp(-S_k) / sum_j exp(-S_j), S_k the
        action of its plaquettes; 1 where the value changed. A Metropolis flip is deterministic for Z_2 and, swept in a
        fixed order, leaves the chain in one class (a 3 x 3 torus at beta 0.5 gave P = 0.528 against the exact 0.4638)."""
        old = row[x]
        local = []
        for k in range(self.N):
            row[x] = 2.0 * math.pi * k / self.N
            local.append(math.fsum(self._s(self.trace(*h)) for h in held))
        low = min(local)
        weights = [math.exp(low - a) for a in local]
        u = self.random.uniform() * math.fsum(weights)
        k, total = 0, weights[0]
        while total < u and k < self.N - 1:
            k += 1
            total += weights[k]
        row[x] = 2.0 * math.pi * k / self.N
        return int(abs(math.remainder(row[x] - old, 2.0 * math.pi)) > 1e-9)

    def sweep(self, delta, measure=False):
        """One sweep over the links, Metropolis or heat-bath (A10.44); the links changed."""
        accepted = 0
        for mu in range(self.dims):
            row = self.U[mu]
            for x in range(self.sites):
                held = self._staples(x, mu)
                if self.N is not None:  # A10.44: Z_N by heat-bath, the new value drawn from all N with weight exp(-S)
                    accepted += self._heat_bath(row, x, held)
                    continue
                before = math.fsum(self._s(self.trace(*h)) for h in held)
                old = row[x]
                row[x] = self._propose(old, delta)
                after = math.fsum(self._s(self.trace(*h)) for h in held)
                change = after - before
                if change <= 0.0 or self.random.uniform() < math.exp(-change):
                    accepted += 1
                else:
                    row[x] = old
        return accepted

    def _run_c(self):
        fn = _compile_kernel(self._weighted_expr)
        mode = 1 if self.N is not None else (2 if self.group == "su2" else 0)
        zn = self.N or 0
        links = self.dims * self.sites
        fwd = (ctypes.c_long * links)(
            *(self.shift(x, mu, 1) for mu in range(self.dims) for x in range(self.sites))
        )
        bwd = (ctypes.c_long * links)(
            *(self.shift(x, mu, -1) for mu in range(self.dims) for x in range(self.sites))
        )
        if mode == 2:
            flat = [c for mu in range(self.dims) for q in self.U[mu] for c in q]
            u_buf = (ctypes.c_double * (4 * links))(*flat)
        else:
            flat = [float(v) for mu in range(self.dims) for v in self.U[mu]]
            u_buf = (ctypes.c_double * links)(*flat)
        plaq_buf = (ctypes.c_double * self.n_sweeps)()
        act_buf = (ctypes.c_double * self.n_sweeps)()
        delta_out = ctypes.c_double(1.0)

        acc = fn(
            mode,
            zn,
            self.dims,
            self.sites,
            fwd,
            bwd,
            self.thermalise,
            self.n_sweeps,
            self.seed & MASK,
            u_buf,
            plaq_buf,
            act_buf,
            ctypes.byref(delta_out),
        )
        if acc < 0:
            raise MemoryError("gauge_run failed to allocate heat-bath scratch buffers")

        if mode == 2:
            for mu in range(self.dims):
                base = 4 * mu * self.sites
                self.U[mu] = [
                    (u_buf[base + 4 * x], u_buf[base + 4 * x + 1], u_buf[base + 4 * x + 2], u_buf[base + 4 * x + 3])
                    for x in range(self.sites)
                ]
        else:
            for mu in range(self.dims):
                base = mu * self.sites
                self.U[mu] = [u_buf[base + x] for x in range(self.sites)]

        self.delta = float(delta_out.value)
        self.plaquettes = list(plaq_buf)
        self.actions = list(act_buf)
        self.acceptance = acc / (self.n_sweeps * links)
        self.backend = "c99"
        self.done = True

    def run(self):
        """Thermalise with delta tuned toward an acceptance of one half, then measure each sweep (A10.39, A10.44)."""
        if self.use_c:
            try:
                self._run_c()
                return
            except (OSError, RuntimeError):
                pass

        links = self.dims * self.sites
        delta = 1.0
        done = 0
        while done < self.thermalise:
            n = min(50, self.thermalise - done)
            acc = sum(self.sweep(delta) for _ in range(n))
            if self.N is None:
                delta = min(math.pi, delta * min(2.0, max(0.5, acc / (n * links) / 0.5)))
            done += n
        self.delta = delta
        count = self.sites * len(self.planes)
        self.plaquettes, self.actions = [], []
        acc = 0
        for _ in range(self.n_sweeps):
            acc += self.sweep(delta)
            traces = [self.trace(x, m, n) for x in range(self.sites) for m, n in self.planes]
            self.plaquettes.append(math.fsum(traces) / count)
            self.actions.append(math.fsum(self._s(p) for p in traces) / count)
        self.acceptance = acc / (self.n_sweeps * links)
        self.backend = "python"
        self.done = True

    def estimate(self, series):
        """The mean with its error sqrt(2 tau_int var / n) (A10.40), refused where Sokal's window does not close within
        half the run."""
        if not self.done:
            self.run()
        found = montecarlo.estimate(series)
        if montecarlo.WINDOW_FACTOR * found.time >= len(series) / 2:  # A10.40: the window closes within half the run
            raise FieldWorldError(
                "A10.40",
                f"the autocorrelation window of {self.name} does not close within half of "
                f"its {len(series)} sweeps (tau_int {found.time:.4g}): run more sweeps",
            )
        return found

    def reading(self, f, member):
        """`plaquette`: the mean of P with its error; `action`: S_E per plaquette with its error (A10.40)."""
        from mathematics.quantity import Dimension, Quantity

        if member == "plaquette":
            e = self.estimate(self.plaquettes if self.done else (self.run() or self.plaquettes))
            return Quantity(e.mean, Dimension(), e.error)
        if member == "action":
            e = self.estimate(self.actions if self.done else (self.run() or self.actions))
            return Quantity(e.mean, Dimension(), e.error)
        return None

    # -- an ensemble has no clock: it runs once, at the scene's first step
    def attach(self, step):
        return self

    def advance(self, t):
        if not self.done:
            self.run()


def build(text):
    """A GaugeEnsemble from a world of the language's rows: a periodic grid, one `gauge` row and its `euclidean` rows."""
    from simulation import action_ir
    from simulation.field_world import _f, _to_symbolic

    world = action_ir.decode(text)
    grids = [p for p in world.terms if p.kind == "grid"]
    links = [p for p in world.terms if p.kind == "gauge"]
    rows = [p for p in world.terms if p.kind == "euclidean"]
    others = [p for p in world.terms if p.kind not in ("grid", "gauge", "euclidean")]
    if len(grids) != 1 or len(links) != 1 or others or world.particles:
        raise FieldWorldError(
            "A10.44",
            "a world of a lattice gauge field holds one grid, one `gauge` row and its `euclidean` rows alone",
        )
    g = grids[0].data
    lows = [_f(c) for c in g["low"].components]
    highs = [_f(c) for c in g["high"].components]
    cells = g["cells"].n
    if g["boundary"].text != "periodic":  # A10.44: the plaquettes close around a torus
        raise FieldWorldError("A10.44", "a lattice gauge field lives on a periodic grid")
    widths = [(b - a) / cells for a, b in zip(lows, highs)]
    weight = math.prod(widths) * (_f(g["section"]) if "section" in g else 1.0)
    density = S.add(*[_to_symbolic(p.data["tree"]["tree"], world, world.axes) for p in rows])
    first = rows[0].data
    link = links[0]
    return GaugeEnsemble(
        cells,
        len(lows),
        link.data["group"].text,
        density,
        weight,
        first["sweeps"].n,
        first["thermalise"].n,
        first["seed"].n,
        link=link.label,
    )
