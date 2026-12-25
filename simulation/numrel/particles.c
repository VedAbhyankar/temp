/* Point bodies: each a mass m and a charge q, moving by Hamilton's equations of its action
       S = -m int dtau + q int A_mu dx^mu
   in the 3+1 split (with the temporal gauge A_t = 0 of the field theories here):
       H = alpha E - beta^i pi_i,   pi_i = p_i - q A_i,   E = sqrt(m^2 + gamma^ij pi_i pi_j),
       dx^i/dt = alpha gamma^ij pi_j / E - beta^i,
       dp_i/dt = -E d_i alpha + pi_k d_i beta^k - (alpha / 2E) d_i gamma^jk pi_j pi_k + q (dx^j/dt) d_i A_j.
   The state carries the kinetic momentum pi, not p: in the temporal gauge a charge at rest has A = -E t growing
   without bound around it, and p = pi + q A would carry that growth (and its interpolation error) into the
   motion. With d_t A_i = -alpha E_i - beta^j F_ji (from E_i = F_i_mu n^mu), Hamilton's equations become
       dpi_i/dt = -E d_i alpha + pi_k d_i beta^k - (alpha / 2E) d_i gamma^jk pi_j pi_k
                  + q alpha (E_i + eps_ijk V^j B^k),   V^j = gamma^jk pi_k / E,  B^k = eps^kij d_i A_j,
   the Lorentz force in the 3+1 split; E_i is read from the field's velocities (VEL) and B from A's gradient.
   The same action gives what the bodies put into the fields: the current J^mu = q (dx^mu/dt) delta / (alpha sqrt
   gamma) in the field's coupling A_mu J^mu, and the stress-energy of dust, rho = E delta / sqrt gamma,
   S_i = pi_i delta / sqrt gamma, S_ij = pi_i pi_j / E delta / sqrt gamma, gravity's source. A point is spread over a
   smooth kernel delta = (1 - r^2/R^2)^3 / (4 pi R^3 16/315) of coordinate radius R (a few grid spacings): the
   bodies are resolved clouds, and R is their stated size.

   State per body: x, y, z, p_x, p_y, p_z. Interpolation: tricubic, with the analytic derivative of the Lagrange
   basis for gradients (as nr_horizon_data). */

static double *PQ = 0, *PM = 0, *PR = 0;   /* charge, mass, kernel radius per body */
static int AIDX[3] = {-1, -1, -1};          /* the grid variables of A_x, A_y, A_z, or -1 */
static int VIDX[3] = {-1, -1, -1};          /* their velocity arrays in VEL */
static int ATIDX = -1;                      /* A_t when it is evolved (the Lorenz gauge), or -1 */
void nr_set_potential_index(int at) { ATIDX = at; }

void nr_set_particles(int n, double *ps, double *q, double *m, double *r, int ax, int ay, int az, double *ext,
                      int vx, int vy, int vz) {
  NP = n; PS = ps; PSTAGE = ps; PQ = q; PM = m; PR = r; AIDX[0] = ax; AIDX[1] = ay; AIDX[2] = az; EXT = ext;
  VIDX[0] = vx; VIDX[1] = vy; VIDX[2] = vz;
}

/* value and gradient of grid variable v at x (reflected into the evolved region with the variable's parity) */
static void interp_ag(const double *g, int pv, const double *xin, double *val, double *grad);
static void interp_vg(const double *U, int v, const double *xin, double *val, double *grad) {
  interp_ag(U + (long)v * NPT, v, xin, val, grad);
}
/* value and gradient of the grid array g (parity of grid variable pv) at x */
static void interp_ag(const double *g, int pv, const double *xin, double *val, double *grad) {
  int v = pv;
  double x[3] = {xin[0], xin[1], xin[2]};
  int refl[3] = {0, 0, 0};
  for (int a = 0; a < 3; a++) if (SYM[a] && !(CARTOON && a == 1) && x[a] < 0) { x[a] = -x[a]; refl[a] = 1; }
  /* four points about the place; where the place is a grid point (the axis's plane y = 0 of a cartoon run) five
     points centred on it, so the derivative of an even function there is zero, not an O(h^3) remainder */
  int base[3], np_[3]; double w[3][5], dw[3][5];
  for (int a = 0; a < 3; a++) {
    double fi = frac_index(a, x[a]);
    double dfi = (frac_index(a, x[a] + 1e-6) - frac_index(a, x[a] - 1e-6)) / 2e-6;
    int r = (int)floor(fi + 0.5);
    if (fabs(fi - r) < 1e-9 && r >= 2 && r <= NX[a] - 3) {
      np_[a] = 5; base[a] = r - 2;
      double cw[5] = {0, 0, 1, 0, 0}, cd[5] = {1.0 / 12, -8.0 / 12, 0, 8.0 / 12, -1.0 / 12};
      for (int l = 0; l < 5; l++) { w[a][l] = cw[l]; dw[a][l] = cd[l] * dfi; }
      continue;
    }
    int b = (int)floor(fi) - 1; if (b < 0) b = 0; if (b > NX[a] - 4) b = NX[a] - 4;
    base[a] = b; np_[a] = 4;
    double t = fi - b;
    for (int l = 0; l < 4; l++) {
      double ww = 1.0, dd = 0.0;
      for (int m = 0; m < 4; m++) if (m != l) ww *= (t - m) / (double)(l - m);
      for (int k = 0; k < 4; k++) {
        if (k == l) continue;
        double pr = 1.0 / (double)(l - k);
        for (int m = 0; m < 4; m++) if (m != l && m != k) pr *= (t - m) / (double)(l - m);
        dd += pr;
      }
      w[a][l] = ww; dw[a][l] = dd * dfi;
    }
  }
  double s = 0, sx = 0, sy = 0, sz = 0;
  for (int k = 0; k < np_[2]; k++) for (int j = 0; j < np_[1]; j++) {
    long row = (long)(base[2] + k) * STR[2] + (long)(base[1] + j) * STR[1] + base[0];
    for (int i = 0; i < np_[0]; i++) {
      double f = g[row + i];
      s += w[0][i] * w[1][j] * w[2][k] * f;
      sx += dw[0][i] * w[1][j] * w[2][k] * f;
      sy += w[0][i] * dw[1][j] * w[2][k] * f;
      sz += w[0][i] * w[1][j] * dw[2][k] * f;
    }
  }
  int sign = 1;
  for (int a = 0; a < 3; a++) if (refl[a]) sign *= PAR[v * 3 + a];
  double gr[3] = {sx, sy, sz};
  for (int a = 0; a < 3; a++) if (refl[a]) gr[a] = -gr[a];
  *val = sign * s;
  for (int a = 0; a < 3; a++) grad[a] = sign * gr[a];
}

/* the metric and its gradient at a point: alpha, beta^i, gamma^ij and their derivatives */
static void metric_at(const double *U, const double *x, double *al, double dal[3], double be[3], double dbe[3][3],
                      double gu[3][3], double dgu[3][3][3]) {
  double chi, dchi[3], gt[6], dgt[6][3];
  interp_vg(U, ALPHA, x, al, dal);
  for (int i = 0; i < 3; i++) interp_vg(U, BETAX + i, x, &be[i], dbe[i]);
  interp_vg(U, CHI, x, &chi, dchi);
  if (chi < CHI_FLOOR) chi = CHI_FLOOR;
  for (int a = 0; a < 6; a++) interp_vg(U, GXX + a, x, &gt[a], dgt[a]);
  double gtu[3][3], det;
  invert_sym(gt, gtu, &det);
  for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) {
    gu[i][j] = chi * gtu[i][j];
    for (int k = 0; k < 3; k++) {
      double dgtu = 0.0;
      for (int a = 0; a < 3; a++) for (int b = 0; b < 3; b++) dgtu -= gtu[i][a] * gtu[j][b] * dgt[S2[a][b]][k];
      dgu[i][j][k] = dchi[k] * gtu[i][j] + chi * dgtu;   /* d_k gamma^ij */
    }
  }
}

/* x and the kinetic momentum pi in the state: dx/dt and E */
static void body_velocity(const double *U, const double *ps, int b, double vel[3], double pi[3], double *E) {
  const double *x = ps + 6 * b;
  double al, dal[3], be[3], dbe[3][3], gu[3][3], dgu[3][3][3];
  metric_at(U, x, &al, dal, be, dbe, gu, dgu);
  for (int i = 0; i < 3; i++) pi[i] = ps[6 * b + 3 + i];
  double e2 = PM[b] * PM[b];
  for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) e2 += gu[i][j] * pi[i] * pi[j];
  *E = sqrt(e2);
  for (int i = 0; i < 3; i++) { vel[i] = -be[i]; for (int j = 0; j < 3; j++) vel[i] += al * gu[i][j] * pi[j] / *E; }
}

void particles_rhs(const double *U, const double *ps, double *dps) {
  for (int b = 0; b < NP; b++) {
    const double *x = ps + 6 * b;
    double al, dal[3], be[3], dbe[3][3], gu[3][3], dgu[3][3][3];
    metric_at(U, x, &al, dal, be, dbe, gu, dgu);
    double vel[3], pi[3], E;
    body_velocity(U, ps, b, vel, pi, &E);
    double force[3] = {0, 0, 0};
    if (PQ[b] != 0.0 && AIDX[0] >= 0 && VEL) {
      double A[3], gA[3][3], vA[3], gv[3];
      for (int j = 0; j < 3; j++) {
        interp_vg(U, AIDX[j], x, &A[j], gA[j]);         /* gA[j][i] = d_i A_j */
        interp_ag(VEL + (long)VIDX[j] * NPT, AIDX[j], x, &vA[j], gv);
      }
      double chi, dchi[3], gt[6], dummy[3], gtu[3][3], det;
      interp_vg(U, CHI, x, &chi, dchi);
      if (chi < CHI_FLOOR) chi = CHI_FLOOR;
      for (int a = 0; a < 6; a++) interp_vg(U, GXX + a, x, &gt[a], dummy);
      invert_sym(gt, gtu, &det);
      double sg = sqrt(det) * pow(chi, -1.5);
      double F[3][3], Ei[3], Bu[3], V[3];
      for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) F[i][j] = gA[j][i] - gA[i][j];
      double At = 0.0, gAt[3] = {0, 0, 0};
      if (ATIDX >= 0) interp_vg(U, ATIDX, x, &At, gAt);
      for (int i = 0; i < 3; i++) { Ei[i] = gAt[i] - vA[i]; for (int j = 0; j < 3; j++) Ei[i] -= F[i][j] * be[j]; Ei[i] /= al; }
      Bu[0] = (F[1][2]) / sg; Bu[1] = (F[2][0]) / sg; Bu[2] = (F[0][1]) / sg;   /* B^k = eps^kij d_i A_j */
      for (int j = 0; j < 3; j++) { V[j] = 0.0; for (int k = 0; k < 3; k++) V[j] += gu[j][k] * pi[k] / E; }
      /* eps_ijk V^j B^k with eps_ijk = sqrt(gamma) [ijk] */
      double VxB[3] = {sg * (V[1] * Bu[2] - V[2] * Bu[1]), sg * (V[2] * Bu[0] - V[0] * Bu[2]), sg * (V[0] * Bu[1] - V[1] * Bu[0])};
      for (int i = 0; i < 3; i++) force[i] = PQ[b] * al * (Ei[i] + VxB[i]);
    }
    for (int i = 0; i < 3; i++) {
      dps[6 * b + i] = vel[i];
      if (CARTOON && i < 2) { dps[6 * b + i] = 0.0; dps[6 * b + 3 + i] = 0.0; continue; }  /* on the axis by symmetry */
      double f = -E * dal[i] + force[i];
      for (int k = 0; k < 3; k++) f += pi[k] * dbe[k][i];
      for (int j = 0; j < 3; j++) for (int k = 0; k < 3; k++) f -= al / (2.0 * E) * dgu[j][k][i] * pi[j] * pi[k];
      dps[6 * b + 3 + i] = f;
    }
  }
}

/* the kernel's weight at coordinate distance r (normalized in flat coordinates) */
static inline double kernel(double r, double R) {
  if (r >= R) return 0.0;
  double u = 1.0 - r * r / (R * R);
  return u * u * u / (4.0 * 3.14159265358979323846 * R * R * R * 16.0 / 315.0);
}

void particles_deposit(const double *U, const double *ps) {
  if (EXT) memset(EXT, 0, sizeof(double) * 4 * NPT);
  for (int b = 0; b < NP; b++) {
    double vel[3], pi[3], E;
    body_velocity(U, ps, b, vel, pi, &E);
    const double *xb = ps + 6 * b;
    double R = PR[b];
    #pragma omp parallel for schedule(static)
    for (long p = 0; p < NPT; p++) {
      int ix[3]; index_of(p, ix);
      if (!is_interior(ix)) continue;
      double xg[3] = {XC[0][ix[0]], XC[1][ix[1]], XC[2][ix[2]]};
      double r2 = 0.0;
      for (int a = 0; a < 3; a++) {
        double d = xg[a] - xb[a];
        r2 += d * d;
      }
      double r = sqrt(r2);
      if (CARTOON) {   /* the plane y = 0 holds the ring at rho = x: the body sits on the axis */
        double rr = sqrt(xg[0] * xg[0] + (xg[2] - xb[2]) * (xg[2] - xb[2]));
        r = rr;
      }
      double dl = kernel(r, R);
      if (dl == 0.0) continue;
      double chi = U[CHI * NPT + p]; if (chi < CHI_FLOOR) chi = CHI_FLOOR;
      double gt[6], gtu[3][3], det;
      for (int a = 0; a < 6; a++) gt[a] = U[(GXX + a) * NPT + p];
      invert_sym(gt, gtu, &det);
      double sg = sqrt(det) * pow(chi, -1.5), al = U[ALPHA * NPT + p];
      if (EXT) {
        EXT[p] += PQ[b] * dl / (al * sg);
        for (int i = 0; i < 3; i++) EXT[(1 + i) * NPT + p] += PQ[b] * vel[i] * dl / (al * sg);
      }
      if (GRAV_ON && SRC) {
        SRC[p] += E * dl / sg;
        for (int i = 0; i < 3; i++) SRC[(1 + i) * NPT + p] += pi[i] * dl / sg;
        for (int i = 0; i < 3; i++) for (int j = i; j < 3; j++) SRC[(4 + S2[i][j]) * NPT + p] += pi[i] * pi[j] / E * dl / sg;
      }
    }
  }
}

/* the electric field E_i, the magnetic field B^k and A_i at a point (for readings) */
void nr_field_at(double *U, double x0, double y0, double z0, double *out) {
  double x[3] = {x0, y0, z0};
  for (int i = 0; i < 9; i++) out[i] = 0.0;
  if (AIDX[0] < 0 || !VEL) return;
  double al, dal[3], be[3], dbe[3][3], gu[3][3], dgu[3][3][3];
  metric_at(U, x, &al, dal, be, dbe, gu, dgu);
  double A[3], gA[3][3], vA[3], gv[3];
  for (int j = 0; j < 3; j++) { interp_vg(U, AIDX[j], x, &A[j], gA[j]); interp_ag(VEL + (long)VIDX[j] * NPT, AIDX[j], x, &vA[j], gv); }
  double At = 0.0, gAt[3] = {0, 0, 0};
  if (ATIDX >= 0) interp_vg(U, ATIDX, x, &At, gAt);
  for (int i = 0; i < 3; i++) { out[i] = (gAt[i] - vA[i]) / al; out[6 + i] = A[i]; }
  out[3] = gA[2][1] - gA[1][2]; out[4] = gA[0][2] - gA[2][0]; out[5] = gA[1][0] - gA[0][1];
}
