"""A black hole seen from raw null geodesics: the shadow, the photon ring and the lensed disk, from the metric alone.

The world (`World`) names a Kerr-Newman metric (Schwarzschild for a = q = 0) in Kerr-Schild coordinates, a thin disk
of Novikov and Thorne between the ISCO and an outer radius, a sky of black-body stars and a camera that falls freely
on a timelike geodesic. Each pixel's colour is computed from these alone:

1. The camera. Its geodesic is integrated by the emitted rates of Hamilton's equations (rule 5 of spacetime.py) in
   proper time. At each frame its 4-velocity u and the metric there give an orthonormal tetrad (Gram-Schmidt in g):
   e1 along the static observer's look toward the hole as the moving camera sees it (so the frame follows the hole
   through the aberration of the camera's speed, 0.13 c at 60 M), e2 toward the spin axis, e3 to the right.
2. The rays. A pixel looks along n = (e1 + alpha e3 + beta e2)/|...|; the light that reaches it has k = u - n (null,
   k . u = -1). The ray is traced backward, p = -k, by the same emitted rates with Dormand-Prince 5(4) and a relative
   tolerance `rtol` a step; it ends at the horizon (r < r_+ + 0.01 M), on the disk (z changes sign with r_isco <= r
   <= r_out, placed by bisection of an RK4 sub-step), or far away (r > r_esc).
3. The disk. The gas moves on prograde circular geodesics, u_em = u^t (1, -Omega y, Omega x, 0) with Omega(r) from
   the metric (circular.orbit_functions). Its face is a black body at T(r) from the Novikov-Thorne flux
   (disk.temperature_table), times (1 + delta)^(1/4) where delta is the world's flux pattern: modes born at given
   times, sheared by the disk's own Omega(r), each living a few orbits. The observed specific intensity is
   I_nu = g^3 I_nu,em(nu/g) = B_nu(g T) exactly (Liouville: I_nu/nu^3 is constant along a ray), with
   g = (k . u_cam)/(k . u_em) = 1 / (p . u_em): the gravitational redshift and the Doppler shift in one number.
4. The sky. Stars are black bodies at their own temperatures, each a small disc of given angular radius (a Gaussian
   of width sigma) on the celestial sphere; their light reaches the camera shifted by g = 1 / p_0 (a static source at
   infinity), and lensing keeps their surface brightness (Liouville again), so a magnified star covers more of the
   sky at the same surface brightness.
5. Colour. B_lambda(T) integrated against the CIE 1931 2-degree colour matching functions (the multi-lobe fit of Wyman,
   Sloan and Shirley 2013, JCGT 2(2)), to XYZ, then linear sRGB (IEC 61966-2-1 matrix). One exposure holds for the
   whole film; the tone curve is Reinhard's (2002) on luminance, which keeps the hue.

Units: G = c = M = 1 (lengths in G M / c^2); the image is the same for every mass at the same a / M, and the
temperature scale (the accretion rate) is fixed by the hottest ring's t_peak.

Idealizations, each with its limit: the disk is thin and opaque (its thickness h/r ~ 0.01 at these rates); the gas
inside the ISCO is transparent (it falls in within one orbit); the face emits isotropically (no limb darkening,
which would dim the edge-on disk by up to 40 per cent, Chandrasekhar 1950); the sky is at r_esc = 5000 M, so a ray's
remaining bend, 2 M / r_esc = 4e-4 rad, is left out.

Derivation: docs/notes/tier_notes/tier15b.md, "A black hole from raw geodesics".
"""

from __future__ import annotations

import math
import os
import subprocess
from dataclasses import dataclass, field

from physics.relativity.general import circular, disk, solutions
from mathematics.analysis import symbolic as S
from simulation.language.codegen import emit_targets
from simulation.language.codegen.emit import hamilton_program, metric_program

H_PLANCK, C_LIGHT, K_BOLTZMANN = 6.62607015e-34, 299792458.0, 1.380649e-23  # exact (SI 2019)


@dataclass
class World:
    """The showcase world: every number the image depends on."""

    spin: float = 0.0  # a / M
    charge: float = 0.0  # q / M
    disk_outer: float = 20.0  # M
    t_peak: float = 5500.0  # K, the hottest ring in its own frame
    camera_radius: float = 60.0  # M
    camera_inclination: float = 25.0  # degrees, the camera orbit's plane to the disk's plane
    camera_phase: float = -60.0  # degrees, the camera's start on its orbit
    fov: float = 38.0  # degrees, horizontal
    width: int = 640
    height: int = 360
    supersample: int = 2  # rays per pixel along each axis
    rtol: float = 1e-8
    frames: int = 300
    dtau: float = 3.2  # M of the camera's proper time between frames
    stars: int = 4000
    star_sigma: float = 0.0025  # rad, the angular radius of a star's disc
    seed: int = 20261225
    pattern_modes: int = 48
    pattern_amplitude: float = 0.35
    r_escape: float = 5000.0
    max_steps: int = 40000
    extra: dict = field(default_factory=dict)

    def metric(self):
        return solutions.kerr_schild(1.0, self.spin, self.charge)

    def horizon(self):
        return solutions.horizon(1.0, self.spin, self.charge)

    def isco(self):
        if self.charge:
            raise ValueError("the ISCO of Kerr-Newman comes from circular.isco; Bardeen's formula holds for q = 0")
        return solutions.isco(1.0, self.spin)


# ---- the world's tables --------------------------------------------------------------------------------------------


def _cmf(lam):
    """CIE 1931 2-degree x, y, z at wavelength lam in nm (Wyman, Sloan and Shirley 2013, eq. 2, multi-lobe)."""

    def g(mu, s1, s2):
        s = s1 if lam < mu else s2
        return math.exp(-0.5 * ((lam - mu) / s) ** 2)

    x = 1.056 * g(599.8, 37.9, 31.0) + 0.362 * g(442.0, 16.0, 26.7) - 0.065 * g(501.1, 20.4, 26.2)
    y = 0.821 * g(568.8, 46.9, 40.5) + 0.286 * g(530.9, 16.3, 31.1)
    z = 1.217 * g(437.0, 11.8, 36.0) + 0.681 * g(459.0, 26.0, 13.8)
    return x, y, z


def blackbody_rgb(t):
    """Linear sRGB of B_lambda(T) integrated over 360-830 nm in 1 nm steps against the CIE functions (W m^-2 sr^-1
    weighted; the scale is the exposure's)."""
    if t <= 0.0:
        return (0.0, 0.0, 0.0)
    X = Y = Z = 0.0
    for nm in range(360, 831):
        lam = nm * 1e-9
        arg = H_PLANCK * C_LIGHT / (lam * K_BOLTZMANN * t)
        if arg > 700:
            continue
        b = 2 * H_PLANCK * C_LIGHT ** 2 / lam ** 5 / math.expm1(arg) * 1e-9
        x, y, z = _cmf(nm)
        X, Y, Z = X + b * x, Y + b * y, Z + b * z
    r = 3.2406 * X - 1.5372 * Y - 0.4986 * Z
    gg = -0.9689 * X + 1.8758 * Y + 0.0415 * Z
    bb = 0.0557 * X - 0.2040 * Y + 1.0570 * Z
    return (max(r, 0.0), max(gg, 0.0), max(bb, 0.0))


class Rng:
    """The world's own generator: a 64-bit linear congruential sequence (Knuth, MMIX constants), so the sky and the
    flux pattern are fixed by the seed."""

    def __init__(self, seed):
        self.s = seed & 0xFFFFFFFFFFFFFFFF

    def uniform(self):
        self.s = (6364136223846793005 * self.s + 1442695040888963407) & 0xFFFFFFFFFFFFFFFF
        return (self.s >> 11) / float(1 << 53)


def star_catalog(world):
    """[(x, y, z, dilution, T)]: directions uniform on the sphere, temperatures log-uniform 2800-30000 K, and a
    dilution (the star's own solid angle over its disc's 2 pi sigma^2) with a power-law spread of brightness."""
    rng = Rng(world.seed)
    out = []
    for _ in range(world.stars):
        z = 2 * rng.uniform() - 1
        ph = 2 * math.pi * rng.uniform()
        s = math.sqrt(max(0.0, 1 - z * z))
        t = 2800.0 * (30000.0 / 2800.0) ** rng.uniform()
        dil = 0.05 * rng.uniform() ** 6  # few bright, many faint
        out.append((s * math.cos(ph), s * math.sin(ph), z, dil, t))
    return out


def pattern_modes(world, span):
    """[(m, kappa, psi, amplitude, t_birth, lifetime, ln r_centre, ln r_width)] of the disk's flux pattern: births
    spread over the film's coordinate-time span and one lifetime before it."""
    rng = Rng(world.seed + 1)
    out = []
    for _ in range(world.pattern_modes):
        m = 1 + int(6 * rng.uniform())
        kappa = -8 + 16 * rng.uniform()
        psi = 2 * math.pi * rng.uniform()
        amp = world.pattern_amplitude * (0.4 + 0.6 * rng.uniform())
        life = 120.0 + 160.0 * rng.uniform()
        birth = -life + (span + 2 * life) * rng.uniform()
        rc = math.log(world.isco() * 1.1) + (math.log(world.disk_outer) - math.log(world.isco() * 1.1)) * rng.uniform()
        out.append((m, kappa, psi, amp, birth, life, rc, 0.25 + 0.35 * rng.uniform()))
    return out


def _bl_metric(world):
    return solutions.kerr(1.0, world.spin, world.charge)


def disk_tables(world, points=2000):
    """(r grid, T(r), Omega(r)) of the disk, and the trapezoid's estimate of T's relative error."""
    r_in = world.isco()
    table, err = disk.temperature_table(_bl_metric(world), r_in, world.disk_outer, world.t_peak, points)
    om, _, _ = circular.orbit_functions(_bl_metric(world))
    omegas = [S.evaluate(om, {"r": r}) for r, _ in table]
    return [r for r, _ in table], [t for _, t in table], omegas, err


# ---- the C source ----------------------------------------------------------------------------------------------------


def _array(name, rows, ctype="double"):
    flat = [v for row in rows for v in (row if isinstance(row, (list, tuple)) else (row,))]
    body = ",".join(repr(float(v)) for v in flat)
    return f"static const {ctype} {name}[{len(flat)}] = {{{body}}};\n"


def c_source(world):
    metric = world.metric()
    rates = emit_targets.c_float_function("rates", hamilton_program(metric))
    gmet = emit_targets.c_float_function("gmet", metric_program(metric))
    rs, ts, oms, _ = disk_tables(world)
    span = world.frames * world.dtau * 1.2
    stars = star_catalog(world)
    nz, nphi = 90, 180
    bins = [[] for _ in range(nz * nphi)]
    for k, (x, y, z, _, _) in enumerate(stars):
        iz = min(nz - 1, int((z + 1) / 2 * nz))
        ip = min(nphi - 1, int((math.atan2(y, x) + math.pi) / (2 * math.pi) * nphi))
        bins[iz * nphi + ip].append(k)
    start, order = [], []
    for b in bins:
        start.append(len(order))
        order.extend(b)
    start.append(len(order))
    lt0, lt1, nb = math.log(300.0), math.log(2.0e5), 600
    bb = [blackbody_rgb(math.exp(lt0 + (lt1 - lt0) * k / (nb - 1))) for k in range(nb)]
    star_rgb = []
    for x, y, z, dil, t in stars:
        star_rgb.append((x, y, z, dil, t))
    params = f"""
#define A_SPIN {world.spin!r}
#define Q_CHG {world.charge!r}
#define R_HOR {world.horizon()!r}
#define R_IN {rs[0]!r}
#define R_OUT {rs[-1]!r}
#define NR {len(rs)}
#define R_ESC {world.r_escape!r}
#define NB {nb}
#define LT0 {lt0!r}
#define LT1 {lt1!r}
#define NS {len(stars)}
#define NZ {nz}
#define NPHI {nphi}
#define SIG {world.star_sigma!r}
#define NM {world.pattern_modes}
#define RTOL {world.rtol!r}
#define MAXSTEPS {world.max_steps}
"""
    tables = (_array("TTAB", ts) + _array("OMTAB", oms) + _array("BB", bb) + _array("STAR", star_rgb)
              + f"static const int SBIN[{len(start)}] = {{{','.join(map(str, start))}}};\n"
              + f"static const int SORD[{max(1, len(order))}] = {{{','.join(map(str, order or [0]))}}};\n"
              + _array("MODE", pattern_modes(world, span)))
    return ("#include <math.h>\n#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\n" + params + tables
            + rates + "\n" + gmet + "\n" + RENDER_C)


RENDER_C = r"""
static double kr(const double *y) {  /* Kerr-Schild r from x, y, z */
  double w = y[1]*y[1] + y[2]*y[2] + y[3]*y[3] - A_SPIN*A_SPIN;
  return sqrt(0.5 * (w + sqrt(w*w + 4.0*A_SPIN*A_SPIN*y[3]*y[3]))); }
static double lerp_tab(const double *tab, double r) {
  double s = (r - R_IN) / (R_OUT - R_IN) * (NR - 1); int k = (int)s; if (k < 0) k = 0; if (k > NR - 2) k = NR - 2;
  s -= k; return tab[k] * (1 - s) + tab[k + 1] * s; }
static void bbrgb(double t, double w, double *col) {
  double s, lt; int k;
  if (t <= 300.0) return;
  lt = log(t); s = (lt - LT0) / (LT1 - LT0) * (NB - 1); k = (int)s; if (k > NB - 2) { k = NB - 2; s = k + 1; }
  s -= k;
  for (int c = 0; c < 3; c++) col[c] += w * (BB[3*k + c] * (1 - s) + BB[3*(k+1) + c] * s); }
static double pattern(double r, double ph, double t) {
  double d = 0.0, lr = log(r), om = lerp_tab(OMTAB, r);
  for (int k = 0; k < NM; k++) {
    const double *m = MODE + 8*k; double age = (t - m[4]) / m[5], rr = (lr - m[6]) / m[7];
    if (fabs(age) > 3.0 || fabs(rr) > 3.0) continue;
    d += m[3] * exp(-age*age - 0.5*rr*rr) * cos(m[0] * (ph - om * (t - m[4])) + m[1] * lr + m[2]); }
  return d < -0.9 ? -0.9 : d; }
static double dotg(const double *g, const double *a, const double *b) {
  double s = 0; for (int i = 0; i < 4; i++) for (int j = 0; j < 4; j++) s += g[4*i+j] * a[i] * b[j]; return s; }
static void rk4(const double *y, double h, double *out) {
  double k1[8], k2[8], k3[8], k4[8], t[8]; int j;
  rates(y, k1); for (j = 0; j < 8; j++) t[j] = y[j] + 0.5*h*k1[j];
  rates(t, k2); for (j = 0; j < 8; j++) t[j] = y[j] + 0.5*h*k2[j];
  rates(t, k3); for (j = 0; j < 8; j++) t[j] = y[j] + h*k3[j];
  rates(t, k4); for (j = 0; j < 8; j++) out[j] = y[j] + h/6.0*(k1[j] + 2*k2[j] + 2*k3[j] + k4[j]); }
static const double DA[7][6] = {{0}, {1.0/5}, {3.0/40, 9.0/40}, {44.0/45, -56.0/15, 32.0/9},
  {19372.0/6561, -25360.0/2187, 64448.0/6561, -212.0/729},
  {9017.0/3168, -355.0/33, 46732.0/5247, 49.0/176, -5103.0/18656},
  {35.0/384, 0.0, 500.0/1113, 125.0/192, -2187.0/6784, 11.0/84}};
static const double DE[7] = {71.0/57600, 0.0, -71.0/16695, 71.0/1920, -17253.0/339200, 22.0/525, -1.0/40};
static long STEPS_TOTAL = 0, CAPPED = 0;

static void sky(const double *y, const double *dx, double *col) {
  double n = sqrt(dx[1]*dx[1] + dx[2]*dx[2] + dx[3]*dx[3]), d[3] = {dx[1]/n, dx[2]/n, dx[3]/n};
  double gs = 1.0 / y[4];  /* g = (p.u_cam)/(p.u_inf), p.u_cam = 1, u_inf = d/dx0: p.u_inf = p_0 */
  int iz = (int)((d[2] + 1) / 2 * NZ), ip = (int)((atan2(d[1], d[0]) + M_PI) / (2*M_PI) * NPHI);
  if (gs <= 0) return;
  for (int a = -1; a <= 1; a++) for (int b = -1; b <= 1; b++) {
    int z = iz + a, p = (ip + b + NPHI) % NPHI; if (z < 0 || z >= NZ) continue;
    for (int s = SBIN[z*NPHI + p]; s < SBIN[z*NPHI + p + 1]; s++) {
      const double *st = STAR + 5*SORD[s];
      double c = d[0]*st[0] + d[1]*st[1] + d[2]*st[2], th2 = 2*(1 - c);
      if (th2 > 16*SIG*SIG) continue;
      bbrgb(gs * st[4], st[3] * exp(-0.5*th2/(SIG*SIG)), col); } } }

/* trace one ray backward from the camera; y = (x, p); returns 0 escaped, 1 disk, 2 horizon, 3 capped */
static int trace(double *y, double *col) {
  double k[7][8], t[8], yn[8], h = 0.5, err, r = kr(y); int st, i, j; long n;
  rates(y, k[0]);
  for (n = 0; n < MAXSTEPS; n++) {
    double hmax = 0.2 * r; if (h > hmax) h = hmax;
    for (st = 1; st < 7; st++) {
      for (j = 0; j < 8; j++) { double s = y[j]; for (i = 0; i < st; i++) s += h*DA[st][i]*k[i][j]; t[j] = s; }
      rates(t, k[st]); }
    memcpy(yn, t, sizeof yn); err = 0.0;
    for (j = 0; j < 8; j++) { double e = 0, sc; for (i = 0; i < 7; i++) e += DE[i]*k[i][j]; e *= h;
      sc = RTOL * (j < 4 ? r + 1.0 : fabs(y[j]) + 1.0);  /* a step's error against the radius, or the momentum */
      if (fabs(e)/sc > err) err = fabs(e)/sc; }
    if (!(err == err)) return 3;
    if (err > 1.0) { h *= fmax(0.2, 0.9*pow(err, -0.2)); continue; }
    STEPS_TOTAL++;
    double rn = kr(yn);
    if (y[3] * yn[3] <= 0.0 && y[3] != yn[3]) {  /* the plane z = 0 crossed in this step: bisect an RK4 sub-step */
      double lo = 0, hi = 1, tmp[8], z0 = y[3];
      for (int it = 0; it < 40; it++) { double mid = 0.5*(lo + hi); rk4(y, h*mid, tmp);
        if ((tmp[3] > 0) == (z0 > 0)) lo = mid; else hi = mid; }
      rk4(y, h*0.5*(lo + hi), tmp);
      double rh = kr(tmp);
      if (rh >= R_IN && rh <= R_OUT) {
        double g[16], u[4] = {1.0, -lerp_tab(OMTAB, rh)*tmp[2], lerp_tab(OMTAB, rh)*tmp[1], 0.0}, nn, pu;
        gmet(tmp, g); nn = dotg(g, u, u); if (nn >= 0) return 2;
        nn = 1.0 / sqrt(-nn); for (i = 0; i < 4; i++) u[i] *= nn;
        pu = tmp[4]*u[0] + tmp[5]*u[1] + tmp[6]*u[2] + tmp[7]*u[3];
        double gred = 1.0 / pu, temp = lerp_tab(TTAB, rh) * pow(1.0 + pattern(rh, atan2(tmp[2], tmp[1]), tmp[0]), 0.25);
        if (gred > 0) bbrgb(gred * temp, 1.0, col);
        return 1; } }
    for (j = 0; j < 8; j++) { y[j] = yn[j]; k[0][j] = k[6][j]; }
    r = rn;
    if (r < R_HOR + 0.01) return 2;
    if (r > R_ESC) { double dx[8]; rates(y, dx); sky(y, dx, col); return 0; }
    h *= fmin(5.0, fmax(0.2, err > 0 ? 0.9*pow(err, -0.2) : 5.0)); }
  CAPPED++; return 3; }

static void cross3(const double *a, const double *b, double *c) {
  c[0] = a[1]*b[2] - a[2]*b[1]; c[1] = a[2]*b[0] - a[0]*b[2]; c[2] = a[0]*b[1] - a[1]*b[0]; }
static void project(const double *g, double *v, const double *e, double sign) {  /* v -= sign (v.e) e */
  double s = dotg(g, v, e) * sign; for (int i = 0; i < 4; i++) v[i] -= s * e[i]; }
static void normal(const double *g, double *v) { double n = sqrt(fabs(dotg(g, v, v))); for (int i = 0; i < 4; i++) v[i] /= n; }

int main(int argc, char **argv) {
  /* argv: W H SS FOV(deg) first step count dtau outdir y0..y7 (the camera's x and p at tau = 0) */
  int W = atoi(argv[1]), H = atoi(argv[2]), SS = atoi(argv[3]); double fov = atof(argv[4]) * M_PI / 180;
  int first = atoi(argv[5]), stride = atoi(argv[6]), count = atoi(argv[7]); double dtau = atof(argv[8]);
  const char *dir = argv[9]; double cam[8]; for (int i = 0; i < 8; i++) cam[i] = atof(argv[10 + i]);
  float *img = malloc(sizeof(float) * 3 * W * H);
  double tau = 0.0, hc = 0.01;
  for (int f = first; f < count; f += stride) {
    double target = f * dtau;
    while (tau < target - 1e-12) { double h = fmin(hc, target - tau), nx[8]; rk4(cam, h, nx); memcpy(cam, nx, sizeof cam); tau += h; }
    double g[16], dx[8], u[4], e1[4], e2[4], e3[4], fw[3], up[3] = {0, 0, 1}, rt[3];
    gmet(cam, g); rates(cam, dx); for (int i = 0; i < 4; i++) u[i] = dx[i];
    /* aim: the light a static observer receives from the hole's direction e_s has k = u_s - e_s; the moving camera
       looks along -k projected orthogonal to its u (the aberration of its own motion, taken out of the framing) */
    double us[4] = {1, 0, 0, 0}, es[4] = {0, -cam[1], -cam[2], -cam[3]}, l[4];
    normal(g, us); project(g, es, us, -1.0); normal(g, es);
    for (int i = 0; i < 4; i++) { l[i] = es[i] - us[i]; e1[i] = l[i]; }
    project(g, e1, u, -1.0); normal(g, e1);
    e2[0] = 0; e2[1] = 0; e2[2] = 0; e2[3] = 1; project(g, e2, u, -1.0); project(g, e2, e1, 1.0); normal(g, e2);
    fw[0] = -cam[1]; fw[1] = -cam[2]; fw[2] = -cam[3]; cross3(fw, up, rt);
    e3[0] = 0; e3[1] = rt[0]; e3[2] = rt[1]; e3[3] = rt[2];
    project(g, e3, u, -1.0); project(g, e3, e1, 1.0); project(g, e3, e2, 1.0); normal(g, e3);
    double tx = tan(0.5 * fov), ty = tx * H / W;
    STEPS_TOTAL = 0; CAPPED = 0;
    for (int j = 0; j < H; j++) for (int i = 0; i < W; i++) {
      double col[3] = {0, 0, 0};
      for (int sj = 0; sj < SS; sj++) for (int si = 0; si < SS; si++) {
        double al = (2.0*(i + (si + 0.5)/SS)/W - 1.0) * tx, be = (1.0 - 2.0*(j + (sj + 0.5)/SS)/H) * ty;
        double n[4], q[4], y[8], c[3] = {0, 0, 0}, nn = sqrt(1 + al*al + be*be);
        for (int a = 0; a < 4; a++) { n[a] = (e1[a] + al*e3[a] + be*e2[a]) / nn; q[a] = n[a] - u[a]; }
        for (int a = 0; a < 4; a++) { y[a] = cam[a]; y[4 + a] = 0; for (int b = 0; b < 4; b++) y[4 + a] += g[4*a + b] * q[b]; }
        trace(y, c); col[0] += c[0]; col[1] += c[1]; col[2] += c[2]; }
      for (int c = 0; c < 3; c++) img[3*(j*W + i) + c] = (float)(col[c] / (SS*SS)); }
    char path[1024]; snprintf(path, sizeof path, "%s/frame_%04d.raw", dir, f);
    FILE *fp = fopen(path, "wb"); fwrite(img, sizeof(float), 3*W*H, fp); fclose(fp);
    fprintf(stderr, "frame %d tau %.3f x0 %.3f steps/ray %.1f capped %ld\n", f, tau, cam[0],
            (double)STEPS_TOTAL / (W*H*SS*SS), CAPPED); }
  return 0; }
"""


def build(world, workdir):
    """The renderer for this world, compiled once: the path of the executable."""
    text = c_source(world)
    os.makedirs(workdir, exist_ok=True)
    src = os.path.join(workdir, "render.c")
    exe = os.path.join(workdir, "render")
    with open(src, "w", encoding="utf-8") as fh:
        fh.write(text)
    made = subprocess.run([os.environ.get("CC", "cc"), "-O3", "-std=c99", src, "-o", exe, "-lm"],
                          capture_output=True, text=True)
    if made.returncode != 0:
        raise RuntimeError(made.stderr[:2000])
    return exe


def camera_start(world):
    """The camera's (x, p) at tau = 0: on its orbit's plane (inclined by camera_inclination to the disk), at the
    world's radius, with the circular speed of Schwarzschild at that radius (u_phi = L / r, L^2 = r^2 / (r - 3) in
    M = 1), u^0 from g(u, u) = -1; p = g u. For a != 0 the orbit is a geodesic near a circle."""
    r, inc, ph = world.camera_radius, math.radians(world.camera_inclination), math.radians(world.camera_phase)
    pos = [r * math.cos(ph), r * math.sin(ph) * math.cos(inc), r * math.sin(ph) * math.sin(inc)]
    direction = [-math.sin(ph), math.cos(ph) * math.cos(inc), math.cos(ph) * math.sin(inc)]
    speed = math.sqrt(r * r / (r - 3.0)) / r
    metric = world.metric()
    g = metric.components_at([0.0] + pos)
    gm = [[x.mid for x in row] for row in g]
    ui = [0.0] + [speed * d for d in direction]
    a = gm[0][0]
    b = 2 * sum(gm[0][i] * ui[i] for i in range(1, 4))
    c = sum(gm[i][j] * ui[i] * ui[j] for i in range(1, 4) for j in range(1, 4)) + 1.0
    u0 = (-b - math.sqrt(b * b - 4 * a * c)) / (2 * a)
    u = [u0] + ui[1:]
    p = [sum(gm[i][j] * u[j] for j in range(4)) for i in range(4)]
    return [0.0] + pos + p
