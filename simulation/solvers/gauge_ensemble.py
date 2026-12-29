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
- su2: U a unit quaternion (a0, a), P = a0 of the product, half the trace;
- su3: U a 3x3 special unitary complex matrix stored row-major as 18 binary64 values, P = Re tr(U_p) / 3.

The samplers (A10.44): a sweep visits each link in order. For u1 and su2 it is Metropolis's: it proposes U -> R U, R
near the identity (an angle step delta (2u - 1) for u1, a rotation by an angle up to delta about a random axis for
su2); the proposal is symmetric, so the chain keeps detailed balance with exp(-S_E). For su3 each link runs
Cabibbo-Marinari updates (Phys. Lett. B 119 (1982) 387) across the three embedded SU(2) subgroups (0, 1), (0, 2) and
(1, 2), followed by Gram-Schmidt re-unitarization to hold U^dagger U = I and det U = +1. Delta is tuned toward an
acceptance of one half during the thermalisation and fixed while measuring. For zN it is the heat-bath: the link takes
each of the N values with probability exp(-S_k) / sum_j exp(-S_j), S_k the action of its plaquettes. A Metropolis flip
of z2 is deterministic, and a fixed sweep order then keeps the chain in one class. The random numbers are a
xoshiro256** generator seeded by splitmix64, compiled to C99 via `simulation.solvers.codegen.build_float_library` with a
reference Python fallback, so a run is reproducible.

`GaugeHiggsEnsemble` couples a fixed-length site Higgs field phi(x) to link gauge fields U_mu(x) for u1 and su2 under
the Wilson-Higgs action S_E = beta sum_p (1 - P) - kappa sum_{x,mu} Re tr(phi(x)^dagger U_mu(x) phi(x + mu)) / n.

Each sweep measures the mean P over the plaquettes and S_E over the plaquettes' count (or per site for GaugeHiggsEnsemble).
The estimates carry the error sqrt(2 tau_int var / n), tau_int summed to Sokal's window (mathematics/spectral/montecarlo.py);
a window that does not close within half the run is refused (A10.40).
"""

from __future__ import annotations

import ctypes
import math

from mathematics.spectral import montecarlo
from mathematics.analysis import symbolic as S
from simulation.numrel.emit import c_expr
from simulation.solvers.codegen import build_float_library
from simulation.solvers.field_grid import FieldWorldError, _f, _py, _to_symbolic

GROUPS = ("u1", "su2", "su3")  # and zN for any N >= 2
HIGGS_GROUPS = ("u1", "su2")
PLAQUETTE = "plaquette_trace"  # the symbol of P in the compiled density
MASK = (1 << 64) - 1
SU3_ID = (
    1.0, 0.0, 0.0, 0.0, 0.0, 0.0,
    0.0, 0.0, 1.0, 0.0, 0.0, 0.0,
    0.0, 0.0, 0.0, 0.0, 1.0, 0.0,
)
_SU3_SUBGROUPS = ((0, 1), (0, 2), (1, 2))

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

static void su3_mul(const double *a, const double *b, double *out) {
  for (int i = 0; i < 3; i++) {
    for (int j = 0; j < 3; j++) {
      double sr = 0.0, si = 0.0;
      for (int k = 0; k < 3; k++) {
        double ar = a[2 * (3 * i + k)], ai = a[2 * (3 * i + k) + 1];
        double br = b[2 * (3 * k + j)], bi = b[2 * (3 * k + j) + 1];
        sr += ar * br - ai * bi;
        si += ar * bi + ai * br;
      }
      out[2 * (3 * i + j)] = sr;
      out[2 * (3 * i + j) + 1] = si;
    }
  }
}

static void su3_dag(const double *a, double *out) {
  for (int i = 0; i < 3; i++) {
    for (int j = 0; j < 3; j++) {
      out[2 * (3 * i + j)] = a[2 * (3 * j + i)];
      out[2 * (3 * i + j) + 1] = -a[2 * (3 * j + i) + 1];
    }
  }
}

static double su3_re_trace_mul(const double *a, const double *b) {
  double s = 0.0;
  for (int i = 0; i < 3; i++) {
    for (int j = 0; j < 3; j++) {
      double ar = a[2 * (3 * i + j)], ai = a[2 * (3 * i + j) + 1];
      double br = b[2 * (3 * j + i)], bi = b[2 * (3 * j + i) + 1];
      s += ar * br - ai * bi;
    }
  }
  return s / 3.0;
}

static void su3_reunitarize(double *m) {
  double n0 = 0.0;
  for (int j = 0; j < 6; j++) n0 += m[j] * m[j];
  double inv0 = 1.0 / sqrt(n0);
  for (int j = 0; j < 6; j++) m[j] *= inv0;

  double dr = 0.0, di = 0.0;
  for (int j = 0; j < 3; j++) {
    double r0r = m[2 * j], r0i = m[2 * j + 1];
    double r1r = m[6 + 2 * j], r1i = m[6 + 2 * j + 1];
    dr += r0r * r1r + r0i * r1i;
    di += r0r * r1i - r0i * r1r;
  }
  for (int j = 0; j < 3; j++) {
    double r0r = m[2 * j], r0i = m[2 * j + 1];
    m[6 + 2 * j] -= dr * r0r - di * r0i;
    m[6 + 2 * j + 1] -= dr * r0i + di * r0r;
  }
  double n1 = 0.0;
  for (int j = 0; j < 6; j++) n1 += m[6 + j] * m[6 + j];
  double inv1 = 1.0 / sqrt(n1);
  for (int j = 0; j < 6; j++) m[6 + j] *= inv1;

  for (int c = 0; c < 3; c++) {
    int a = (c + 1) % 3, b = (c + 2) % 3;
    double a0r = m[2 * a], a0i = m[2 * a + 1];
    double b0r = m[2 * b], b0i = m[2 * b + 1];
    double a1r = m[6 + 2 * a], a1i = m[6 + 2 * a + 1];
    double b1r = m[6 + 2 * b], b1i = m[6 + 2 * b + 1];
    double xr = (a0r * b1r - a0i * b1i) - (b0r * a1r - b0i * a1i);
    double xi = (a0r * b1i + a0i * b1r) - (b0r * a1i + b0i * a1r);
    m[12 + 2 * c] = xr;
    m[12 + 2 * c + 1] = -xi;
  }
  double n2 = 0.0;
  for (int j = 0; j < 6; j++) n2 += m[12 + j] * m[12 + j];
  double inv2 = 1.0 / sqrt(n2);
  for (int j = 0; j < 6; j++) m[12 + j] *= inv2;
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

static double trace_su3(const double *u, const long *fwd, long sites, long x, int mu, int nu) {
  long xm = fwd[(long)mu * sites + x];
  long xn = fwd[(long)nu * sites + x];
  const double *u1 = u + 18L * ((long)mu * sites + x);
  const double *u2 = u + 18L * ((long)nu * sites + xm);
  const double *u3 = u + 18L * ((long)mu * sites + xn);
  const double *u4 = u + 18L * ((long)nu * sites + x);
  double t1[18], t2[18];
  su3_mul(u1, u2, t1);
  su3_mul(u4, u3, t2);
  double s = 0.0;
  for (int k = 0; k < 18; k++) s += t1[k] * t2[k];
  return s / 3.0;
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

static long sweep_su3(double *u, const long *fwd, const long *bwd, int dims, long sites,
                      double delta, double *staples) {
  long accepted = 0;
  int nst = 2 * (dims - 1);
  static const int SUB_A[3] = {0, 0, 1};
  static const int SUB_B[3] = {1, 2, 2};
  double t1[18], t2[18], prop[18];
  for (int mu = 0; mu < dims; mu++) {
    for (long x = 0; x < sites; x++) {
      double *slot = u + 18L * ((long)mu * sites + x);
      long xm = fwd[(long)mu * sites + x];
      int si = 0;
      for (int nu = 0; nu < dims; nu++) {
        if (nu == mu) continue;
        long xn = fwd[(long)nu * sites + x];
        const double *ua = u + 18L * ((long)nu * sites + xm);
        const double *ub = u + 18L * ((long)mu * sites + xn);
        const double *uc = u + 18L * ((long)nu * sites + x);
        su3_mul(uc, ub, t1);
        su3_dag(t1, t2);
        su3_mul(ua, t2, staples + 18L * si);
        si++;

        long xmn = bwd[(long)nu * sites + x];
        long xmnm = fwd[(long)mu * sites + xmn];
        const double *ba = u + 18L * ((long)nu * sites + xmnm);
        const double *bb = u + 18L * ((long)mu * sites + xmn);
        const double *bc = u + 18L * ((long)nu * sites + xmn);
        su3_mul(bb, ba, t1);
        su3_dag(t1, t2);
        su3_mul(t2, bc, staples + 18L * si);
        si++;
      }
      double before = 0.0;
      for (int k = 0; k < nst; k++) {
        before += action_of(su3_re_trace_mul(slot, staples + 18L * k));
      }
      for (int sub = 0; sub < 3; sub++) {
        int a = SUB_A[sub], b = SUB_B[sub];
        double ru = uniform01();
        double rv = uniform01();
        double rw = uniform01();
        double z = 2.0 * rv - 1.0;
        double phi = 2.0 * M_PI * rw;
        double q = 1.0 - z * z;
        q = q > 0.0 ? sqrt(q) : 0.0;
        double angle = delta * (2.0 * ru - 1.0);
        double c = cos(angle), s = sin(angle);
        double a0 = c, a1 = s * q * cos(phi), a2 = s * q * sin(phi), a3 = s * z;
        for (int k = 0; k < 18; k++) prop[k] = slot[k];
        for (int j = 0; j < 3; j++) {
          int ia = 2 * (3 * a + j), ib = 2 * (3 * b + j);
          double uar = slot[ia], uai = slot[ia + 1];
          double ubr = slot[ib], ubi = slot[ib + 1];
          prop[ia] = (a0 * uar - a3 * uai) + (a2 * ubr - a1 * ubi);
          prop[ia + 1] = (a0 * uai + a3 * uar) + (a2 * ubi + a1 * ubr);
          prop[ib] = (-a2 * uar - a1 * uai) + (a0 * ubr + a3 * ubi);
          prop[ib + 1] = (-a2 * uai + a1 * uar) + (a0 * ubi - a3 * ubr);
        }
        double after = 0.0;
        for (int k = 0; k < nst; k++) {
          after += action_of(su3_re_trace_mul(prop, staples + 18L * k));
        }
        double diff = after - before;
        if (diff <= 0.0 || uniform01() < exp(-diff)) {
          for (int k = 0; k < 18; k++) slot[k] = prop[k];
          before = after;
          accepted++;
        }
      }
      su3_reunitarize(slot);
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
  double *staples_buf = NULL;
  if (mode == 1) {
    local_buf = (double *)malloc(sizeof(double) * (size_t)zn);
    weights_buf = (double *)malloc(sizeof(double) * (size_t)zn);
    if (!local_buf || !weights_buf) {
      free(local_buf);
      free(weights_buf);
      return -1;
    }
  } else if (mode == 3) {
    staples_buf = (double *)malloc(sizeof(double) * 18U * (size_t)(2 * (dims - 1)));
    if (!staples_buf) {
      return -1;
    }
  }

  double delta = 1.0;
  long links = (long)dims * sites;
  long proposals = (mode == 3) ? (3L * links) : links;
  long done = 0;
  while (done < thermalise) {
    long chunk = thermalise - done;
    if (chunk > 50) chunk = 50;
    long acc = 0;
    for (long k = 0; k < chunk; k++) {
      if (mode == 0) acc += sweep_u1(u, fwd, bwd, dims, sites, delta);
      else if (mode == 1) acc += sweep_zn(u, fwd, bwd, dims, sites, zn, local_buf, weights_buf);
      else if (mode == 2) acc += sweep_su2(u, fwd, bwd, dims, sites, delta);
      else acc += sweep_su3(u, fwd, bwd, dims, sites, delta, staples_buf);
    }
    if (mode != 1) {
      double ratio = ((double)acc / (double)(chunk * proposals)) / 0.5;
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
    else if (mode == 2) total_acc += sweep_su2(u, fwd, bwd, dims, sites, delta);
    else total_acc += sweep_su3(u, fwd, bwd, dims, sites, delta, staples_buf);

    double psum = 0.0, asum = 0.0;
    for (long x = 0; x < sites; x++) {
      for (int m = 0; m < dims; m++) {
        for (int n = m + 1; n < dims; n++) {
          double tr;
          if (mode == 2) tr = trace_su2(u, fwd, sites, x, m, n);
          else if (mode == 3) tr = trace_su3(u, fwd, sites, x, m, n);
          else tr = trace_u1(u, fwd, sites, x, m, n);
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
  free(staples_buf);
  return total_acc;
}
"""

_C_HIGGS_KERNEL = r"""
#include <math.h>
#include <stdint.h>

#ifndef M_PI
#define M_PI 3.14159265358979323846
#endif

static uint64_t H0, H1, H2, H3;

static uint64_t h_rotl64(uint64_t x, int k) {
  return (x << k) | (x >> (64 - k));
}

static uint64_t h_next64(void) {
  uint64_t r = h_rotl64(H1 * 5ULL, 7) * 9ULL;
  uint64_t t = H1 << 17;
  H2 ^= H0; H3 ^= H1; H1 ^= H2; H0 ^= H3; H2 ^= t; H3 = h_rotl64(H3, 45);
  return r;
}

static double h_uniform01(void) {
  return (double)(h_next64() >> 11) * (1.0 / 9007199254740992.0);
}

static uint64_t h_splitmix64(uint64_t *x) {
  uint64_t z = (*x += 0x9e3779b97f4a7c15ULL);
  z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
  z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
  return z ^ (z >> 31);
}

static void h_qmul(const double *a, const double *b, double *out) {
  double a0 = a[0], a1 = a[1], a2 = a[2], a3 = a[3];
  double b0 = b[0], b1 = b[1], b2 = b[2], b3 = b[3];
  out[0] = a0 * b0 - a1 * b1 - a2 * b2 - a3 * b3;
  out[1] = a0 * b1 + a1 * b0 + a2 * b3 - a3 * b2;
  out[2] = a0 * b2 - a1 * b3 + a2 * b0 + a3 * b1;
  out[3] = a0 * b3 + a1 * b2 - a2 * b1 + a3 * b0;
}

static void h_qinv(const double *a, double *out) {
  out[0] = a[0]; out[1] = -a[1]; out[2] = -a[2]; out[3] = -a[3];
}

static void h_propose_su2(const double *old, double delta, double *out) {
  double ru = h_uniform01();
  double rv = h_uniform01();
  double rw = h_uniform01();
  double z = 2.0 * rv - 1.0;
  double phi = 2.0 * M_PI * rw;
  double q = 1.0 - z * z;
  q = q > 0.0 ? sqrt(q) : 0.0;
  double angle = delta * (2.0 * ru - 1.0);
  double c = cos(angle), s = sin(angle);
  double rot[4] = {c, s * q * cos(phi), s * q * sin(phi), s * z};
  double prop[4];
  h_qmul(rot, old, prop);
  double norm = sqrt(prop[0] * prop[0] + prop[1] * prop[1] + prop[2] * prop[2] + prop[3] * prop[3]);
  out[0] = prop[0] / norm;
  out[1] = prop[1] / norm;
  out[2] = prop[2] / norm;
  out[3] = prop[3] / norm;
}

static double h_trace_u1(const double *u, const long *fwd, long sites, long x, int mu, int nu) {
  long xm = fwd[(long)mu * sites + x];
  long xn = fwd[(long)nu * sites + x];
  return cos(u[(long)mu * sites + x] + u[(long)nu * sites + xm]
             - u[(long)mu * sites + xn] - u[(long)nu * sites + x]);
}

static double h_trace_su2(const double *u, const long *fwd, long sites, long x, int mu, int nu) {
  long xm = fwd[(long)mu * sites + x];
  long xn = fwd[(long)nu * sites + x];
  const double *u1 = u + 4L * ((long)mu * sites + x);
  const double *u2 = u + 4L * ((long)nu * sites + xm);
  const double *u3 = u + 4L * ((long)mu * sites + xn);
  const double *u4 = u + 4L * ((long)nu * sites + x);
  double t1[4], i3[4], i4[4], t2[4], res[4];
  h_qmul(u1, u2, t1);
  h_qinv(u3, i3);
  h_qinv(u4, i4);
  h_qmul(i3, i4, t2);
  h_qmul(t1, t2, res);
  return res[0];
}

static double h_hop_u1(const double *u, const double *phi, const long *fwd, long sites, long x, int mu) {
  long xm = fwd[(long)mu * sites + x];
  return cos(u[(long)mu * sites + x] + phi[xm] - phi[x]);
}

static double h_hop_su2(const double *u, const double *phi, const long *fwd, long sites, long x, int mu) {
  long xm = fwd[(long)mu * sites + x];
  double px_inv[4], t1[4], res[4];
  h_qinv(phi + 4L * x, px_inv);
  h_qmul(px_inv, u + 4L * ((long)mu * sites + x), t1);
  h_qmul(t1, phi + 4L * xm, res);
  return res[0];
}

static double h_local_link_u1(const double *u, const double *phi, const long *fwd, const long *bwd,
                              int dims, long sites, long x, int mu, double beta, double kappa) {
  double total = 0.0;
  for (int nu = 0; nu < dims; nu++) {
    if (nu == mu) continue;
    int a = mu < nu ? mu : nu;
    int b = mu < nu ? nu : mu;
    total += beta * (1.0 - h_trace_u1(u, fwd, sites, x, a, b));
    total += beta * (1.0 - h_trace_u1(u, fwd, sites, bwd[(long)nu * sites + x], a, b));
  }
  total -= kappa * h_hop_u1(u, phi, fwd, sites, x, mu);
  return total;
}

static double h_local_link_su2(const double *u, const double *phi, const long *fwd, const long *bwd,
                               int dims, long sites, long x, int mu, double beta, double kappa) {
  double total = 0.0;
  for (int nu = 0; nu < dims; nu++) {
    if (nu == mu) continue;
    int a = mu < nu ? mu : nu;
    int b = mu < nu ? nu : mu;
    total += beta * (1.0 - h_trace_su2(u, fwd, sites, x, a, b));
    total += beta * (1.0 - h_trace_su2(u, fwd, sites, bwd[(long)nu * sites + x], a, b));
  }
  total -= kappa * h_hop_su2(u, phi, fwd, sites, x, mu);
  return total;
}

static double h_local_site_u1(const double *u, const double *phi, const long *fwd, const long *bwd,
                              int dims, long sites, long x, double kappa) {
  double total = 0.0;
  for (int mu = 0; mu < dims; mu++) {
    total -= kappa * h_hop_u1(u, phi, fwd, sites, x, mu);
    total -= kappa * h_hop_u1(u, phi, fwd, sites, bwd[(long)mu * sites + x], mu);
  }
  return total;
}

static double h_local_site_su2(const double *u, const double *phi, const long *fwd, const long *bwd,
                               int dims, long sites, long x, double kappa) {
  double total = 0.0;
  for (int mu = 0; mu < dims; mu++) {
    total -= kappa * h_hop_su2(u, phi, fwd, sites, x, mu);
    total -= kappa * h_hop_su2(u, phi, fwd, sites, bwd[(long)mu * sites + x], mu);
  }
  return total;
}

static void h_sweep_u1(double *u, double *phi, const long *fwd, const long *bwd, int dims, long sites,
                       double beta, double kappa, double delta_u, double delta_phi,
                       long *acc_u, long *acc_phi) {
  for (int mu = 0; mu < dims; mu++) {
    double *row = u + (long)mu * sites;
    for (long x = 0; x < sites; x++) {
      double before = h_local_link_u1(u, phi, fwd, bwd, dims, sites, x, mu, beta, kappa);
      double old = row[x];
      row[x] = old + delta_u * (2.0 * h_uniform01() - 1.0);
      double after = h_local_link_u1(u, phi, fwd, bwd, dims, sites, x, mu, beta, kappa);
      double diff = after - before;
      if (diff <= 0.0 || h_uniform01() < exp(-diff)) {
        (*acc_u)++;
      } else {
        row[x] = old;
      }
    }
  }
  for (long x = 0; x < sites; x++) {
    double before = h_local_site_u1(u, phi, fwd, bwd, dims, sites, x, kappa);
    double old = phi[x];
    phi[x] = old + delta_phi * (2.0 * h_uniform01() - 1.0);
    double after = h_local_site_u1(u, phi, fwd, bwd, dims, sites, x, kappa);
    double diff = after - before;
    if (diff <= 0.0 || h_uniform01() < exp(-diff)) {
      (*acc_phi)++;
    } else {
      phi[x] = old;
    }
  }
}

static void h_sweep_su2(double *u, double *phi, const long *fwd, const long *bwd, int dims, long sites,
                        double beta, double kappa, double delta_u, double delta_phi,
                        long *acc_u, long *acc_phi) {
  for (int mu = 0; mu < dims; mu++) {
    for (long x = 0; x < sites; x++) {
      double *slot = u + 4L * ((long)mu * sites + x);
      double before = h_local_link_su2(u, phi, fwd, bwd, dims, sites, x, mu, beta, kappa);
      double old[4] = {slot[0], slot[1], slot[2], slot[3]};
      h_propose_su2(old, delta_u, slot);
      double after = h_local_link_su2(u, phi, fwd, bwd, dims, sites, x, mu, beta, kappa);
      double diff = after - before;
      if (diff <= 0.0 || h_uniform01() < exp(-diff)) {
        (*acc_u)++;
      } else {
        slot[0] = old[0]; slot[1] = old[1]; slot[2] = old[2]; slot[3] = old[3];
      }
    }
  }
  for (long x = 0; x < sites; x++) {
    double *slot = phi + 4L * x;
    double before = h_local_site_su2(u, phi, fwd, bwd, dims, sites, x, kappa);
    double old[4] = {slot[0], slot[1], slot[2], slot[3]};
    h_propose_su2(old, delta_phi, slot);
    double after = h_local_site_su2(u, phi, fwd, bwd, dims, sites, x, kappa);
    double diff = after - before;
    if (diff <= 0.0 || h_uniform01() < exp(-diff)) {
      (*acc_phi)++;
    } else {
      slot[0] = old[0]; slot[1] = old[1]; slot[2] = old[2]; slot[3] = old[3];
    }
  }
}

void gauge_higgs_run(int mode, int dims, long sites, const long *fwd, const long *bwd,
                     double beta, double kappa, long thermalise, long n_sweeps, uint64_t seed,
                     double *u, double *phi,
                     double *plaquettes, double *link_higgs, double *actions,
                     double *delta_out, long *acc_out) {
  uint64_t seed_state = seed;
  H0 = h_splitmix64(&seed_state);
  H1 = h_splitmix64(&seed_state);
  H2 = h_splitmix64(&seed_state);
  H3 = h_splitmix64(&seed_state);

  double delta_u = 1.0, delta_phi = 1.0;
  long links = (long)dims * sites;
  long done = 0;
  while (done < thermalise) {
    long chunk = thermalise - done;
    if (chunk > 50) chunk = 50;
    long au = 0, ap = 0;
    for (long k = 0; k < chunk; k++) {
      if (mode == 0) h_sweep_u1(u, phi, fwd, bwd, dims, sites, beta, kappa, delta_u, delta_phi, &au, &ap);
      else h_sweep_su2(u, phi, fwd, bwd, dims, sites, beta, kappa, delta_u, delta_phi, &au, &ap);
    }
    double ru = ((double)au / (double)(chunk * links)) / 0.5;
    if (ru < 0.5) ru = 0.5;
    if (ru > 2.0) ru = 2.0;
    delta_u *= ru;
    if (delta_u > M_PI) delta_u = M_PI;

    double rp = ((double)ap / (double)(chunk * sites)) / 0.5;
    if (rp < 0.5) rp = 0.5;
    if (rp > 2.0) rp = 2.0;
    delta_phi *= rp;
    if (delta_phi > M_PI) delta_phi = M_PI;
    done += chunk;
  }

  delta_out[0] = delta_u;
  delta_out[1] = delta_phi;
  long nplanes = (long)dims * (dims - 1) / 2;
  double pcount = (double)(sites * nplanes);
  double lcount = (double)links;
  long total_au = 0, total_ap = 0;

  for (long s = 0; s < n_sweeps; s++) {
    if (mode == 0) h_sweep_u1(u, phi, fwd, bwd, dims, sites, beta, kappa, delta_u, delta_phi, &total_au, &total_ap);
    else h_sweep_su2(u, phi, fwd, bwd, dims, sites, beta, kappa, delta_u, delta_phi, &total_au, &total_ap);

    double psum = 0.0, lsum = 0.0;
    for (long x = 0; x < sites; x++) {
      for (int m = 0; m < dims; m++) {
        lsum += (mode == 0) ? h_hop_u1(u, phi, fwd, sites, x, m) : h_hop_su2(u, phi, fwd, sites, x, m);
        for (int n = m + 1; n < dims; n++) {
          psum += (mode == 0) ? h_trace_u1(u, fwd, sites, x, m, n) : h_trace_su2(u, fwd, sites, x, m, n);
        }
      }
    }
    double pmean = psum / pcount;
    double lmean = lsum / lcount;
    plaquettes[s] = pmean;
    link_higgs[s] = lmean;
    actions[s] = (beta * (pcount - psum) - kappa * lsum) / (double)sites;
  }

  acc_out[0] = total_au;
  acc_out[1] = total_ap;
}
"""

_HIGGS_FN = None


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


def _propose_su2(rng, old, delta):
    u, v, w = rng.uniform(), rng.uniform(), rng.uniform()
    z = 2.0 * v - 1.0
    phi = 2.0 * math.pi * w
    q = math.sqrt(max(0.0, 1.0 - z * z))
    angle = delta * (2.0 * u - 1.0)
    c, s = math.cos(angle), math.sin(angle)
    rot = (c, s * q * math.cos(phi), s * q * math.sin(phi), s * z)
    new = _qmul(rot, old)
    norm = math.sqrt(sum(t * t for t in new))
    return tuple(t / norm for t in new)


def _su3_mul(a, b):
    out = [0.0] * 18
    for i in range(3):
        for j in range(3):
            sr = si = 0.0
            for k in range(3):
                ar, ai = a[2 * (3 * i + k)], a[2 * (3 * i + k) + 1]
                br, bi = b[2 * (3 * k + j)], b[2 * (3 * k + j) + 1]
                sr += ar * br - ai * bi
                si += ar * bi + ai * br
            out[2 * (3 * i + j)] = sr
            out[2 * (3 * i + j) + 1] = si
    return tuple(out)


def _su3_dag(a):
    out = [0.0] * 18
    for i in range(3):
        for j in range(3):
            out[2 * (3 * i + j)] = a[2 * (3 * j + i)]
            out[2 * (3 * i + j) + 1] = -a[2 * (3 * j + i) + 1]
    return tuple(out)


def _su3_re_trace_mul(a, b):
    s = 0.0
    for i in range(3):
        for j in range(3):
            ar, ai = a[2 * (3 * i + j)], a[2 * (3 * i + j) + 1]
            br, bi = b[2 * (3 * j + i)], b[2 * (3 * j + i) + 1]
            s += ar * br - ai * bi
    return s / 3.0


def _su3_reunitarize(m):
    """Project a 3x3 complex matrix (18 floats) back onto SU(3) by Gram-Schmidt and conjugate cross product."""
    v = list(m)
    inv0 = 1.0 / math.sqrt(sum(v[j] * v[j] for j in range(6)))
    for j in range(6):
        v[j] *= inv0
    dr = di = 0.0
    for j in range(3):
        r0r, r0i = v[2 * j], v[2 * j + 1]
        r1r, r1i = v[6 + 2 * j], v[6 + 2 * j + 1]
        dr += r0r * r1r + r0i * r1i
        di += r0r * r1i - r0i * r1r
    for j in range(3):
        r0r, r0i = v[2 * j], v[2 * j + 1]
        v[6 + 2 * j] -= dr * r0r - di * r0i
        v[6 + 2 * j + 1] -= dr * r0i + di * r0r
    inv1 = 1.0 / math.sqrt(sum(v[6 + j] * v[6 + j] for j in range(6)))
    for j in range(6):
        v[6 + j] *= inv1
    for c in range(3):
        a, b = (c + 1) % 3, (c + 2) % 3
        a0r, a0i = v[2 * a], v[2 * a + 1]
        b0r, b0i = v[2 * b], v[2 * b + 1]
        a1r, a1i = v[6 + 2 * a], v[6 + 2 * a + 1]
        b1r, b1i = v[6 + 2 * b], v[6 + 2 * b + 1]
        xr = (a0r * b1r - a0i * b1i) - (b0r * a1r - b0i * a1i)
        xi = (a0r * b1i + a0i * b1r) - (b0r * a1i + b0i * a1r)
        v[12 + 2 * c] = xr
        v[12 + 2 * c + 1] = -xi
    inv2 = 1.0 / math.sqrt(sum(v[12 + j] * v[12 + j] for j in range(6)))
    for j in range(6):
        v[12 + j] *= inv2
    return tuple(v)


def su3_unitarity_error(u):
    """Maximum entrywise magnitude of U^dagger U - I for an 18-float SU(3) matrix."""
    prod = _su3_mul(_su3_dag(u), u)
    err = 0.0
    for i in range(3):
        for j in range(3):
            re = prod[2 * (3 * i + j)] - (1.0 if i == j else 0.0)
            im = prod[2 * (3 * i + j) + 1]
            err = max(err, math.hypot(re, im))
    return err


def su3_det(u):
    """Complex determinant of an 18-float 3x3 matrix."""
    c = [complex(u[2 * k], u[2 * k + 1]) for k in range(9)]
    return (
        c[0] * (c[4] * c[8] - c[5] * c[7])
        - c[1] * (c[3] * c[8] - c[5] * c[6])
        + c[2] * (c[3] * c[7] - c[4] * c[6])
    )


def _compile_kernel(expr):
    """Compile the plaquette action expression and sweep loops into a cached C99 shared library."""
    action_expr = c_expr(expr, lambda _: "p")
    source = _C_KERNEL.replace("%(action_expr)s", action_expr)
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


def _compile_higgs_kernel():
    """Compile the coupled Wilson-Higgs sweep kernel into a cached C99 shared library."""
    global _HIGGS_FN
    if _HIGGS_FN is None:
        lib = build_float_library(_C_HIGGS_KERNEL)
        fn = lib.gauge_higgs_run
        fn.argtypes = [
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_long,
            ctypes.POINTER(ctypes.c_long),
            ctypes.POINTER(ctypes.c_long),
            ctypes.c_double,
            ctypes.c_double,
            ctypes.c_long,
            ctypes.c_long,
            ctypes.c_uint64,
            ctypes.POINTER(ctypes.c_double),
            ctypes.POINTER(ctypes.c_double),
            ctypes.POINTER(ctypes.c_double),
            ctypes.POINTER(ctypes.c_double),
            ctypes.POINTER(ctypes.c_double),
            ctypes.POINTER(ctypes.c_double),
            ctypes.POINTER(ctypes.c_long),
        ]
        fn.restype = None
        _HIGGS_FN = fn
    return _HIGGS_FN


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
            raise FieldWorldError("A10.44", f"a lattice gauge field needs two axes or more (got {dims})")
        if sweeps < 100 or thermalise < 0:  # A10.39: a run of measured sweeps after its thermalisation
            raise FieldWorldError("A10.39", f"an ensemble measures at least 100 sweeps (got {sweeps})")
        self.N = None
        if group.startswith("z") and group[1:].isdigit() and int(group[1:]) >= 2:
            self.N = int(group[1:])
        elif group not in GROUPS:  # A10.44: the groups the code supports
            raise FieldWorldError(
                "A10.44",
                f"the gauge groups are u1, zN (N >= 2), su2 and su3 (got {group!r})",
            )
        found = S.variables(density)
        if not found <= {PLAQUETTE}:  # A10.44: the action is a function of the plaquette's trace alone
            raise FieldWorldError(
                "A10.44",
                f"a gauge action reads NAME.plaquette alone (unexpected {sorted(found - {PLAQUETTE})})",
            )
        self.side, self.dims, self.group, self.name, self.link = side, dims, group, name, link
        self.sites = side ** dims
        self._weighted_expr = S.multiply(S.number(weight), density)
        self.term = _py(self._weighted_expr)
        self.n_sweeps, self.thermalise, self.seed = int(sweeps), int(thermalise), int(seed)
        self.use_c = bool(use_c)
        self.backend = "python"
        self.random = _Random(self.seed)
        if group == "su3":
            unit = SU3_ID
        elif group == "su2":
            unit = (1.0, 0.0, 0.0, 0.0)
        else:
            unit = 0.0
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
        if self.group == "su3":
            t1 = _su3_mul(U[mu][x], U[nu][xm])
            t2 = _su3_mul(U[nu][x], U[mu][xn])
            return math.fsum(a * b for a, b in zip(t1, t2)) / 3.0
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

    def _su3_staple_matrices(self, x, mu):
        """Return the 2 (d - 1) SU(3) staple matrices W such that Re tr(U_mu(x) W) / 3 gives each touching plaquette."""
        U = self.U
        xm = self.shift(x, mu)
        staples = []
        for nu in range(self.dims):
            if nu == mu:
                continue
            xn = self.shift(x, nu)
            staples.append(_su3_mul(U[nu][xm], _su3_dag(_su3_mul(U[nu][x], U[mu][xn]))))
            xmn = self.shift(x, nu, -1)
            xmnm = self.shift(xmn, mu)
            staples.append(_su3_mul(_su3_dag(_su3_mul(U[mu][xmn], U[nu][xmnm])), U[nu][xmn]))
        return staples

    def action(self):
        return math.fsum(self._s(self.trace(x, m, n)) for x in range(self.sites) for m, n in self.planes)

    def _propose(self, old, delta):
        r = self.random
        if self.group == "su2":
            return _propose_su2(r, old, delta)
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

    def _sweep_su3(self, delta):
        """Cabibbo-Marinari sweep across embedded SU(2) subgroups (0, 1), (0, 2) and (1, 2) with re-unitarization."""
        accepted = 0
        rng = self.random
        for mu in range(self.dims):
            row = self.U[mu]
            for x in range(self.sites):
                staples = self._su3_staple_matrices(x, mu)
                cur = list(row[x])
                before = math.fsum(self._s(_su3_re_trace_mul(cur, w)) for w in staples)
                for a, b in _SU3_SUBGROUPS:
                    ru, rv, rw = rng.uniform(), rng.uniform(), rng.uniform()
                    z = 2.0 * rv - 1.0
                    phi = 2.0 * math.pi * rw
                    q = math.sqrt(max(0.0, 1.0 - z * z))
                    angle = delta * (2.0 * ru - 1.0)
                    c, s = math.cos(angle), math.sin(angle)
                    a0, a1, a2, a3 = c, s * q * math.cos(phi), s * q * math.sin(phi), s * z
                    prop = cur.copy()
                    for j in range(3):
                        ia = 2 * (3 * a + j)
                        ib = 2 * (3 * b + j)
                        uar, uai = cur[ia], cur[ia + 1]
                        ubr, ubi = cur[ib], cur[ib + 1]
                        prop[ia] = (a0 * uar - a3 * uai) + (a2 * ubr - a1 * ubi)
                        prop[ia + 1] = (a0 * uai + a3 * uar) + (a2 * ubi + a1 * ubr)
                        prop[ib] = (-a2 * uar - a1 * uai) + (a0 * ubr + a3 * ubi)
                        prop[ib + 1] = (-a2 * uai + a1 * uar) + (a0 * ubi - a3 * ubr)
                    after = math.fsum(self._s(_su3_re_trace_mul(prop, w)) for w in staples)
                    change = after - before
                    if change <= 0.0 or rng.uniform() < math.exp(-change):
                        cur = prop
                        before = after
                        accepted += 1
                row[x] = _su3_reunitarize(cur)
        return accepted

    def sweep(self, delta, measure=False):
        """One sweep over the links, Metropolis, Cabibbo-Marinari or heat-bath (A10.44); returns accepted updates."""
        if self.group == "su3":
            return self._sweep_su3(delta)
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
        if self.N is not None:
            mode = 1
        elif self.group == "su2":
            mode = 2
        elif self.group == "su3":
            mode = 3
        else:
            mode = 0
        zn = self.N or 0
        links = self.dims * self.sites
        proposals = 3 * links if mode == 3 else links
        fwd = (ctypes.c_long * links)(
            *(self.shift(x, mu, 1) for mu in range(self.dims) for x in range(self.sites))
        )
        bwd = (ctypes.c_long * links)(
            *(self.shift(x, mu, -1) for mu in range(self.dims) for x in range(self.sites))
        )
        if mode == 2:
            flat = [c for mu in range(self.dims) for q in self.U[mu] for c in q]
            u_buf = (ctypes.c_double * (4 * links))(*flat)
        elif mode == 3:
            flat = [c for mu in range(self.dims) for m in self.U[mu] for c in m]
            u_buf = (ctypes.c_double * (18 * links))(*flat)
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
            raise MemoryError("gauge_run failed to allocate scratch buffers")

        if mode == 2:
            for mu in range(self.dims):
                base = 4 * mu * self.sites
                self.U[mu] = [
                    (u_buf[base + 4 * x], u_buf[base + 4 * x + 1], u_buf[base + 4 * x + 2], u_buf[base + 4 * x + 3])
                    for x in range(self.sites)
                ]
        elif mode == 3:
            for mu in range(self.dims):
                base = 18 * mu * self.sites
                self.U[mu] = [
                    tuple(u_buf[base + 18 * x + k] for k in range(18))
                    for x in range(self.sites)
                ]
        else:
            for mu in range(self.dims):
                base = mu * self.sites
                self.U[mu] = [u_buf[base + x] for x in range(self.sites)]

        self.delta = float(delta_out.value)
        self.plaquettes = list(plaq_buf)
        self.actions = list(act_buf)
        self.acceptance = acc / (self.n_sweeps * proposals)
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
        proposals = 3 * links if self.group == "su3" else links
        delta = 1.0
        done = 0
        while done < self.thermalise:
            n = min(50, self.thermalise - done)
            acc = sum(self.sweep(delta) for _ in range(n))
            if self.N is None:
                delta = min(math.pi, delta * min(2.0, max(0.5, acc / (n * proposals) / 0.5)))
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
        self.acceptance = acc / (self.n_sweeps * proposals)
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
        from mathematics.core.quantity import Dimension, Quantity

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


class GaugeHiggsEnsemble:
    """Coupled site Higgs and link gauge fields sampled with the Wilson-Higgs Euclidean action.

    Action: S_E = beta sum_plaquettes (1 - P) - kappa sum_{x,mu} Re tr(phi(x)^dagger U_mu(x) phi(x + mu)) / n.
    Supports `u1` (angles on sites and links) and `su2` (unit quaternions on sites and links) (A10.39, A10.40, A10.44).
    """

    method = "metropolis"

    def __init__(
        self,
        side,
        dims,
        group,
        beta,
        kappa,
        sweeps,
        thermalise,
        seed=1,
        name="the lattice gauge-Higgs field",
        *,
        use_c=True,
    ):
        if dims < 2:  # A10.44: a plaquette needs two axes
            raise FieldWorldError("A10.44", f"a lattice gauge-Higgs field needs two axes or more (got {dims})")
        if sweeps < 100 or thermalise < 0:  # A10.39: a run of measured sweeps after its thermalisation
            raise FieldWorldError("A10.39", f"an ensemble measures at least 100 sweeps (got {sweeps})")
        if group not in HIGGS_GROUPS:  # A10.44: the gauge-Higgs groups supported
            raise FieldWorldError("A10.44", f"the gauge-Higgs groups are u1 and su2 (got {group!r})")
        self.side, self.dims, self.group, self.name = int(side), int(dims), group, name
        self.beta, self.kappa = float(beta), float(kappa)
        self.sites = self.side ** self.dims
        self.n_sweeps, self.thermalise, self.seed = int(sweeps), int(thermalise), int(seed)
        self.use_c = bool(use_c)
        self.backend = "python"
        self.random = _Random(self.seed)
        unit = (1.0, 0.0, 0.0, 0.0) if group == "su2" else 0.0
        self.U = [[unit] * self.sites for _ in range(self.dims)]
        self.phi = [unit] * self.sites
        self.planes = [(m, n) for m in range(self.dims) for n in range(m + 1, self.dims)]
        self.done = False
        self.bodies, self.components = [], ["U", "phi"]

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
        """Normalized plaquette trace Re tr U_p / n at site x in plane (mu, nu)."""
        U = self.U
        xm, xn = self.shift(x, mu), self.shift(x, nu)
        if self.group == "su2":
            p = _qmul(_qmul(U[mu][x], U[nu][xm]), _qmul(_qinv(U[mu][xn]), _qinv(U[nu][x])))
            return p[0]
        return math.cos(U[mu][x] + U[nu][xm] - U[mu][xn] - U[nu][x])

    def link_higgs_trace(self, x, mu):
        """Gauge-invariant hopping trace Re tr(phi(x)^dagger U_mu(x) phi(x + mu)) / n on link (x, mu)."""
        xm = self.shift(x, mu)
        if self.group == "su2":
            prod = _qmul(_qmul(_qinv(self.phi[x]), self.U[mu][x]), self.phi[xm])
            return prod[0]
        return math.cos(self.U[mu][x] + self.phi[xm] - self.phi[x])

    def _local_link_action(self, x, mu):
        total = 0.0
        for nu in range(self.dims):
            if nu == mu:
                continue
            a, b = (mu, nu) if mu < nu else (nu, mu)
            total += self.beta * (1.0 - self.trace(x, a, b))
            total += self.beta * (1.0 - self.trace(self.shift(x, nu, -1), a, b))
        return total - self.kappa * self.link_higgs_trace(x, mu)

    def _local_site_action(self, x):
        total = 0.0
        for mu in range(self.dims):
            total -= self.kappa * self.link_higgs_trace(x, mu)
            total -= self.kappa * self.link_higgs_trace(self.shift(x, mu, -1), mu)
        return total

    def _propose(self, old, delta):
        if self.group == "su2":
            return _propose_su2(self.random, old, delta)
        return old + delta * (2.0 * self.random.uniform() - 1.0)

    def sweep(self, delta_u, delta_phi):
        """One joint Metropolis sweep over all links and all site Higgs fields; returns (acc_u, acc_phi)."""
        acc_u = 0
        for mu in range(self.dims):
            row = self.U[mu]
            for x in range(self.sites):
                before = self._local_link_action(x, mu)
                old = row[x]
                row[x] = self._propose(old, delta_u)
                after = self._local_link_action(x, mu)
                diff = after - before
                if diff <= 0.0 or self.random.uniform() < math.exp(-diff):
                    acc_u += 1
                else:
                    row[x] = old
        acc_phi = 0
        for x in range(self.sites):
            before = self._local_site_action(x)
            old = self.phi[x]
            self.phi[x] = self._propose(old, delta_phi)
            after = self._local_site_action(x)
            diff = after - before
            if diff <= 0.0 or self.random.uniform() < math.exp(-diff):
                acc_phi += 1
            else:
                self.phi[x] = old
        return acc_u, acc_phi

    def _run_c(self):
        fn = _compile_higgs_kernel()
        mode = 1 if self.group == "su2" else 0
        links = self.dims * self.sites
        fwd = (ctypes.c_long * links)(
            *(self.shift(x, mu, 1) for mu in range(self.dims) for x in range(self.sites))
        )
        bwd = (ctypes.c_long * links)(
            *(self.shift(x, mu, -1) for mu in range(self.dims) for x in range(self.sites))
        )
        if mode == 1:
            u_buf = (ctypes.c_double * (4 * links))(
                *(c for mu in range(self.dims) for q in self.U[mu] for c in q)
            )
            phi_buf = (ctypes.c_double * (4 * self.sites))(*(c for q in self.phi for c in q))
        else:
            u_buf = (ctypes.c_double * links)(
                *(float(v) for mu in range(self.dims) for v in self.U[mu])
            )
            phi_buf = (ctypes.c_double * self.sites)(*(float(v) for v in self.phi))
        plaq_buf = (ctypes.c_double * self.n_sweeps)()
        higgs_buf = (ctypes.c_double * self.n_sweeps)()
        act_buf = (ctypes.c_double * self.n_sweeps)()
        delta_out = (ctypes.c_double * 2)()
        acc_out = (ctypes.c_long * 2)()

        fn(
            mode,
            self.dims,
            self.sites,
            fwd,
            bwd,
            self.beta,
            self.kappa,
            self.thermalise,
            self.n_sweeps,
            self.seed & MASK,
            u_buf,
            phi_buf,
            plaq_buf,
            higgs_buf,
            act_buf,
            delta_out,
            acc_out,
        )

        if mode == 1:
            for mu in range(self.dims):
                base = 4 * mu * self.sites
                self.U[mu] = [
                    (u_buf[base + 4 * x], u_buf[base + 4 * x + 1], u_buf[base + 4 * x + 2], u_buf[base + 4 * x + 3])
                    for x in range(self.sites)
                ]
            self.phi = [
                (phi_buf[4 * x], phi_buf[4 * x + 1], phi_buf[4 * x + 2], phi_buf[4 * x + 3])
                for x in range(self.sites)
            ]
        else:
            for mu in range(self.dims):
                base = mu * self.sites
                self.U[mu] = [u_buf[base + x] for x in range(self.sites)]
            self.phi = [phi_buf[x] for x in range(self.sites)]

        self.delta_u = float(delta_out[0])
        self.delta_phi = float(delta_out[1])
        self.plaquettes = list(plaq_buf)
        self.link_higgs = list(higgs_buf)
        self.actions = list(act_buf)
        self.acceptance = acc_out[0] / (self.n_sweeps * links)
        self.higgs_acceptance = acc_out[1] / (self.n_sweeps * self.sites)
        self.backend = "c99"
        self.done = True

    def run(self):
        """Thermalise link and site step sizes toward acceptance 0.5, then measure each sweep (A10.39, A10.44)."""
        if self.use_c:
            try:
                self._run_c()
                return
            except (OSError, RuntimeError):
                pass

        links = self.dims * self.sites
        delta_u, delta_phi = 1.0, 1.0
        done = 0
        while done < self.thermalise:
            n = min(50, self.thermalise - done)
            au = ap = 0
            for _ in range(n):
                du, dp = self.sweep(delta_u, delta_phi)
                au += du
                ap += dp
            delta_u = min(math.pi, delta_u * min(2.0, max(0.5, au / (n * links) / 0.5)))
            delta_phi = min(math.pi, delta_phi * min(2.0, max(0.5, ap / (n * self.sites) / 0.5)))
            done += n
        self.delta_u, self.delta_phi = delta_u, delta_phi
        pcount = self.sites * len(self.planes)
        self.plaquettes, self.link_higgs, self.actions = [], [], []
        total_au = total_ap = 0
        for _ in range(self.n_sweeps):
            du, dp = self.sweep(delta_u, delta_phi)
            total_au += du
            total_ap += dp
            psum = math.fsum(self.trace(x, m, n) for x in range(self.sites) for m, n in self.planes)
            lsum = math.fsum(self.link_higgs_trace(x, m) for x in range(self.sites) for m in range(self.dims))
            self.plaquettes.append(psum / pcount)
            self.link_higgs.append(lsum / links)
            self.actions.append((self.beta * (pcount - psum) - self.kappa * lsum) / self.sites)
        self.acceptance = total_au / (self.n_sweeps * links)
        self.higgs_acceptance = total_ap / (self.n_sweeps * self.sites)
        self.backend = "python"
        self.done = True

    def estimate(self, series):
        """Return mean and Sokal uncertainty sqrt(2 tau_int var / n) (A10.40)."""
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
        """Return Quantity with Sokal uncertainty for `plaquette`, `link_higgs`, or `action` (A10.40)."""
        from mathematics.core.quantity import Dimension, Quantity

        if not self.done:
            self.run()
        table = {"plaquette": self.plaquettes, "link_higgs": self.link_higgs, "action": self.actions}
        series = table.get(member)
        if series is None:
            return None
        e = self.estimate(series)
        return Quantity(e.mean, Dimension(), e.error)

    def attach(self, step):
        return self

    def advance(self, t):
        if not self.done:
            self.run()


def build(text):
    """A GaugeEnsemble from a world of the language's rows: a periodic grid, one `gauge` row and its `euclidean` rows."""
    from simulation.solvers import action_ir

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
