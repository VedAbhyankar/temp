/* Starting data for black holes as punctures (Brandt & Bruegmann 1997): conformally flat space, the conformal factor
   psi = 1 + sum_i m_i / (2 r_i) + u, and the Bowen-York extrinsic curvature of each hole's momentum P and spin S
   (Bowen & York 1980), which solves the momentum constraint exactly on flat space. The Hamiltonian constraint becomes
       lap u = -(1/8) Ahat_ij Ahat^ij psi^-7,
   a regular equation for u, solved by Newton's method with BiCGSTAB on the same stretched grid.
   Written for this engine from those papers; derivation: physics/relativity/general/numerical/initial_data.py. */

static void bowen_york(int n, const double *m, const double *pos, const double *mom, const double *spin,
                       const double x[3], double Ah[3][3], double *psi_bl) {
  (void)m;
  for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) Ah[i][j] = 0.0;
  double psi = 1.0;
  for (int b = 0; b < n; b++) {
    double d[3], r2 = 0.0;
    for (int a = 0; a < 3; a++) { d[a] = x[a] - pos[3 * b + a]; r2 += d[a] * d[a]; }
    double r = sqrt(r2);
    if (r < 1e-12) r = 1e-12;
    double nv[3] = {d[0] / r, d[1] / r, d[2] / r};
    const double *P = mom + 3 * b, *S = spin + 3 * b;
    double Pn = P[0] * nv[0] + P[1] * nv[1] + P[2] * nv[2];
    double Sxn[3] = {S[1] * nv[2] - S[2] * nv[1], S[2] * nv[0] - S[0] * nv[2], S[0] * nv[1] - S[1] * nv[0]};
    for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) {
      double dij = (i == j) ? 1.0 : 0.0;
      Ah[i][j] += 1.5 / r2 * (P[i] * nv[j] + P[j] * nv[i] - (dij - nv[i] * nv[j]) * Pn);
      Ah[i][j] += 3.0 / (r2 * r) * (Sxn[i] * nv[j] + Sxn[j] * nv[i]);
    }
    psi += m[b] / (2.0 * r);
  }
  *psi_bl = psi;
}

/* AA = Ahat_ij Ahat^ij at every point, and psi_BL */
void nr_puncture_terms(int n, const double *m, const double *pos, const double *mom, const double *spin,
                       double *AA, double *psibl) {
  #pragma omp parallel for schedule(static)
  for (long p = 0; p < NPT; p++) {
    int ix[3]; index_of(p, ix);
    double x[3] = {XC[0][ix[0]], XC[1][ix[1]], XC[2][ix[2]]}, Ah[3][3], psi;
    bowen_york(n, m, pos, mom, spin, x, Ah, &psi);
    double s = 0.0;
    for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) s += Ah[i][j] * Ah[i][j];
    AA[p] = s; psibl[p] = psi;
  }
}

/* the flat Laplacian in the stretched coordinates, second order; ghosts are set before the call */
static inline double lap2(const double *f, long p, const int *ix) {
  double s = 0.0;
  for (int a = 0; a < 3; a++) {
    long st = STR[a];
    double j = J1[a][ix[a]];
    s += j * j * (f[p + st] - 2.0 * f[p] + f[p - st]) + J2[a][ix[a]] * 0.5 * (f[p + st] - f[p - st]);
  }
  return s;
}

/* outer ghosts held at given values (GHOST_DIRICHLET = 1; GHOST_VAL = 0 means zero) in place of the fall-off */
static int GHOST_DIRICHLET = 0;
static const double *GHOST_VAL = 0;

/* ghost values of a scalar: reflection on symmetry faces; on outer faces the fall-off u ~ C / r (Robin) */
static void scalar_ghosts(double *f) {
  for (int a = 0; a < 3; a++) {
    if (CARTOON && a == 1) continue;
    #pragma omp parallel for schedule(static)
    for (long p = 0; p < NPT; p++) {
      int ix[3]; index_of(p, ix);
      if (SYM[a] && ix[a] < NG) {
        f[p] = f[p + (long)(2 * NG - 1 - 2 * ix[a]) * STR[a]];
      }
    }
  }
  /* outer faces, from the inside out */
  for (int layer = NG - 1; layer >= 0; layer--) {
    #pragma omp parallel for schedule(static)
    for (long p = 0; p < NPT; p++) {
      int ix[3]; index_of(p, ix);
      int hit = 0;
      for (int a = 0; a < 3; a++) {
        if (ix[a] == NX[a] - 1 - layer) hit = 1;
        if (!SYM[a] && ix[a] == layer) hit = 1;
      }
      if (!hit) continue;
      if (GHOST_DIRICHLET) { f[p] = GHOST_VAL ? GHOST_VAL[p] : 0.0; continue; }
      /* nearest point one step inward along the outward radial direction, in index space */
      int jx[3] = {ix[0], ix[1], ix[2]};
      for (int a = 0; a < 3; a++) {
        if (ix[a] >= NX[a] - NG) jx[a] = NX[a] - NG - 1;
        if (!SYM[a] && ix[a] < NG) jx[a] = NG;
      }
      long q = jx[0] + (long)jx[1] * STR[1] + (long)jx[2] * STR[2];
      double r = 0.0, rq = 0.0;
      for (int a = 0; a < 3; a++) { r += XC[a][ix[a]] * XC[a][ix[a]]; rq += XC[a][jx[a]] * XC[a][jx[a]]; }
      f[p] = f[q] * sqrt(rq / r);
    }
  }
  if (CARTOON) {   /* the planes y != 0 by rotation: a scalar keeps its value at rho = sqrt(x^2 + y^2) */
    int j0 = NX[1] / 2;
    #pragma omp parallel for schedule(static)
    for (long p = 0; p < NPT; p++) {
      int ix[3]; index_of(p, ix);
      if (ix[1] == j0) continue;
      double x = XC[0][ix[0]], y = XC[1][ix[1]], rho = sqrt(x * x + y * y);
      double fi = frac_index(0, rho);
      int b = (int)floor(fi) - 2; if (b < 0) b = 0; if (b > NX[0] - 6) b = NX[0] - 6;
      double t = fi - b, s = 0.0;
      long row = (long)ix[2] * STR[2] + (long)j0 * STR[1] + b;
      for (int l = 0; l < 6; l++) { double ww = 1.0; for (int m = 0; m < 6; m++) if (m != l) ww *= (t - m) / (double)(l - m); s += ww * f[row + l]; }
      f[p] = s;
    }
  }
}

static int solve_interior(const int *ix) { return is_interior(ix); }

/* Newton for F(u) = lap u + (1/8) AA (psibl + u)^-7 = 0; linear step J du = -F by BiCGSTAB, J = lap - (7/8) AA psi^-8 */
static const double *RHO_ = 0, *DRHO_ = 0;
#define TWO_PI 6.28318530717958647692
static inline double matter_J(long p, double psi) {
  if (!RHO_) return 0.0;
  return TWO_PI * (5.0 * pow(psi, 4.0) * RHO_[p] + pow(psi, 5.0) * DRHO_[p]);
}
static void apply_J(const double *v, double *out, const double *AA, const double *psibl, const double *u, double *tmp) {
  memcpy(tmp, v, sizeof(double) * NPT);
  scalar_ghosts(tmp);
  #pragma omp parallel for schedule(static)
  for (long p = 0; p < NPT; p++) {
    int ix[3]; index_of(p, ix);
    if (!solve_interior(ix)) { out[p] = 0.0; continue; }
    double psi = psibl[p] + u[p];
    out[p] = lap2(tmp, p, ix) - 0.875 * AA[p] * pow(psi, -8.0) * tmp[p] + matter_J(p, psi) * tmp[p];
  }
}

static double dotp(const double *a, const double *b) {
  double s = 0.0;
  #pragma omp parallel for reduction(+:s) schedule(static)
  for (long p = 0; p < NPT; p++) s += a[p] * b[p];
  return s;
}

/* returns the final residual's max norm; u holds the solution (interior and ghosts) */
/* with matter: F = lap u + (1/8) AA psi^-7 + 2 pi psi^5 rho, rho and d rho / d psi given at the current psi (the
   caller repeats single Newton steps, recomputing rho from the field's own expression between them) */
double nr_solve_hamiltonian(const double *AA, const double *psibl, double *u, const double *rho, const double *drho,
                            int newton, int maxit, double tol) {
  RHO_ = rho; DRHO_ = drho;
  double *F = calloc(NPT, sizeof(double)), *r = calloc(NPT, sizeof(double)), *r0 = calloc(NPT, sizeof(double));
  double *pv = calloc(NPT, sizeof(double)), *v = calloc(NPT, sizeof(double)), *s = calloc(NPT, sizeof(double));
  double *t = calloc(NPT, sizeof(double)), *x = calloc(NPT, sizeof(double)), *tmp = calloc(NPT, sizeof(double));
  double *diag = calloc(NPT, sizeof(double)), *z = calloc(NPT, sizeof(double)), *y = calloc(NPT, sizeof(double));
  double res = 0.0;
  for (int it = 0; it < newton; it++) {
    scalar_ghosts(u);
    res = 0.0;
    for (long p = 0; p < NPT; p++) {
      int ix[3]; index_of(p, ix);
      if (!solve_interior(ix)) { F[p] = 0.0; diag[p] = 1.0; continue; }
      double psi = psibl[p] + u[p];
      F[p] = lap2(u, p, ix) + 0.125 * AA[p] * pow(psi, -7.0) + (rho ? TWO_PI * pow(psi, 5.0) * rho[p] : 0.0);
      double dd = 0.0;
      for (int a = 0; a < 3; a++) dd -= 2.0 * J1[a][ix[a]] * J1[a][ix[a]];
      diag[p] = dd - 0.875 * AA[p] * pow(psi, -8.0) + matter_J(p, psi);
      if (fabs(F[p]) > res) res = fabs(F[p]);
    }
    if (res < tol) break;
    /* BiCGSTAB, Jacobi preconditioned, for J x = -F */
    for (long p = 0; p < NPT; p++) { x[p] = 0.0; r[p] = -F[p]; r0[p] = r[p]; pv[p] = 0.0; v[p] = 0.0; }
    double rho = 1.0, alpha = 1.0, omega = 1.0, bnorm = sqrt(dotp(r, r));
    for (int k = 0; k < maxit; k++) {
      double rho1 = dotp(r0, r);
      double beta = (rho1 / rho) * (alpha / omega);
      #pragma omp parallel for schedule(static)
      for (long p = 0; p < NPT; p++) { pv[p] = r[p] + beta * (pv[p] - omega * v[p]); y[p] = pv[p] / diag[p]; }
      apply_J(y, v, AA, psibl, u, tmp);
      alpha = rho1 / dotp(r0, v);
      #pragma omp parallel for schedule(static)
      for (long p = 0; p < NPT; p++) { s[p] = r[p] - alpha * v[p]; z[p] = s[p] / diag[p]; }
      apply_J(z, t, AA, psibl, u, tmp);
      double tt = dotp(t, t);
      omega = tt > 0 ? dotp(t, s) / tt : 0.0;
      #pragma omp parallel for schedule(static)
      for (long p = 0; p < NPT; p++) { x[p] += alpha * y[p] + omega * z[p]; r[p] = s[p] - omega * t[p]; }
      rho = rho1;
      if (sqrt(dotp(r, r)) < 1e-10 * bnorm) break;
    }
    for (long p = 0; p < NPT; p++) u[p] += x[p];
  }
  scalar_ghosts(u);
  free(F); free(r); free(r0); free(pv); free(v); free(s); free(t); free(x); free(tmp); free(diag); free(z); free(y);
  return res;
}

/* the BSSN state from psi = psibl + u and Bowen-York: chi = psi^-4, gt = delta, K = 0, At = psi^-6 Ahat,
   alpha = psi^-2 (the lapse "pre-collapsed"), beta = B = Gamma~ = 0 */
void nr_puncture_state(double *U, int n, const double *m, const double *pos, const double *mom, const double *spin,
                       const double *u) {
  #pragma omp parallel for schedule(static)
  for (long p = 0; p < NPT; p++) {
    int ix[3]; index_of(p, ix);
    double x[3] = {XC[0][ix[0]], XC[1][ix[1]], XC[2][ix[2]]}, Ah[3][3], psi;
    bowen_york(n, m, pos, mom, spin, x, Ah, &psi);
    psi += u ? u[p] : 0.0;
    for (int v = 0; v < NGRAV; v++) U[(long)v * NPT + p] = 0.0;
    U[CHI * NPT + p] = pow(psi, -4.0);
    U[GXX * NPT + p] = U[GYY * NPT + p] = U[GZZ * NPT + p] = 1.0;
    for (int i = 0; i < 3; i++) for (int j = i; j < 3; j++) U[(AXX + S2[i][j]) * NPT + p] = pow(psi, -6.0) * Ah[i][j];
    U[ALPHA * NPT + p] = pow(psi, -2.0);
  }
}

/* the sources of the fields at the present state (SRC), the right-hand side written to R and dropped */
void nr_matter_sources(double *U, double *R) {
  nr_symmetry(U);
  memset(SRC, 0, sizeof(double) * 10 * NPT);
  if (NMAT > 0) matter_all(U, R, SRC, NPT, NX, NG, STR, J1, J2);
  if (HYD >= 0) hydro_rhs(U, R);   /* a perfect fluid's share (its rates written to R and dropped) */
}

/* d rho / d psi by the difference quotient of two evaluations, psi = psibl + u and psi (1 + eps) */
void nr_drho(const double *rho0, const double *rho1, const double *psibl, const double *u, double eps, double *drho) {
  #pragma omp parallel for schedule(static)
  for (long p = 0; p < NPT; p++) drho[p] = (rho1[p] - rho0[p]) / ((psibl[p] + u[p]) * eps);
}
/* v = u (1 + eps) + psibl eps: the correction whose psi is psi (1 + eps) */
void nr_scale_u(const double *u, const double *psibl, double eps, double *v) {
  #pragma omp parallel for schedule(static)
  for (long p = 0; p < NPT; p++) v[p] = u[p] * (1.0 + eps) + psibl[p] * eps;
}

/* Charged punctures: Maxwell's field of n charges Q_k (Reissner-Nordstrom's Q, geometric Gaussian units) on the
   conformally flat slice gamma_ij = psi^4 delta_ij. The conformal field Et^i = sum_k Q_k (x - x_k)^i / (sqrt(4 pi)
   r_k^3) is divergence-free off the punctures; the physical field E^i = psi^-6 Et^i keeps sqrt(gamma) E^i = Et^i,
   so Gauss's law D_i E^i = 0 holds on the slice whatever psi is (Alcubierre, Degollado and Salgado 2009, Phys. Rev.
   D 80, 104022; Zilhao et al. 2012, Phys. Rev. D 85, 124062). The Lagrangian -F^2/4 is Heaviside-Lorentz, so E is
   the Gaussian field over sqrt(4 pi). The field's momentum per unit proper volume Pi^i = pi^i / sqrt(gamma) = -E^i
   is written to the three variables at pi_index (added to base, the momenta the world set itself); psi is read from
   chi = psi^-4 as it stands. The charge is wholly inside each puncture: the grid holds no charge density. */
void nr_charged_field(double *U, int n, const double *q, const double *pos, int pi_index, const double *base) {
  #pragma omp parallel for schedule(static)
  for (long p = 0; p < NPT; p++) {
    int ix[3]; index_of(p, ix);
    double x[3] = {XC[0][ix[0]], XC[1][ix[1]], XC[2][ix[2]]}, Et[3] = {0, 0, 0};
    for (int k = 0; k < n; k++) {
      double d[3], r2 = 0.0;
      for (int a = 0; a < 3; a++) { d[a] = x[a] - pos[3 * k + a]; r2 += d[a] * d[a]; }
      double r = sqrt(r2);
      if (r < 1e-12) continue;
      double c = q[k] / (sqrt(4.0 * 3.14159265358979323846) * r2 * r);
      for (int a = 0; a < 3; a++) Et[a] += c * d[a];
    }
    double psi6 = pow(U[CHI * NPT + p], 1.5);   /* psi^-6 */
    for (int a = 0; a < 3; a++)
      U[(long)(pi_index + a) * NPT + p] = (base ? base[(long)a * NPT + p] : 0.0) - psi6 * Et[a];
  }
}

/* Poisson's equation lap u = rhs on the flat grid (interior points), ghosts by reflection and the fall-off u ~ C/r;
   BiCGSTAB with the Jacobi preconditioner. Returns the final residual's max norm. */
/* the potential of rhs outside its support, u = -(1/4 pi) int rhs(x') / |x - x'| dV' to the quadrupole, at the outer
   ghosts (rhs's images in the mirror planes counted, even parity; a cartoon run's rings by dV = 2 pi x dx dz) */
static void multipole_ghosts(const double *rhs, double *ub) {
  double Q = 0.0, D[3] = {0, 0, 0}, M[3][3] = {{0}};
  int ns = 0, axes[3];
  for (int a = 0; a < 3; a++) if (SYM[a] && !(CARTOON && a == 1)) axes[ns++] = a;
  for (long p = 0; p < NPT; p++) {
    int ix[3]; index_of(p, ix);
    if (!is_interior(ix)) continue;
    if (CARTOON && ix[1] != NX[1] / 2) continue;
    double dV = 1.0 / (J1[0][ix[0]] * J1[2][ix[2]]);
    dV *= CARTOON ? 2.0 * 3.14159265358979323846 * XC[0][ix[0]] : 1.0 / J1[1][ix[1]];
    for (int im = 0; im < (1 << ns); im++) {
      double x[3] = {XC[0][ix[0]], XC[1][ix[1]], XC[2][ix[2]]};
      for (int c = 0; c < ns; c++) if (im & (1 << c)) x[axes[c]] = -x[axes[c]];
      double w = rhs[p] * dV;
      if (CARTOON) {   /* the ring at radius x: x and y average out of the dipole; the quadrupole's ring average */
        double rho2 = x[0] * x[0];
        Q += w; D[2] += w * x[2];
        M[2][2] += w * (2.0 * x[2] * x[2] - rho2);
        M[0][0] += w * (0.5 * rho2 - x[2] * x[2]) ; M[1][1] += w * (0.5 * rho2 - x[2] * x[2]);
        continue;
      }
      double r2 = x[0] * x[0] + x[1] * x[1] + x[2] * x[2];
      Q += w;
      for (int a = 0; a < 3; a++) { D[a] += w * x[a]; for (int b = 0; b < 3; b++) M[a][b] += w * (3.0 * x[a] * x[b] - (a == b ? r2 : 0.0)); }
    }
  }
  for (long p = 0; p < NPT; p++) {
    double x[3] = {XC[0][p % NX[0]], XC[1][(p / NX[0]) % NX[1]], XC[2][p / STR[2]]};
    double r2 = x[0] * x[0] + x[1] * x[1] + x[2] * x[2], r = sqrt(r2);
    double v = Q / r;
    for (int a = 0; a < 3; a++) v += D[a] * x[a] / (r2 * r);
    for (int a = 0; a < 3; a++) for (int b = 0; b < 3; b++) v += 0.5 * M[a][b] * x[a] * x[b] / (r2 * r2 * r);
    ub[p] = -v / (4.0 * 3.14159265358979323846);
  }
}

static int POISSON_MULTIPOLE = 0;
void nr_poisson_multipole(int on) { POISSON_MULTIPOLE = on; }

double nr_poisson(const double *rhs, double *u, int maxit) {
  double *ub = 0;
  if (POISSON_MULTIPOLE) {   /* Dirichlet ghosts from the source's multipoles; the iterates' ghosts zero */
    ub = calloc(NPT, sizeof(double));
    multipole_ghosts(rhs, ub);
    GHOST_DIRICHLET = 1; GHOST_VAL = ub;
  }
  double *r = calloc(NPT, sizeof(double)), *r0 = calloc(NPT, sizeof(double)), *pv = calloc(NPT, sizeof(double));
  double *v = calloc(NPT, sizeof(double)), *s = calloc(NPT, sizeof(double)), *t = calloc(NPT, sizeof(double));
  double *y = calloc(NPT, sizeof(double)), *z = calloc(NPT, sizeof(double)), *diag = calloc(NPT, sizeof(double));
  double *tmp = calloc(NPT, sizeof(double));
  RHO_ = 0; DRHO_ = 0;
  scalar_ghosts(u);
  GHOST_VAL = 0;
  for (long p = 0; p < NPT; p++) {
    int ix[3]; index_of(p, ix);
    if (!is_interior(ix)) { r[p] = 0.0; diag[p] = 1.0; continue; }
    double dd = 0.0;
    for (int a = 0; a < 3; a++) dd -= 2.0 * J1[a][ix[a]] * J1[a][ix[a]];
    diag[p] = dd;
    r[p] = rhs[p] - lap2(u, p, ix);
  }
  memcpy(r0, r, sizeof(double) * NPT);
  double rho = 1.0, alpha = 1.0, omega = 1.0, bnorm = sqrt(dotp(r, r)) + 1e-300;
  double *zero = calloc(NPT, sizeof(double)), *one = calloc(NPT, sizeof(double));
  for (long p = 0; p < NPT; p++) one[p] = 1.0;
  for (int k = 0; k < maxit; k++) {
    double rho1 = dotp(r0, r);
    double beta = (rho1 / rho) * (alpha / omega);
    for (long p = 0; p < NPT; p++) { pv[p] = r[p] + beta * (pv[p] - omega * v[p]); y[p] = pv[p] / diag[p]; }
    apply_J(y, v, zero, one, zero, tmp);
    alpha = rho1 / dotp(r0, v);
    for (long p = 0; p < NPT; p++) { s[p] = r[p] - alpha * v[p]; z[p] = s[p] / diag[p]; }
    apply_J(z, t, zero, one, zero, tmp);
    double tt = dotp(t, t);
    omega = tt > 0 ? dotp(t, s) / tt : 0.0;
    for (long p = 0; p < NPT; p++) { u[p] += alpha * y[p] + omega * z[p]; r[p] = s[p] - omega * t[p]; }
    rho = rho1;
    if (sqrt(dotp(r, r)) < 1e-12 * bnorm) break;
  }
  GHOST_VAL = ub;
  scalar_ghosts(u);
  double res = 0.0;
  for (long p = 0; p < NPT; p++) { int ix[3]; index_of(p, ix); if (is_interior(ix)) { double e = fabs(lap2(u, p, ix) - rhs[p]); if (e > res) res = e; } }
  free(r); free(r0); free(pv); free(v); free(s); free(t); free(y); free(z); free(diag); free(tmp); GHOST_DIRICHLET = 0; GHOST_VAL = 0; free(ub);
  free(zero); free(one);
  return res;
}

/* the gradient of a grid scalar at every point: fourth order inside, second order one-sided at the faces */
void nr_gradient(const double *f, double *gx, double *gy, double *gz) {
  double *g[3] = {gx, gy, gz};
  #pragma omp parallel for schedule(static)
  for (long p = 0; p < NPT; p++) {
    int ix[3]; index_of(p, ix);
    for (int a = 0; a < 3; a++) {
      long st = STR[a]; int i = ix[a]; double d;
      if (i >= 2 && i <= NX[a] - 3) d = D1(f, p, st);
      else if (i >= 1 && i <= NX[a] - 2) d = 0.5 * (f[p + st] - f[p - st]);
      else if (i >= 2) d = 0.5 * (3.0 * f[p] - 4.0 * f[p - st] + f[p - 2 * st]);
      else d = -0.5 * (3.0 * f[p] - 4.0 * f[p + st] + f[p + 2 * st]);
      g[a][p] = J1[a][i] * d;
    }
  }
}
