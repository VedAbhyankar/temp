/* The BSSN form of Einstein's equations with moving-puncture gauges, on a Cartesian grid whose spacing stretches
   along each axis (x = F(xbar), xbar the index), method of lines with classical RK4.

   Equations: Baumgarte & Shapiro 1999, Shibata & Nakamura 1995 (the conformal split); chi = exp(-4 phi) form of
   Campanelli, Lousto, Marronetti & Zlochower 2006; 1+log slicing and the Gamma-driver shift with advection terms
   (Alcubierre et al. 2003, van Meter et al. 2006, Bruegmann et al. 2008). Derivation and symbols:
   physics/relativity/general/numerical/gravity.py. Written for this engine from those papers.

   Units G = c = 1. Indices of symmetric tensors: xx=0 xy=1 xz=2 yy=3 yz=4 zz=5.
   The matter kernel (generated from a Lagrangian) fills SRC: rho, S_i (3), S_ij (6) before each right-hand side. */
#include <math.h>
#include <stdlib.h>
#include <string.h>

enum { CHI = 0, GXX, GXY, GXZ, GYY, GYZ, GZZ, TRK, AXX, AXY, AXZ, AYY, AYZ, AZZ, GAMX, GAMY, GAMZ,
       ALPHA, BETAX, BETAY, BETAZ, BBX, BBY, BBZ, NGRAV };

static const int S2[3][3] = {{0, 1, 2}, {1, 3, 4}, {2, 4, 5}};

/* the grid, set by nr_setup */
static int NX[3], NG, SYM[3], NVAR, NMAT;
static long NPT, STR[3];
static double *XC[3], *J1[3], *J2[3];  /* coordinate, dxbar/dx, d2xbar/dx2 per axis index */
static double ETA = 1.0, KO_SIGMA = 0.3, CHI_FLOOR = 1e-6;
static int CARTOON = 0;               /* axisymmetry about z: only the y = 0 plane is evolved */
static int GRAV_ON = 1;               /* 0: the metric is held fixed (fields on a given background) */
void nr_set_gravity(int on) { GRAV_ON = on; }
/* mesh refinement: a level's outer ghosts take its parent's values, linear in time between two of the parent's
   times, at every RK stage (Berger and Oliger 1984; the stage time t + c dt), in place of Sommerfeld's condition */
static int BMODE = 0;
static long NGH = 0;
static const long *GHIDX = 0;
static const double *GH0 = 0, *GH1 = 0;
static double TG0 = 0.0, TG1 = 1.0, CURT = 0.0;
void nr_set_parent_boundary(long n, const long *idx, const double *g0, const double *g1, double t0, double t1) {
  BMODE = 1; NGH = n; GHIDX = idx; GH0 = g0; GH1 = g1; TG0 = t0; TG1 = t1;
}
void nr_set_time(double t) { CURT = t; }
/* restriction's write: point idx[q] of every variable takes vals[q * NVAR + v] */
void nr_scatter(double *U, long n, const long *idx, const double *vals) {
  #pragma omp parallel for schedule(static)
  for (long q = 0; q < n; q++) for (int v = 0; v < NVAR; v++) U[(long)v * NPT + idx[q]] = vals[q * NVAR + v];
}
static void parent_fill(double *U, double t) {
  if (!BMODE) return;
  double w = (TG1 > TG0) ? (t - TG0) / (TG1 - TG0) : 0.0;
  #pragma omp parallel for schedule(static)
  for (long g = 0; g < NGH; g++)
    for (int v = 0; v < NVAR; v++)
      U[(long)v * NPT + GHIDX[g]] = (1.0 - w) * GH0[g * NVAR + v] + w * GH1[g * NVAR + v];
}
/* point bodies (particles.c): their count, the state of the RK stage being evaluated, the external current */
static int NP = 0;
static const double *PSTAGE = 0;
static double *EXT = 0;                /* 4 * NPT: the bodies' current J^mu (coordinate delta / (alpha sqrt gamma)) */
static double *VEL = 0;                /* the fields' velocities d_t f on the grid (emit.py's first pass) */
void particles_deposit(const double *U, const double *ps);
void particles_rhs(const double *U, const double *ps, double *dps);
static double EXCISE_ALPHA = 0.0;   /* fields held where alpha < this (0: no excision) */
static int HYD = -1;                   /* a perfect fluid (hydro.c): the index of sqrt(gamma) D, or -1 */
static void hydro_rhs(const double *U, double *R);
static int *KIND = 0;                  /* per variable: 0 scalar, 1..3 vector component x,y,z, 10+a symmetric pair a */
static double *SRC = 0;                /* 10 * NPT, matter sources */
static double *HAM = 0;                /* NPT, Hamiltonian constraint */
static int *PAR = 0;                   /* NVAR * 3: parity of each variable under reflection of each axis */
static double *F0 = 0;                 /* NVAR: value at spatial infinity */

void nr_setup(int nx, int ny, int nz, int ng, int symx, int symy, int symz, int nvar,
              double *xc, double *yc, double *zc, double *j1x, double *j1y, double *j1z,
              double *j2x, double *j2y, double *j2z, double eta, double ko, int *parity, double *f0,
              double *src, double *ham) {
  NX[0] = nx; NX[1] = ny; NX[2] = nz; NG = ng; SYM[0] = symx; SYM[1] = symy; SYM[2] = symz;
  NVAR = nvar; NMAT = nvar - NGRAV;
  STR[0] = 1; STR[1] = nx; STR[2] = (long)nx * ny; NPT = (long)nx * ny * nz;
  XC[0] = xc; XC[1] = yc; XC[2] = zc; J1[0] = j1x; J1[1] = j1y; J1[2] = j1z; J2[0] = j2x; J2[1] = j2y; J2[2] = j2z;
  ETA = eta; KO_SIGMA = ko; PAR = parity; F0 = f0; SRC = src; HAM = ham;
}

/* ---- finite differences in index units ---------------------------------------------------------------------- */
#define D1(f, p, s) (((f)[(p) - 2 * (s)] - 8.0 * (f)[(p) - (s)] + 8.0 * (f)[(p) + (s)] - (f)[(p) + 2 * (s)]) / 12.0)
#define D2(f, p, s) ((-(f)[(p) - 2 * (s)] + 16.0 * (f)[(p) - (s)] - 30.0 * (f)[p] + 16.0 * (f)[(p) + (s)] - (f)[(p) + 2 * (s)]) / 12.0)

static inline double d11(const double *f, long p, long s, long t) {
  static const double c[5] = {1.0, -8.0, 0.0, 8.0, -1.0};
  double sum = 0.0;
  for (int a = 0; a < 5; a++) {
    if (a == 2) continue;
    double inner = 0.0;
    for (int b = 0; b < 5; b++) if (b != 2) inner += c[b] * f[p + (a - 2) * s + (b - 2) * t];
    sum += c[a] * inner;
  }
  return sum / 144.0;
}

static inline double upwind(const double *f, long p, long s, double b) {
  if (b > 0.0) return (-3.0 * f[p - s] - 10.0 * f[p] + 18.0 * f[p + s] - 6.0 * f[p + 2 * s] + f[p + 3 * s]) / 12.0;
  return (3.0 * f[p + s] + 10.0 * f[p] - 18.0 * f[p - s] + 6.0 * f[p - 2 * s] - f[p - 3 * s]) / 12.0;
}

static inline double ko6(const double *f, long p, long s) {
  return f[p - 3 * s] - 6.0 * f[p - 2 * s] + 15.0 * f[p - s] - 20.0 * f[p] + 15.0 * f[p + s] - 6.0 * f[p + 2 * s] + f[p + 3 * s];
}

/* physical first and second derivatives of one field at a point with axis indices ix[3] */
static inline void deriv1(const double *f, long p, const int *ix, double *d) {
  for (int a = 0; a < 3; a++) d[a] = J1[a][ix[a]] * D1(f, p, STR[a]);
}
static inline void deriv2(const double *f, long p, const int *ix, double d[3][3]) {
  for (int a = 0; a < 3; a++) {
    double j = J1[a][ix[a]];
    d[a][a] = j * j * D2(f, p, STR[a]) + J2[a][ix[a]] * D1(f, p, STR[a]);
    for (int b = a + 1; b < 3; b++) d[a][b] = d[b][a] = j * J1[b][ix[b]] * d11(f, p, STR[a], STR[b]);
  }
}

static inline void invert_sym(const double g[6], double u[3][3], double *det) {
  double xx = g[0], xy = g[1], xz = g[2], yy = g[3], yz = g[4], zz = g[5];
  double cxx = yy * zz - yz * yz, cxy = xz * yz - xy * zz, cxz = xy * yz - xz * yy;
  double cyy = xx * zz - xz * xz, cyz = xy * xz - xx * yz, czz = xx * yy - xy * xy;
  double d = xx * cxx + xy * cxy + xz * cxz;
  double id = 1.0 / d;
  u[0][0] = cxx * id; u[0][1] = u[1][0] = cxy * id; u[0][2] = u[2][0] = cxz * id;
  u[1][1] = cyy * id; u[1][2] = u[2][1] = cyz * id; u[2][2] = czz * id;
  *det = d;
}

static inline int is_interior(const int *ix) {
  for (int a = 0; a < 3; a++) if (ix[a] < NG || ix[a] >= NX[a] - NG) return 0;
  return 1;
}

/* ---- the right-hand side at one interior point --------------------------------------------------------------- */
static void rhs_point(const double *U, double *R, long p, const int *ix, int with_ham) {
  const double PI = 3.14159265358979323846;
#define F(v) (U + (long)(v) * NPT)
  double chi = U[CHI * NPT + p];
  if (chi < CHI_FLOOR) chi = CHI_FLOOR;
  double gt[6], At[6], Gt[3], be[3], BB[3];
  for (int a = 0; a < 6; a++) { gt[a] = U[(GXX + a) * NPT + p]; At[a] = U[(AXX + a) * NPT + p]; }
  for (int a = 0; a < 3; a++) { Gt[a] = U[(GAMX + a) * NPT + p]; be[a] = U[(BETAX + a) * NPT + p]; BB[a] = U[(BBX + a) * NPT + p]; }
  double trK = U[TRK * NPT + p], al = U[ALPHA * NPT + p];

  double dchi[3], dgt[6][3], dGt[3][3], dal[3], dbe[3][3], dK[3];
  double ddchi[3][3], ddgt[6][3][3], ddal[3][3], ddbe[3][3][3];
  deriv1(F(CHI), p, ix, dchi); deriv2(F(CHI), p, ix, ddchi);
  for (int a = 0; a < 6; a++) { deriv1(F(GXX + a), p, ix, dgt[a]); deriv2(F(GXX + a), p, ix, ddgt[a]); }
  for (int a = 0; a < 3; a++) {
    deriv1(F(GAMX + a), p, ix, dGt[a]);
    deriv1(F(BETAX + a), p, ix, dbe[a]); deriv2(F(BETAX + a), p, ix, ddbe[a]);
  }
  deriv1(F(ALPHA), p, ix, dal); deriv2(F(ALPHA), p, ix, ddal); deriv1(F(TRK), p, ix, dK);

  /* advection beta^k d_k f, lopsided, for every variable */
  double adv[64];
  for (int v = 0; v < NVAR; v++) {
    double s = 0.0;
    for (int k = 0; k < 3; k++) if (be[k] != 0.0) s += be[k] * J1[k][ix[k]] * upwind(F(v), p, STR[k], be[k]);
    adv[v] = s;
  }

  double gtu[3][3], det;
  invert_sym(gt, gtu, &det);
  double g[3][3], A[3][3];
  for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) { g[i][j] = gt[S2[i][j]]; A[i][j] = At[S2[i][j]]; }

  /* conformal Christoffels: Gl[i][j][k] = Gamma~_ijk (first index down), G2[i][j][k] = Gamma~^i_jk */
  double Gl[3][3][3], G2[3][3][3], Gd[3];
  for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) for (int k = 0; k < 3; k++)
    Gl[i][j][k] = 0.5 * (dgt[S2[i][k]][j] + dgt[S2[i][j]][k] - dgt[S2[j][k]][i]);
  for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) for (int k = 0; k < 3; k++) {
    double s = 0.0;
    for (int l = 0; l < 3; l++) s += gtu[i][l] * Gl[l][j][k];
    G2[i][j][k] = s;
  }
  for (int i = 0; i < 3; i++) {
    double s = 0.0;
    for (int j = 0; j < 3; j++) for (int k = 0; k < 3; k++) s += gtu[j][k] * G2[i][j][k];
    Gd[i] = s;
  }

  /* conformal Ricci */
  double Rt[3][3];
  for (int i = 0; i < 3; i++) for (int j = i; j < 3; j++) {
    double s = 0.0;
    for (int l = 0; l < 3; l++) for (int m = 0; m < 3; m++) s -= 0.5 * gtu[l][m] * ddgt[S2[i][j]][l][m];
    for (int k = 0; k < 3; k++) s += 0.5 * (g[k][i] * dGt[k][j] + g[k][j] * dGt[k][i]);
    for (int k = 0; k < 3; k++) s += 0.5 * Gd[k] * (Gl[i][j][k] + Gl[j][i][k]);
    for (int l = 0; l < 3; l++) for (int m = 0; m < 3; m++) {
      double t = 0.0;
      for (int k = 0; k < 3; k++)
        t += G2[k][l][i] * Gl[j][k][m] + G2[k][l][j] * Gl[i][k][m] + G2[k][i][m] * Gl[k][l][j];
      s += gtu[l][m] * t;
    }
    Rt[i][j] = Rt[j][i] = s;
  }

  /* the conformal factor's part, phi = -ln(chi)/4 */
  double dphi[3], ddphi[3][3], Dphi[3][3];
  for (int i = 0; i < 3; i++) dphi[i] = -dchi[i] / (4.0 * chi);
  for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++)
    ddphi[i][j] = -ddchi[i][j] / (4.0 * chi) + dchi[i] * dchi[j] / (4.0 * chi * chi);
  double lapphi = 0.0, dphi2 = 0.0;
  for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) {
    double s = ddphi[i][j];
    for (int k = 0; k < 3; k++) s -= G2[k][i][j] * dphi[k];
    Dphi[i][j] = s;
  }
  for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) { lapphi += gtu[i][j] * Dphi[i][j]; dphi2 += gtu[i][j] * dphi[i] * dphi[j]; }
  double Ric[3][3];
  for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++)
    Ric[i][j] = Rt[i][j] - 2.0 * Dphi[i][j] - 2.0 * g[i][j] * lapphi + 4.0 * dphi[i] * dphi[j] - 4.0 * g[i][j] * dphi2;

  /* physical Christoffels and D_i D_j alpha */
  double DDal[3][3];
  for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) {
    double s = ddal[i][j];
    for (int k = 0; k < 3; k++) {
      double gam = G2[k][i][j] + 2.0 * ((k == i) * dphi[j] + (k == j) * dphi[i]);
      double up = 0.0;
      for (int l = 0; l < 3; l++) up += gtu[k][l] * dphi[l];
      gam -= 2.0 * g[i][j] * up;
      s -= gam * dal[k];
    }
    DDal[i][j] = s;
  }
  double trDDal = 0.0;
  for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) trDDal += gtu[i][j] * DDal[i][j];
  trDDal *= chi;

  double Au[3][3], Am[3][3], AA = 0.0;
  for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) {
    double s = 0.0, m = 0.0;
    for (int k = 0; k < 3; k++) { m += gtu[i][k] * A[k][j]; for (int l = 0; l < 3; l++) s += gtu[i][k] * gtu[j][l] * A[k][l]; }
    Au[i][j] = s; Am[i][j] = m;
  }
  for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) AA += A[i][j] * Au[i][j];
  double divb = dbe[0][0] + dbe[1][1] + dbe[2][2];

  /* matter */
  double rho = 0.0, Sv[3] = {0, 0, 0}, Sm[3][3] = {{0}}, trS = 0.0;
  if (SRC) {
    rho = SRC[p];
    for (int i = 0; i < 3; i++) Sv[i] = SRC[(1 + i) * NPT + p];
    for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) Sm[i][j] = SRC[(4 + S2[i][j]) * NPT + p];
    for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) trS += gtu[i][j] * Sm[i][j];
    trS *= chi;
  }

  R[CHI * NPT + p] = adv[CHI] + (2.0 / 3.0) * chi * (al * trK - divb);
  for (int i = 0; i < 3; i++) for (int j = i; j < 3; j++) {
    double s = adv[GXX + S2[i][j]] - 2.0 * al * A[i][j] - (2.0 / 3.0) * g[i][j] * divb;
    for (int k = 0; k < 3; k++) s += g[i][k] * dbe[k][j] + g[j][k] * dbe[k][i];
    R[(GXX + S2[i][j]) * NPT + p] = s;
  }
  R[TRK * NPT + p] = adv[TRK] - trDDal + al * (AA + trK * trK / 3.0) + 4.0 * PI * al * (rho + trS);

  double X[3][3], trX = 0.0;
  for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) X[i][j] = -DDal[i][j] + al * (Ric[i][j] - 8.0 * PI * Sm[i][j]);
  for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) trX += gtu[i][j] * X[i][j];
  for (int i = 0; i < 3; i++) for (int j = i; j < 3; j++) {
    double s = adv[AXX + S2[i][j]] + chi * (X[i][j] - g[i][j] * trX / 3.0) - (2.0 / 3.0) * A[i][j] * divb;
    double aa = 0.0;
    for (int k = 0; k < 3; k++) aa += A[i][k] * Am[k][j];
    s += al * (trK * A[i][j] - 2.0 * aa);
    for (int k = 0; k < 3; k++) s += A[i][k] * dbe[k][j] + A[j][k] * dbe[k][i];
    R[(AXX + S2[i][j]) * NPT + p] = s;
  }

  double Gt_rhs[3];
  for (int i = 0; i < 3; i++) {
    double s = adv[GAMX + i] + (2.0 / 3.0) * Gt[i] * divb;
    for (int k = 0; k < 3; k++) s -= Gt[k] * dbe[i][k];
    for (int j = 0; j < 3; j++) for (int k = 0; k < 3; k++) s += gtu[j][k] * ddbe[i][j][k] + gtu[i][j] * ddbe[k][j][k] / 3.0;
    for (int j = 0; j < 3; j++) s -= 2.0 * Au[i][j] * dal[j];
    double t = 0.0;
    for (int j = 0; j < 3; j++) for (int k = 0; k < 3; k++) t += G2[i][j][k] * Au[j][k];
    for (int j = 0; j < 3; j++) t -= 1.5 * Au[i][j] * dchi[j] / chi + (2.0 / 3.0) * gtu[i][j] * dK[j];
    s += 2.0 * al * t;
    for (int j = 0; j < 3; j++) s -= 16.0 * PI * al * gtu[i][j] * Sv[j];
    Gt_rhs[i] = s;
    R[(GAMX + i) * NPT + p] = s;
  }

  R[ALPHA * NPT + p] = adv[ALPHA] - 2.0 * al * trK;
  for (int i = 0; i < 3; i++) {
    R[(BETAX + i) * NPT + p] = adv[BETAX + i] + 0.75 * BB[i];
    R[(BBX + i) * NPT + p] = adv[BBX + i] + Gt_rhs[i] - adv[GAMX + i] - ETA * BB[i];
  }

  if (with_ham && HAM) {
    double Rs = 0.0;
    for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) Rs += gtu[i][j] * Ric[i][j];
    HAM[p] = chi * Rs + (2.0 / 3.0) * trK * trK - AA - 16.0 * PI * rho;
  }
#undef F
}

/* Sommerfeld's outgoing condition at an outer ghost point: d_t f = -(x^k/r) d_k f - (f - f0)/r, second order */
static void outer_point(const double *U, double *R, long p, const int *ix) {
  double x[3], r2 = 0.0;
  for (int a = 0; a < 3; a++) { x[a] = XC[a][ix[a]]; r2 += x[a] * x[a]; }
  double r = sqrt(r2);
  for (int v = 0; v < NVAR; v++) {
    const double *f = U + (long)v * NPT;
    double s = 0.0;
    for (int a = 0; a < 3; a++) {
      long st = STR[a];
      int i = ix[a];
      double d;
      if (i >= 1 && i <= NX[a] - 2) d = 0.5 * (f[p + st] - f[p - st]);
      else if (i >= 2) d = 0.5 * (3.0 * f[p] - 4.0 * f[p - st] + f[p - 2 * st]);
      else d = -0.5 * (3.0 * f[p] - 4.0 * f[p + st] + f[p + 2 * st]);
      s += x[a] / r * J1[a][i] * d;
    }
    R[(long)v * NPT + p] = -s - (f[p] - F0[v]) / r;
  }
}

static void index_of(long p, int *ix) {
  ix[0] = (int)(p % NX[0]); ix[1] = (int)((p / NX[0]) % NX[1]); ix[2] = (int)(p / STR[2]);
}

void nr_set_cartoon(int on, int *kind) { CARTOON = on; KIND = kind; }

static double frac_index(int a, double x);
static void cartoon_fill(double *U);

/* fill the reflection ghosts of the lower faces whose axis is a symmetry plane */
void nr_symmetry(double *U) {
  for (int a = 0; a < 3; a++) {
    if (!SYM[a] || (CARTOON && a == 1)) continue;
    #pragma omp parallel for schedule(static)
    for (long p = 0; p < NPT; p++) {
      int ix[3]; index_of(p, ix);
      if (ix[a] >= NG) continue;
      long q = p + (long)(2 * NG - 1 - 2 * ix[a]) * STR[a];
      for (int v = 0; v < NVAR; v++) U[(long)v * NPT + p] = PAR[v * 3 + a] * U[(long)v * NPT + q];
    }
  }
  if (CARTOON) cartoon_fill(U);
}

/* Ghosts of n auxiliary grid arrays (A, each NPT long; parity par[f*3+axis], rotation kind kind[f]): reflections,
   the cartoon's rotation, and at outer faces a copy of the nearest evolved point (zeroth order: these arrays feed
   only the stencils of points next to the faces). */
void nr_fill_aux(double *A, int n, const int *par, const int *kind) {
  for (int a = 0; a < 3; a++) {
    if (!SYM[a] || (CARTOON && a == 1)) continue;
    #pragma omp parallel for schedule(static)
    for (long p = 0; p < NPT; p++) {
      int ix[3]; index_of(p, ix);
      if (ix[a] >= NG) continue;
      long q = p + (long)(2 * NG - 1 - 2 * ix[a]) * STR[a];
      for (int f = 0; f < n; f++) A[(long)f * NPT + p] = par[f * 3 + a] * A[(long)f * NPT + q];
    }
  }
  #pragma omp parallel for schedule(static)
  for (long p = 0; p < NPT; p++) {
    int ix[3]; index_of(p, ix);
    int jx[3] = {ix[0], ix[1], ix[2]}, hit = 0;
    for (int a = 0; a < 3; a++) {
      if (CARTOON && a == 1) continue;
      if (ix[a] >= NX[a] - NG) { jx[a] = NX[a] - NG - 1; hit = 1; }
      if (!SYM[a] && ix[a] < NG) { jx[a] = NG; hit = 1; }
    }
    if (!hit) continue;
    long q = jx[0] + (long)jx[1] * STR[1] + (long)jx[2] * STR[2];
    for (int f = 0; f < n; f++) A[(long)f * NPT + p] = A[(long)f * NPT + q];
  }
  if (!CARTOON) return;
  int j0 = NX[1] / 2;
  #pragma omp parallel for schedule(static)
  for (long p = 0; p < NPT; p++) {
    int ix[3]; index_of(p, ix);
    if (ix[1] == j0) continue;
    double x = XC[0][ix[0]], y = XC[1][ix[1]];
    double rho = sqrt(x * x + y * y), th = atan2(y, x), c = cos(th), sn = sin(th);
    double fi = frac_index(0, rho);
    int b = (int)floor(fi) - 2; if (b < 0) b = 0; if (b > NX[0] - 6) b = NX[0] - 6;
    double w[6], t = fi - b;
    for (int l = 0; l < 6; l++) { double ww = 1.0; for (int m = 0; m < 6; m++) if (m != l) ww *= (t - m) / (double)(l - m); w[l] = ww; }
    long row = (long)ix[2] * STR[2] + (long)j0 * STR[1] + b;
    double val[64];
    for (int f = 0; f < n; f++) { double sm = 0.0; for (int l = 0; l < 6; l++) sm += w[l] * A[(long)f * NPT + row + l]; val[f] = sm; }
    for (int f = 0; f < n; f++) {
      int k = kind[f];
      double out = val[f];
      if (k == 1) out = c * val[f] - sn * val[f + 1];
      else if (k == 2) out = sn * val[f - 1] + c * val[f];
      A[(long)f * NPT + p] = out;
    }
  }
}

/* Cartoon (Alcubierre et al. 2001): a point (x, y, z) off the plane y = 0 holds the plane's values at
   (rho = sqrt(x^2 + y^2), 0, z), rotated by the angle theta = atan2(y, x) about the z axis (axisymmetry). The plane's
   values come by Lagrange interpolation in x through six points. */
static void cartoon_fill(double *U) {
  int j0 = NX[1] / 2;
  #pragma omp parallel for schedule(static)
  for (long p = 0; p < NPT; p++) {
    int ix[3]; index_of(p, ix);
    if (ix[1] == j0) continue;
    double x = XC[0][ix[0]], y = XC[1][ix[1]];
    double rho = sqrt(x * x + y * y), th = atan2(y, x), c = cos(th), s = sin(th);
    double fi = frac_index(0, rho);
    int b = (int)floor(fi) - 2; if (b < 0) b = 0; if (b > NX[0] - 6) b = NX[0] - 6;
    double w[6], t = fi - b;
    for (int l = 0; l < 6; l++) { double ww = 1.0; for (int m = 0; m < 6; m++) if (m != l) ww *= (t - m) / (double)(l - m); w[l] = ww; }
    long row = (long)ix[2] * STR[2] + (long)j0 * STR[1] + b;
    double val[64];
    for (int v = 0; v < NVAR; v++) {
      double sum = 0.0;
      for (int l = 0; l < 6; l++) sum += w[l] * U[(long)v * NPT + row + l];
      val[v] = sum;
    }
    double R[3][3] = {{c, -s, 0}, {s, c, 0}, {0, 0, 1}};
    for (int v = 0; v < NVAR; v++) {
      int k = KIND[v];
      double out = val[v];
      if (k >= 1 && k <= 3) {
        if (k <= 2) {   /* a vector's x or y component: the group of three starts at v - (k-1) */
          int v0 = v - (k - 1);
          out = R[k - 1][0] * val[v0] + R[k - 1][1] * val[v0 + 1];
        }
      } else if (k >= 10) {
        int a = k - 10, v0 = v - a;
        int I[6] = {0, 0, 0, 1, 1, 2}, J[6] = {0, 1, 2, 1, 2, 2};
        double T[3][3];
        for (int i = 0; i < 3; i++) for (int jj = 0; jj < 3; jj++) T[i][jj] = val[v0 + S2[i][jj]];
        double sum = 0.0;
        for (int m = 0; m < 3; m++) for (int n = 0; n < 3; n++) sum += R[I[a]][m] * R[J[a]][n] * T[m][n];
        out = sum;
      }
      U[(long)v * NPT + p] = out;
    }
  }
}

static int is_outer(const int *ix) {
  for (int a = 0; a < 3; a++) {
    if (ix[a] >= NX[a] - NG) return 1;
    if (!SYM[a] && ix[a] < NG) return 1;
  }
  return 0;
}

/* the matter kernel, generated per theory from its Lagrangian (numrel/emit.py); a stub when there is no matter */
void matter_all(const double *U, double *R, double *SRC, long NPT_, const int *NX_, int NG_, const long *STR_,
                double **J1_, double **J2_);

void nr_rhs(const double *U, double *R, int with_ham) {
  if (SRC) {
    memset(SRC, 0, sizeof(double) * 10 * NPT);
    if (NP > 0 && PSTAGE) particles_deposit(U, PSTAGE);
    if (NMAT > 0) matter_all(U, R, SRC, NPT, NX, NG, STR, J1, J2);
  }
  if (HYD >= 0) hydro_rhs(U, R);   /* the fluid's fluxes and sources, and its share of SRC, before gravity reads SRC */
  #pragma omp parallel for schedule(dynamic, 64)
  for (long p = 0; p < NPT; p++) {
    int ix[3]; index_of(p, ix);
    if (CARTOON && ix[1] != NX[1] / 2) { for (int v = 0; v < NVAR; v++) R[(long)v * NPT + p] = 0.0; continue; }
    if (is_interior(ix)) {
      if (GRAV_ON || with_ham) rhs_point(U, R, p, ix, with_ham);
      if (!GRAV_ON) for (int v = 0; v < NGRAV; v++) R[(long)v * NPT + p] = 0.0;
    }
    else if (is_outer(ix)) {
      if (BMODE) { for (int v = 0; v < NVAR; v++) R[(long)v * NPT + p] = 0.0; continue; }
      outer_point(U, R, p, ix);
      if (!GRAV_ON) for (int v = 0; v < NGRAV; v++) R[(long)v * NPT + p] = 0.0;
    }
    else for (int v = 0; v < NVAR; v++) R[(long)v * NPT + p] = 0.0;
  }
  /* Kreiss-Oliger dissipation, sixth difference, at interior points at least three from an outer face */
  #pragma omp parallel for schedule(static)
  for (long p = 0; p < NPT; p++) {
    int ix[3]; index_of(p, ix);
    if (!is_interior(ix)) continue;
    for (int v = 0; v < NVAR; v++) {
      if (HYD >= 0 && v >= HYD && v < HYD + 5) continue;   /* the fluid's scheme carries its own dissipation */
      if (!GRAV_ON && v < NGRAV) continue;                  /* a held metric stays held */
      const double *f = U + (long)v * NPT;
      double s = 0.0;
      for (int a = 0; a < 3; a++) s += J1[a][ix[a]] * ko6(f, p, STR[a]);
      R[(long)v * NPT + p] += KO_SIGMA / 64.0 * s;
    }
  }
  /* excision of the fields deep inside a horizon: where the lapse has collapsed below EXCISE_ALPHA the fields' rates
     are zero (their values held). Every characteristic there points inward, so nothing held reaches the outside in
     the continuum; the held values stay bounded where the fields' equations, with their 1/alpha and chi powers, would
     otherwise grow without limit at the puncture. */
  if (EXCISE_ALPHA > 0.0) {
    int v1 = (HYD >= 0) ? HYD : NVAR;
    #pragma omp parallel for schedule(static)
    for (long p = 0; p < NPT; p++)
      if (U[ALPHA * NPT + p] < EXCISE_ALPHA)
        for (int v = NGRAV; v < v1; v++) R[(long)v * NPT + p] = 0.0;
  }
}
void nr_set_excision(double alpha_cut) { EXCISE_ALPHA = alpha_cut; }
/* (Holding only the potentials, the momenta left to evolve so that Gauss's law is kept, was tried on one charged
   hole, m = 1, Q = 0.6: it went unstable at t = 2.9, as with no excision; the momenta's rates grow at the puncture.) */

/* the algebraic constraints: det gt = 1, tr A = 0, chi above its floor */
void nr_enforce(double *U) {
  #pragma omp parallel for schedule(static)
  for (long p = 0; p < NPT; p++) {
    double gt[6], u[3][3], det;
    for (int a = 0; a < 6; a++) gt[a] = U[(GXX + a) * NPT + p];
    invert_sym(gt, u, &det);
    if (det <= 0.0) continue;
    double s = pow(det, -1.0 / 3.0);
    for (int a = 0; a < 6; a++) U[(GXX + a) * NPT + p] = gt[a] * s;
    for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) u[i][j] /= s;
    double tr = 0.0;
    for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) tr += u[i][j] * U[(AXX + S2[i][j]) * NPT + p];
    for (int a = 0; a < 6; a++) U[(AXX + a) * NPT + p] -= tr / 3.0 * U[(GXX + a) * NPT + p];
    if (U[CHI * NPT + p] < CHI_FLOOR) U[CHI * NPT + p] = CHI_FLOOR;
  }
}

/* one RK4 step of dt; W must hold 3 * NVAR * NPT doubles of scratch; PS (6 * NP) the bodies' state, stepped with
   the grid in the same stages */
static double *PS = 0;
void nr_step(double *U, double *W, double dt) {
  long n = (long)NVAR * NPT;
  double *K = W, *T = W + n, *A = W + 2 * n;
  const double c[4] = {0.5, 0.5, 1.0, 0.0}, w[4] = {1.0 / 6.0, 1.0 / 3.0, 1.0 / 3.0, 1.0 / 6.0};
  int np6 = 6 * NP;
  double pk[np6 > 0 ? np6 : 1], pt[np6 > 0 ? np6 : 1], pa[np6 > 0 ? np6 : 1];
  for (int i = 0; i < np6; i++) { pt[i] = PS[i]; pa[i] = PS[i]; }
  memcpy(A, U, sizeof(double) * n);
  memcpy(T, U, sizeof(double) * n);
  const double stage_t[4] = {0.0, 0.5, 0.5, 1.0};
  for (int s = 0; s < 4; s++) {
    parent_fill(T, CURT + stage_t[s] * dt);
    nr_symmetry(T);
    PSTAGE = pt;
    nr_rhs(T, K, 0);
    if (NP > 0) particles_rhs(T, pt, pk);
    #pragma omp parallel for schedule(static)
    for (long q = 0; q < n; q++) {
      A[q] += w[s] * dt * K[q];
      if (s < 3) T[q] = U[q] + c[s] * dt * K[q];
    }
    for (int i = 0; i < np6; i++) { pa[i] += w[s] * dt * pk[i]; if (s < 3) pt[i] = PS[i] + c[s] * dt * pk[i]; }
    if (s < 3) nr_enforce(T);
  }
  memcpy(U, A, sizeof(double) * n);
  for (int i = 0; i < np6; i++) PS[i] = pa[i];
  PSTAGE = PS;
  CURT += dt;
  parent_fill(U, CURT);
  nr_enforce(U);
  nr_symmetry(U);
}

void nr_constraint(double *U, double *R) {
  nr_symmetry(U);
  nr_rhs(U, R, 1);
}
