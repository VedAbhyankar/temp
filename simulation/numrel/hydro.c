/* A perfect fluid on the evolving geometry: relativistic hydrodynamics in flux-conservative form.

   The fluid is its stress-energy T^mu^nu = rho h u^mu u^nu + p g^mu^nu and its rest-mass current rho u^mu; the
   equations are their conservation, nabla_mu T^mu^nu = 0 and nabla_mu (rho u^mu) = 0, written in the 3+1 split as
   (Banyuls, Font, Ibanez, Marti & Miralles 1997; Font 2008, Living Rev. Relativity 11, 7, section 2.2)
       d_t (sqrt(gamma) U) + d_i (sqrt(gamma) F^i) = sqrt(gamma) Sigma,
   U = (D, S_j, tau) = (rho W, rho h W^2 v_j, rho h W^2 - p - D),
   F^i = U (alpha v^i - beta^i) + (0, alpha p delta^i_j, alpha p v^i),
   Sigma_D = 0,
   Sigma_Sj = (1/2) alpha S^ik d_j gamma_ik + S_i d_j beta^i - (tau + D) d_j alpha,
   Sigma_tau = alpha S^ij K_ij - S^j d_j alpha,
   with v^i the velocity an Eulerian observer measures, W = 1/sqrt(1 - v_i v^i), h = 1 + eps + p / rho, and
   S^ij = rho h W^2 v^i v^j + p gamma^ij. A static fluid (v = 0) obeys d_j p = -rho h d_j ln alpha, the
   Tolman-Oppenheimer-Volkoff balance; the geometry's terms enter only through Sigma, so the same code holds on any
   slice. The fluid sources gravity through n_mu n_nu T^mu^nu = tau + D, S_i, and S_ij = rho h W^2 v_i v_j + p gamma_ij.

   Equation of state: the ideal gas p = (Gamma - 1) rho eps (a polytrope p = K rho^Gamma as its isentropic case).
   Discretization: finite volumes. The primitive variables (rho, v^i, p) are reconstructed to the cell faces by the
   monotonized-central limiter (van Leer 1977), the face metric is the mean of its two cells', and the flux is HLLE's
   (Harten, Lax & van Leer 1983; Einfeldt 1988) with the characteristic speeds of the 3+1 equations (Font 2008,
   eqs. 41-42). The sources use the fourth-order centred derivatives of the metric. The result is second order where
   the flow is smooth and first order at a shock or the star's surface; the method-of-lines RK4 steps it with the
   geometry.

   Conserved to primitive: Newton's method on the pressure (Font 2008, section 2.2.4; the derivative
   v^2 c_s^2 - 1). Atmosphere: where D falls below rho_atm the fluid is replaced by a static atmosphere of density
   rho_atm and pressure K rho_atm^Gamma (a vacuum the scheme cannot represent; its mass is the method's error, stated
   with each run). */

static double GAM = 2.0, RHO_ATM = 1e-10, K_ATM = 100.0;
static double *PRIM = 0;                /* 6 * NPT: rho, v^x, v^y, v^z, p, eps */
static double *FLX = 0;                 /* 5 * NPT: the flux at face i + 1/2 along the axis being swept */

void nr_set_fluid(int hyd, double gam, double rho_atm, double k_atm) {
  HYD = hyd; GAM = gam; RHO_ATM = rho_atm; K_ATM = k_atm;
  if (hyd >= 0 && !PRIM) { PRIM = calloc(6 * NPT, sizeof(double)); FLX = calloc(5 * NPT, sizeof(double)); }
}

static inline void metric_here(const double *U, long p, double *al, double be[3], double gd[3][3], double gu[3][3],
                               double *sg) {
  double chi = U[CHI * NPT + p]; if (chi < CHI_FLOOR) chi = CHI_FLOOR;
  double gt[6], gtu[3][3], det;
  for (int a = 0; a < 6; a++) gt[a] = U[(GXX + a) * NPT + p];
  invert_sym(gt, gtu, &det);
  for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) { gd[i][j] = gt[S2[i][j]] / chi; gu[i][j] = chi * gtu[i][j]; }
  *al = U[ALPHA * NPT + p];
  for (int i = 0; i < 3; i++) be[i] = U[(BETAX + i) * NPT + p];
  *sg = sqrt(det) * pow(chi, -1.5);
}

static inline void atmosphere(double *U, long p, double sg, double *pr) {
  double rho = RHO_ATM, P = K_ATM * pow(RHO_ATM, GAM), eps = P / ((GAM - 1.0) * rho);
  pr[0] = rho; pr[1] = pr[2] = pr[3] = 0.0; pr[4] = P; pr[5] = eps;
  U[HYD * NPT + p] = sg * rho;
  for (int i = 1; i <= 3; i++) U[(HYD + i) * NPT + p] = 0.0;
  U[(HYD + 4) * NPT + p] = sg * rho * eps;
}

/* the primitive variables at every point from the conserved ones; resets the atmosphere's conserved values */
static void hydro_prims(double *U) {
  #pragma omp parallel for schedule(static)
  for (long p = 0; p < NPT; p++) {
    double al, be[3], gd[3][3], gu[3][3], sg, pr[6];
    metric_here(U, p, &al, be, gd, gu, &sg);
    double D = U[HYD * NPT + p] / sg, S[3], tau = U[(HYD + 4) * NPT + p] / sg;
    for (int i = 0; i < 3; i++) S[i] = U[(HYD + 1 + i) * NPT + p] / sg;
    if (!(D > RHO_ATM * 1.0001) || !(tau > 0.0)) { atmosphere(U, p, sg, pr); for (int k = 0; k < 6; k++) PRIM[k * NPT + p] = pr[k]; continue; }
    double S2 = 0.0;
    for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) S2 += gu[i][j] * S[i] * S[j];
    double pmin = sqrt(S2) - tau - D; if (pmin < 0.0) pmin = 0.0;
    double P = PRIM[4 * NPT + p];
    if (!(P > pmin)) P = fmax(pmin * 1.000001, (GAM - 1.0) * tau);
    double rho = D, W = 1.0, eps = 0.0;
    int ok = 0;
    for (int it = 0; it < 60; it++) {
      double Q = tau + D + P, v2 = S2 / (Q * Q);
      if (v2 >= 1.0) v2 = 1.0 - 1e-12;
      W = 1.0 / sqrt(1.0 - v2); rho = D / W;
      eps = (tau + D * (1.0 - W) + P * (1.0 - W * W)) / (D * W);
      double h = 1.0 + eps + P / rho, cs2 = GAM * P / (rho * h);
      double f = (GAM - 1.0) * rho * eps - P, df = v2 * cs2 - 1.0;
      double Pn = P - f / df;
      if (Pn <= pmin) Pn = 0.5 * (P + pmin);
      if (fabs(Pn - P) <= 1e-13 * (P + 1e-300)) { P = Pn; ok = 1; break; }
      P = Pn;
    }
    if (!ok || !(eps > 0.0) || !(rho > RHO_ATM)) { atmosphere(U, p, sg, pr); for (int k = 0; k < 6; k++) PRIM[k * NPT + p] = pr[k]; continue; }
    double Q = tau + D + P;
    PRIM[p] = rho;
    for (int i = 0; i < 3; i++) { double v = 0.0; for (int j = 0; j < 3; j++) v += gu[i][j] * S[j]; PRIM[(1 + i) * NPT + p] = v / Q; }
    PRIM[4 * NPT + p] = P; PRIM[5 * NPT + p] = eps;
  }
}

static inline double mc(double a, double b, double c) {   /* monotonized-central slope of (b - a, c - b) */
  double l = b - a, r = c - b;
  if (l * r <= 0.0) return 0.0;
  double s = 0.5 * (l + r), m = 2.0 * fmin(fabs(l), fabs(r));
  return (s > 0 ? 1.0 : -1.0) * fmin(fabs(s), m);
}

/* the undensitized conserved state, the flux along axis a and the two characteristic speeds, from primitives */
static void face_state(const double pr[5], int a, double al, const double be[3], const double gd[3][3],
                       const double gu[3][3], double U5[5], double F5[5], double *lp, double *lm) {
  double rho = pr[0], v[3] = {pr[1], pr[2], pr[3]}, P = pr[4];
  double vd[3], v2 = 0.0;
  for (int i = 0; i < 3; i++) { vd[i] = 0.0; for (int j = 0; j < 3; j++) vd[i] += gd[i][j] * v[j]; v2 += vd[i] * v[i]; }
  if (v2 >= 1.0) v2 = 1.0 - 1e-12;
  double W = 1.0 / sqrt(1.0 - v2), eps = P / ((GAM - 1.0) * rho), h = 1.0 + eps + P / rho;
  double D = rho * W, rhW2 = rho * h * W * W;
  U5[0] = D; for (int i = 0; i < 3; i++) U5[1 + i] = rhW2 * vd[i]; U5[4] = rhW2 - P - D;
  double tv = al * v[a] - be[a];
  for (int k = 0; k < 5; k++) F5[k] = U5[k] * tv;
  F5[1 + a] += al * P;
  F5[4] += al * P * v[a];
  double cs2 = GAM * P / (rho * h);
  double disc = cs2 * (1.0 - v2) * (gu[a][a] * (1.0 - v2 * cs2) - v[a] * v[a] * (1.0 - cs2));
  if (disc < 0.0) disc = 0.0;
  double den = 1.0 - v2 * cs2;
  *lp = al / den * (v[a] * (1.0 - cs2) + sqrt(disc)) - be[a];
  *lm = al / den * (v[a] * (1.0 - cs2) - sqrt(disc)) - be[a];
}

/* the fluid's right-hand side (fluxes and sources) at interior points, and its share of gravity's sources */
static void hydro_rhs(const double *Uc, double *R) {
  double *U = (double *)Uc;
  hydro_prims(U);
  #pragma omp parallel for schedule(static)
  for (long p = 0; p < NPT; p++) {
    int ix[3]; index_of(p, ix);
    if (!is_interior(ix)) continue;
    for (int k = 0; k < 5; k++) R[(HYD + k) * NPT + p] = 0.0;
  }
  for (int a = 0; a < 3; a++) {
    long s = STR[a];
    #pragma omp parallel for schedule(static)
    for (long p = 0; p < NPT; p++) {
      int ix[3]; index_of(p, ix);
      int inside = 1;
      for (int b = 0; b < 3; b++) {
        if (b == a) { if (ix[b] < NG - 1 || ix[b] > NX[b] - NG - 1) inside = 0; }
        else if (ix[b] < NG || ix[b] >= NX[b] - NG) inside = 0;
      }
      if (CARTOON && ix[1] != NX[1] / 2 && a != 1) inside = 0;
      if (CARTOON && a == 1 && !(ix[1] == NX[1] / 2 || ix[1] == NX[1] / 2 - 1)) inside = 0;
      if (!inside) continue;
      double prL[5], prR[5];
      int vars[5] = {0, 1, 2, 3, 4};
      for (int k = 0; k < 5; k++) {
        const double *f = PRIM + (long)vars[k] * NPT;
        prL[k] = f[p] + 0.5 * mc(f[p - s], f[p], f[p + s]);
        prR[k] = f[p + s] - 0.5 * mc(f[p], f[p + s], f[p + 2 * s]);
      }
      /* the face's metric: the mean of its two cells' */
      double al0, be0[3], gd0[3][3], gu0[3][3], sg0, al1, be1[3], gd1[3][3], gu1[3][3], sg1;
      metric_here(U, p, &al0, be0, gd0, gu0, &sg0);
      metric_here(U, p + s, &al1, be1, gd1, gu1, &sg1);
      double al = 0.5 * (al0 + al1), be[3], gd[3][3], gu[3][3], sg = 0.5 * (sg0 + sg1);
      for (int i = 0; i < 3; i++) { be[i] = 0.5 * (be0[i] + be1[i]); for (int j = 0; j < 3; j++) { gd[i][j] = 0.5 * (gd0[i][j] + gd1[i][j]); gu[i][j] = 0.5 * (gu0[i][j] + gu1[i][j]); } }
      for (int side = 0; side < 2; side++) {   /* a reconstructed state faster than light: first order there */
        double *pr = side ? prR : prL;
        double v2 = 0.0;
        for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) v2 += gd[i][j] * pr[1 + i] * pr[1 + j];
        if (v2 >= 1.0 || pr[0] <= 0.0 || pr[4] <= 0.0) {
          long q = side ? p + s : p;
          for (int k = 0; k < 5; k++) pr[k] = PRIM[(long)vars[k] * NPT + q];
        }
      }
      double UL[5], UR[5], FL[5], FR[5], lpL, lmL, lpR, lmR;
      face_state(prL, a, al, be, gd, gu, UL, FL, &lpL, &lmL);
      face_state(prR, a, al, be, gd, gu, UR, FR, &lpR, &lmR);
      double lp = fmax(0.0, fmax(lpL, lpR)), lm = fmin(0.0, fmin(lmL, lmR));
      for (int k = 0; k < 5; k++) {
        double F = (lp - lm > 0.0) ? (lp * FL[k] - lm * FR[k] + lp * lm * (UR[k] - UL[k])) / (lp - lm) : 0.5 * (FL[k] + FR[k]);
        FLX[(long)k * NPT + p] = sg * F;
      }
    }
    #pragma omp parallel for schedule(static)
    for (long p = 0; p < NPT; p++) {
      int ix[3]; index_of(p, ix);
      if (!is_interior(ix)) continue;
      if (CARTOON && ix[1] != NX[1] / 2) continue;
      double j = (CARTOON && a == 1) ? 1.0 / (XC[1][ix[1] + 1] - XC[1][ix[1]]) : J1[a][ix[a]];
      for (int k = 0; k < 5; k++) R[(HYD + k) * NPT + p] -= j * (FLX[(long)k * NPT + p] - FLX[(long)k * NPT + p - s]);
    }
  }
  /* sources, and the fluid's stress-energy for gravity */
  #pragma omp parallel for schedule(static)
  for (long p = 0; p < NPT; p++) {
    int ix[3]; index_of(p, ix);
    if (!is_interior(ix)) continue;
    if (CARTOON && ix[1] != NX[1] / 2) continue;
    double al, be[3], gd[3][3], gu[3][3], sg;
    metric_here(U, p, &al, be, gd, gu, &sg);
    double rho = PRIM[p], v[3] = {PRIM[NPT + p], PRIM[2 * NPT + p], PRIM[3 * NPT + p]}, P = PRIM[4 * NPT + p];
    double eps = PRIM[5 * NPT + p], h = 1.0 + eps + P / rho, vd[3], v2 = 0.0;
    for (int i = 0; i < 3; i++) { vd[i] = 0.0; for (int k = 0; k < 3; k++) vd[i] += gd[i][k] * v[k]; v2 += vd[i] * v[i]; }
    double W2 = 1.0 / (1.0 - v2), rhW2 = rho * h * W2, E = rhW2 - P;
    double chi = U[CHI * NPT + p]; if (chi < CHI_FLOOR) chi = CHI_FLOOR;
    double dchi[3], dgt[6][3], dal[3], dbe[3][3];
    deriv1(U + CHI * NPT, p, ix, dchi);
    for (int c = 0; c < 6; c++) deriv1(U + (GXX + c) * NPT, p, ix, dgt[c]);
    deriv1(U + ALPHA * NPT, p, ix, dal);
    for (int c = 0; c < 3; c++) deriv1(U + (BETAX + c) * NPT, p, ix, dbe[c]);
    double Sup[3][3], Sd[3];
    for (int i = 0; i < 3; i++) { Sd[i] = rhW2 * vd[i]; for (int k = 0; k < 3; k++) Sup[i][k] = rhW2 * v[i] * v[k] + P * gu[i][k]; }
    for (int jj = 0; jj < 3; jj++) {
      double s = -E * dal[jj];
      for (int i = 0; i < 3; i++) s += Sd[i] * dbe[i][jj];
      for (int i = 0; i < 3; i++) for (int k = 0; k < 3; k++) {
        double gt_ik = U[(GXX + S2[i][k]) * NPT + p];
        double dg = dgt[S2[i][k]][jj] / chi - gt_ik * dchi[jj] / (chi * chi);
        s += 0.5 * al * Sup[i][k] * dg;
      }
      R[(HYD + 1 + jj) * NPT + p] += sg * s;
    }
    double trK = U[TRK * NPT + p], st = 0.0;
    for (int i = 0; i < 3; i++) for (int k = 0; k < 3; k++) {
      double Kik = (U[(AXX + S2[i][k]) * NPT + p] + U[(GXX + S2[i][k]) * NPT + p] * trK / 3.0) / chi;
      st += al * Sup[i][k] * Kik;
    }
    for (int i = 0; i < 3; i++) st -= rhW2 * v[i] * dal[i];
    R[(HYD + 4) * NPT + p] += sg * st;
    if (GRAV_ON && SRC) {
      SRC[p] += E;
      for (int i = 0; i < 3; i++) SRC[(1 + i) * NPT + p] += Sd[i];
      for (int i = 0; i < 3; i++) for (int k = i; k < 3; k++) SRC[(4 + S2[i][k]) * NPT + p] += rhW2 * vd[i] * vd[k] + P * gd[i][k];
    }
  }
}

/* the fluid's primitive variables now (6 per point: rho, v^x, v^y, v^z, p, eps), for readings */
void nr_fluid_prims(double *U, double *out) {
  if (HYD < 0) return;
  nr_symmetry(U);
  hydro_prims(U);
  memcpy(out, PRIM, sizeof(double) * 6 * NPT);
}
