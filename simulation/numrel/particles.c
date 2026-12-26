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

/* the kernel's weight at coordinate distance r (normalized in flat coordinates) */
static inline double kernel(double r, double R) {
  if (r >= R) return 0.0;
  double u = 1.0 - r * r / (R * R);
  return u * u * u / (4.0 * 3.14159265358979323846 * R * R * R * 16.0 / 315.0);
}

/* The index range of the kernel's support along axis a (interior points only). */
static void support(int a, double c, double R, int *lo, int *hi) {
  double f0 = frac_index(a, c - R), f1 = frac_index(a, c + R);
  *lo = (int)floor(f0); *hi = (int)ceil(f1);
  if (*lo < NG) *lo = NG;
  if (*hi > NX[a] - NG - 1) *hi = NX[a] - NG - 1;
}

/* The kernel's weight at grid point (i, j, k) for a body at X: delta(r) dV, the cell's coordinate volume (a ring's,
   2 pi x dx dz, in a cartoon run). */
static double kernel_weight(const double *X, double R, int i, int j, int k, double *dl_out) {
  double xg[3] = {XC[0][i], XC[1][j], XC[2][k]}, r;
  if (CARTOON) r = sqrt(xg[0] * xg[0] + (xg[2] - X[2]) * (xg[2] - X[2]));
  else r = sqrt((xg[0] - X[0]) * (xg[0] - X[0]) + (xg[1] - X[1]) * (xg[1] - X[1]) + (xg[2] - X[2]) * (xg[2] - X[2]));
  double dl = kernel(r, R);
  *dl_out = dl;
  if (dl == 0.0) return 0.0;
  double dV = 1.0 / (J1[0][i] * J1[2][k]);
  dV *= CARTOON ? 2.0 * 3.14159265358979323846 * xg[0] : 1.0 / J1[1][j];
  return dl * dV;
}

static void support_box(const double *X, double R, int lo[3], int hi[3]) {
  for (int a = 0; a < 3; a++) support(a, X[a], R, &lo[a], &hi[a]);
  if (CARTOON) { lo[1] = hi[1] = NX[1] / 2; support(0, 0.0, R, &lo[0], &hi[0]); }
}

/* The sum of the weights: the kernel's integral as the grid sees it. The deposit divides by it, so a body puts
   exactly its charge and energy on the grid. Without it the cartoon's sum over the half line x > 0 of the odd
   integrand 2 pi x delta is the midpoint rule with an end term h^2 g'(0) / 24 = (9/24) (h / R)^2: 0.59 % too much
   charge at h = R / 8, and the pull between two bodies 1.2 % too strong (measured). */
static double kernel_sum(const double *X, double R) {
  int lo[3], hi[3];
  support_box(X, R, lo, hi);
  double s = 0.0, dl;
  for (int k = lo[2]; k <= hi[2]; k++) for (int j = lo[1]; j <= hi[1]; j++) for (int i = lo[0]; i <= hi[0]; i++)
    s += kernel_weight(X, R, i, j, k, &dl);
  return s;
}

void particles_deposit(const double *U, const double *ps) {
  if (EXT) memset(EXT, 0, sizeof(double) * 4 * NPT);
  for (int b = 0; b < NP; b++) {
    double vel[3], pi[3], E;
    body_velocity(U, ps, b, vel, pi, &E);
    const double *xb = ps + 6 * b;
    double R = PR[b];
    double norm = kernel_sum(xb, R);
    if (norm <= 0.0) continue;
    int lo[3], hi[3];
    support_box(xb, R, lo, hi);
    for (int k = lo[2]; k <= hi[2]; k++) for (int j = lo[1]; j <= hi[1]; j++) for (int i = lo[0]; i <= hi[0]; i++) {
      double dl, w = kernel_weight(xb, R, i, j, k, &dl);
      if (w == 0.0) continue;
      dl = dl / norm;   /* the coordinate density, normalized on the grid */
      long p = (long)k * STR[2] + (long)j * STR[1] + i;
      double chi = U[CHI * NPT + p]; if (chi < CHI_FLOOR) chi = CHI_FLOOR;
      double gt[6], gtu[3][3], det;
      for (int a = 0; a < 6; a++) gt[a] = U[(GXX + a) * NPT + p];
      invert_sym(gt, gtu, &det);
      double sg = sqrt(det) * pow(chi, -1.5), al = U[ALPHA * NPT + p];
      if (EXT) {
        EXT[p] += PQ[b] * dl / (al * sg);
        for (int a = 0; a < 3; a++) EXT[(1 + a) * NPT + p] += PQ[b] * vel[a] * dl / (al * sg);
      }
      if (GRAV_ON && SRC) {
        SRC[p] += E * dl / sg;
        for (int a = 0; a < 3; a++) SRC[(1 + a) * NPT + p] += pi[a] * dl / sg;
        for (int a = 0; a < 3; a++) for (int c = a; c < 3; c++) SRC[(4 + S2[a][c]) * NPT + p] += pi[a] * pi[c] / E * dl / sg;
      }
    }
  }
}

/* The force on body b, gathered with the deposit's own weights: f_i = sum_g w_g f_i(x_g) / sum_g w_g, w_g =
   delta(x_g - X) dV_g. The deposit puts q delta into the field equations; the body's equation from the same action
   reads the field through the same delta, so the pair is adjoint and the cloud's static self-field exerts no net
   force on it (the discrete Green's function is symmetric and the difference operator antisymmetric). Read at the
   centre alone, the self-field of an accelerating cloud acts with the cloud's potential at its centre, about 1.36
   times the self-energy's weight for this kernel: a larger electromagnetic mass than the cloud's own, which with
   a bare mass below it overshoots and turns the motion back (the fault this replaces).
   f_i(x) = -E d_i alpha + pi_k d_i beta^k - (alpha / 2E) d_i gamma^jk pi_j pi_k + q alpha (E_i + eps_ijk V^j B^k),
   with E and V = gamma^jk pi_k / E the body's (read at its centre), the fields' derivatives at x_g (fourth-order
   stencils). In a cartoon run the plane y = 0 holds rings: dV = 2 pi x dx dz and only f_z survives the ring. */
static void gather_force(const double *U, const double *ps, int b, const double pi[3], double E, double force[3]) {
  const double *X = ps + 6 * b;
  double R = PR[b], sw = 0.0, f[3] = {0, 0, 0};
  int lo[3], hi[3];
  support_box(X, R, lo, hi);
  int em = (PQ[b] != 0.0 && AIDX[0] >= 0 && VEL);
  for (int k = lo[2]; k <= hi[2]; k++) for (int j = lo[1]; j <= hi[1]; j++) for (int i = lo[0]; i <= hi[0]; i++) {
    int ix[3] = {i, j, k};
    long p = (long)k * STR[2] + (long)j * STR[1] + i;
    double dl, w = kernel_weight(X, R, i, j, k, &dl);
    if (w == 0.0) continue;
    /* the metric and its first derivatives at the grid point */
    double chi = U[CHI * NPT + p]; if (chi < CHI_FLOOR) chi = CHI_FLOOR;
    double gt[6], gtu[3][3], det, dchi[3], dgt[6][3], dal[3], dbe[3][3];
    for (int a = 0; a < 6; a++) gt[a] = U[(GXX + a) * NPT + p];
    invert_sym(gt, gtu, &det);
    deriv1(U + CHI * NPT, p, ix, dchi);
    for (int a = 0; a < 6; a++) deriv1(U + (GXX + a) * NPT, p, ix, dgt[a]);
    deriv1(U + ALPHA * NPT, p, ix, dal);
    for (int a = 0; a < 3; a++) deriv1(U + (BETAX + a) * NPT, p, ix, dbe[a]);
    double al = U[ALPHA * NPT + p], be[3] = {U[BETAX * NPT + p], U[(BETAX + 1) * NPT + p], U[(BETAX + 2) * NPT + p]};
    double gu[3][3];
    for (int a = 0; a < 3; a++) for (int c = 0; c < 3; c++) gu[a][c] = chi * gtu[a][c];
    double fg[3];
    for (int a = 0; a < 3; a++) {
      double v = -E * dal[a];
      for (int c = 0; c < 3; c++) v += pi[c] * dbe[c][a];
      for (int c = 0; c < 3; c++) for (int d = 0; d < 3; d++) {
        double dgtu = 0.0;
        for (int e = 0; e < 3; e++) for (int h = 0; h < 3; h++) dgtu -= gtu[c][e] * gtu[d][h] * dgt[S2[e][h]][a];
        double dgu = dchi[a] * gtu[c][d] + chi * dgtu;
        v -= al / (2.0 * E) * dgu * pi[c] * pi[d];
      }
      fg[a] = v;
    }
    if (em) {
      double gA[3][3], Ei[3], F[3][3], Bu[3], V[3], gAt[3] = {0, 0, 0};
      for (int c = 0; c < 3; c++) deriv1(U + (long)AIDX[c] * NPT, p, ix, gA[c]);   /* gA[c][a] = d_a A_c */
      if (ATIDX >= 0) deriv1(U + (long)ATIDX * NPT, p, ix, gAt);
      double sg = sqrt(det) * pow(chi, -1.5);
      for (int a = 0; a < 3; a++) for (int c = 0; c < 3; c++) F[a][c] = gA[c][a] - gA[a][c];
      for (int a = 0; a < 3; a++) {
        Ei[a] = gAt[a] - VEL[(long)VIDX[a] * NPT + p];
        for (int c = 0; c < 3; c++) Ei[a] -= F[a][c] * be[c];
        Ei[a] /= al;
      }
      Bu[0] = F[1][2] / sg; Bu[1] = F[2][0] / sg; Bu[2] = F[0][1] / sg;
      for (int a = 0; a < 3; a++) { V[a] = 0.0; for (int c = 0; c < 3; c++) V[a] += gu[a][c] * pi[c] / E; }
      double VxB[3] = {sg * (V[1] * Bu[2] - V[2] * Bu[1]), sg * (V[2] * Bu[0] - V[0] * Bu[2]), sg * (V[0] * Bu[1] - V[1] * Bu[0])};
      for (int a = 0; a < 3; a++) fg[a] += PQ[b] * al * (Ei[a] + VxB[a]);
    }
    for (int a = 0; a < 3; a++) f[a] += w * fg[a];
    sw += w;
  }
  for (int a = 0; a < 3; a++) force[a] = sw > 0.0 ? f[a] / sw : 0.0;
  if (CARTOON) { force[0] = force[1] = 0.0; }
}

void particles_rhs(const double *U, const double *ps, double *dps) {
  for (int b = 0; b < NP; b++) {
    double vel[3], pi[3], E, force[3];
    body_velocity(U, ps, b, vel, pi, &E);
    gather_force(U, ps, b, pi, E, force);
    for (int i = 0; i < 3; i++) {
      dps[6 * b + i] = vel[i];
      dps[6 * b + 3 + i] = force[i];
      if (CARTOON && i < 2) { dps[6 * b + i] = 0.0; dps[6 * b + 3 + i] = 0.0; }  /* on the axis by symmetry */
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

/* the bodies' rates (dx/dt, dpi/dt; 6 per body) on the slice as it stands: the deposit, the fields' velocities and
   the gathered force, as one RK stage reads them (for readings: the force on each body now) */
void nr_body_rates(double *U, double *R, double *out) {
  nr_symmetry(U);
  PSTAGE = PS;
  nr_rhs(U, R, 0);
  particles_rhs(U, PS, out);
}
