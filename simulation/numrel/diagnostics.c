/* Diagnostics: the electric and magnetic parts of the Weyl tensor on the grid, Psi4 on spheres, values at points.

   In vacuum the Weyl tensor's electric part E_ij = C_aibj n^a n^b and magnetic part B_ij = *C_aibj n^a n^b follow from
   the 3+1 data (Gauss-Codazzi; e.g. Friedrich 1996, Alcubierre's text section 8.7):
       E_ij = R_ij + K K_ij - K_ik K^k_j,     B_ij = eps_(i|^kl D_k K_l|j).
   Psi4 = (E_ij - i B_ij) mbar^i mbar^j on the quasi-Kinnersley frame built at each point by Gram-Schmidt in the
   physical metric from the radial vector, the azimuthal vector (-y, x, 0) and their cross product (Baker,
   Campanelli & Lousto 2002), m = (e_theta + i e_phi)/sqrt 2. */

static void geometry(const double *U, long p, const int *ix, double Ric[3][3], double Gam[3][3][3],
                     double gam[3][3], double gamu[3][3], double Kij[3][3], double dKij[3][3][3]) {
#define FF(v) (U + (long)(v) * NPT)
  double chi = U[CHI * NPT + p];
  if (chi < CHI_FLOOR) chi = CHI_FLOOR;
  double gt[6], At[6], Gt[3], trK = U[TRK * NPT + p];
  for (int a = 0; a < 6; a++) { gt[a] = U[(GXX + a) * NPT + p]; At[a] = U[(AXX + a) * NPT + p]; }
  for (int a = 0; a < 3; a++) Gt[a] = U[(GAMX + a) * NPT + p];
  (void)Gt;
  double dchi[3], dgt[6][3], dGt[3][3], dAt[6][3], dK[3], ddchi[3][3], ddgt[6][3][3];
  deriv1(FF(CHI), p, ix, dchi); deriv2(FF(CHI), p, ix, ddchi); deriv1(FF(TRK), p, ix, dK);
  for (int a = 0; a < 6; a++) { deriv1(FF(GXX + a), p, ix, dgt[a]); deriv2(FF(GXX + a), p, ix, ddgt[a]); deriv1(FF(AXX + a), p, ix, dAt[a]); }
  for (int a = 0; a < 3; a++) deriv1(FF(GAMX + a), p, ix, dGt[a]);
  double gtu[3][3], det, g[3][3];
  invert_sym(gt, gtu, &det);
  for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) g[i][j] = gt[S2[i][j]];
  double Gl[3][3][3], G2[3][3][3], Gd[3];
  for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) for (int k = 0; k < 3; k++)
    Gl[i][j][k] = 0.5 * (dgt[S2[i][k]][j] + dgt[S2[i][j]][k] - dgt[S2[j][k]][i]);
  for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) for (int k = 0; k < 3; k++) {
    double s = 0.0; for (int l = 0; l < 3; l++) s += gtu[i][l] * Gl[l][j][k]; G2[i][j][k] = s;
  }
  for (int i = 0; i < 3; i++) { double s = 0.0; for (int j = 0; j < 3; j++) for (int k = 0; k < 3; k++) s += gtu[j][k] * G2[i][j][k]; Gd[i] = s; }
  double Rt[3][3];
  for (int i = 0; i < 3; i++) for (int j = i; j < 3; j++) {
    double s = 0.0;
    for (int l = 0; l < 3; l++) for (int m = 0; m < 3; m++) s -= 0.5 * gtu[l][m] * ddgt[S2[i][j]][l][m];
    for (int k = 0; k < 3; k++) s += 0.5 * (g[k][i] * dGt[k][j] + g[k][j] * dGt[k][i]);
    for (int k = 0; k < 3; k++) s += 0.5 * Gd[k] * (Gl[i][j][k] + Gl[j][i][k]);
    for (int l = 0; l < 3; l++) for (int m = 0; m < 3; m++) {
      double t = 0.0;
      for (int k = 0; k < 3; k++) t += G2[k][l][i] * Gl[j][k][m] + G2[k][l][j] * Gl[i][k][m] + G2[k][i][m] * Gl[k][l][j];
      s += gtu[l][m] * t;
    }
    Rt[i][j] = Rt[j][i] = s;
  }
  double dphi[3], Dphi[3][3], lapphi = 0.0, dphi2 = 0.0;
  for (int i = 0; i < 3; i++) dphi[i] = -dchi[i] / (4.0 * chi);
  for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) {
    double s = -ddchi[i][j] / (4.0 * chi) + dchi[i] * dchi[j] / (4.0 * chi * chi);
    for (int k = 0; k < 3; k++) s -= G2[k][i][j] * dphi[k];
    Dphi[i][j] = s;
  }
  for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) { lapphi += gtu[i][j] * Dphi[i][j]; dphi2 += gtu[i][j] * dphi[i] * dphi[j]; }
  for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++)
    Ric[i][j] = Rt[i][j] - 2.0 * Dphi[i][j] - 2.0 * g[i][j] * lapphi + 4.0 * dphi[i] * dphi[j] - 4.0 * g[i][j] * dphi2;
  double up[3];
  for (int k = 0; k < 3; k++) { up[k] = 0.0; for (int l = 0; l < 3; l++) up[k] += gtu[k][l] * dphi[l]; }
  for (int k = 0; k < 3; k++) for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++)
    Gam[k][i][j] = G2[k][i][j] + 2.0 * ((k == i) * dphi[j] + (k == j) * dphi[i] - g[i][j] * up[k]);
  for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) {
    gam[i][j] = g[i][j] / chi; gamu[i][j] = chi * gtu[i][j];
    double a = At[S2[i][j]] + g[i][j] * trK / 3.0;
    Kij[i][j] = a / chi;
    for (int k = 0; k < 3; k++)
      dKij[k][i][j] = (dAt[S2[i][j]][k] + dgt[S2[i][j]][k] * trK / 3.0 + g[i][j] * dK[k] / 3.0) / chi - a * dchi[k] / (chi * chi);
  }
#undef FF
}

/* E_ij (6) and B_ij (6) into EB (12 * NPT) at interior points */
void nr_weyl(double *U, double *EB) {
  nr_symmetry(U);
  #pragma omp parallel for schedule(dynamic, 64)
  for (long p = 0; p < NPT; p++) {
    int ix[3]; index_of(p, ix);
    if (!is_interior(ix)) { for (int a = 0; a < 12; a++) EB[(long)a * NPT + p] = 0.0; continue; }
    double Ric[3][3], Gam[3][3][3], gam[3][3], gamu[3][3], K[3][3], dK[3][3][3];
    geometry(U, p, ix, Ric, Gam, gam, gamu, K, dK);
    double trK = 0.0, Km[3][3];
    for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) { trK += gamu[i][j] * K[i][j]; }
    for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) { Km[i][j] = 0.0; for (int k = 0; k < 3; k++) Km[i][j] += gamu[i][k] * K[k][j]; }
    double DK[3][3][3];   /* D_k K_lj */
    for (int k = 0; k < 3; k++) for (int l = 0; l < 3; l++) for (int j = 0; j < 3; j++) {
      double s = dK[k][l][j];
      for (int m = 0; m < 3; m++) s -= Gam[m][k][l] * K[m][j] + Gam[m][k][j] * K[l][m];
      DK[k][l][j] = s;
    }
    double sg = sqrt(gam[0][0] * (gam[1][1] * gam[2][2] - gam[1][2] * gam[2][1]) - gam[0][1] * (gam[1][0] * gam[2][2] - gam[1][2] * gam[2][0])
                     + gam[0][2] * (gam[1][0] * gam[2][1] - gam[1][1] * gam[2][0]));
    double epsu[3][3][3];  /* eps_i^kl */
    static const int LC[3][3][3] = {{{0,0,0},{0,0,1},{0,-1,0}},{{0,0,-1},{0,0,0},{1,0,0}},{{0,1,0},{-1,0,0},{0,0,0}}};
    for (int i = 0; i < 3; i++) for (int k = 0; k < 3; k++) for (int l = 0; l < 3; l++) {
      double s = 0.0;
      for (int a = 0; a < 3; a++) for (int b = 0; b < 3; b++) s += gamu[k][a] * gamu[l][b] * LC[i][a][b];
      epsu[i][k][l] = sg * s;
    }
    for (int i = 0; i < 3; i++) for (int j = i; j < 3; j++) {
      double e = Ric[i][j] + trK * K[i][j];
      for (int k = 0; k < 3; k++) e -= K[i][k] * Km[k][j];
      double b = 0.0;
      for (int k = 0; k < 3; k++) for (int l = 0; l < 3; l++) b += 0.5 * (epsu[i][k][l] * DK[k][l][j] + epsu[j][k][l] * DK[k][l][i]);
      EB[(long)S2[i][j] * NPT + p] = e;
      EB[(long)(6 + S2[i][j]) * NPT + p] = b;
    }
  }
}

/* the fractional index of coordinate x on axis a: cubic Lagrange through the four coordinates around it */
static double frac_index(int a, double x) {
  int lo = 0, hi = NX[a] - 1;
  while (hi - lo > 1) { int mid = (lo + hi) / 2; if (XC[a][mid] <= x) lo = mid; else hi = mid; }
  int b = lo - 1; if (b < 0) b = 0; if (b > NX[a] - 4) b = NX[a] - 4;
  double s = 0.0;
  for (int l = 0; l < 4; l++) {
    double w = 1.0;
    for (int m = 0; m < 4; m++) if (m != l) w *= (x - XC[a][b + m]) / (XC[a][b + l] - XC[a][b + m]);
    s += w * (b + l);
  }
  return s;
}

/* values of nf fields (each NPT long, from base F) at n points, reflected into the evolved region with the parity
   table par[f*3 + axis] (a pseudotensor carries an extra sign, folded into its table), tricubic Lagrange */
void nr_interp(const double *F, int nf, const int *par, long n, const double *xs, const double *ys, const double *zs, double *out) {
  #pragma omp parallel for schedule(static)
  for (long q = 0; q < n; q++) {
    double x[3] = {xs[q], ys[q], zs[q]};
    int refl[3] = {0, 0, 0};
    for (int a = 0; a < 3; a++) if (SYM[a] && x[a] < 0) { x[a] = -x[a]; refl[a] = 1; }
    int base[3]; double w[3][4];
    for (int a = 0; a < 3; a++) {
      double fi = frac_index(a, x[a]);
      int b = (int)floor(fi) - 1; if (b < 0) b = 0; if (b > NX[a] - 4) b = NX[a] - 4;
      base[a] = b;
      double t = fi - b;
      for (int l = 0; l < 4; l++) { double ww = 1.0; for (int m = 0; m < 4; m++) if (m != l) ww *= (t - m) / (double)(l - m); w[a][l] = ww; }
    }
    for (int f = 0; f < nf; f++) {
      double s = 0.0;
      const double *g = F + (long)f * NPT;
      for (int k = 0; k < 4; k++) for (int j = 0; j < 4; j++) {
        long row = (long)(base[2] + k) * STR[2] + (long)(base[1] + j) * STR[1] + base[0];
        double wjk = w[2][k] * w[1][j];
        for (int i = 0; i < 4; i++) s += wjk * w[0][i] * g[row + i];
      }
      int sign = 1;
      for (int a = 0; a < 3; a++) if (refl[a]) sign *= par[f * 3 + a];
      out[q * nf + f] = sign * s;
    }
  }
}

/* Psi4 at n points from the interpolated metric (chi, gt) and EB; out holds re, im pairs */
void nr_psi4_points(const double *U, const double *EB, const int *park, long n, const double *xs, const double *ys,
                    const double *zs, double *out) {
  /* fields: chi, gt (6), E (6), B (6) = 19, parity table park (19 * 3) from the caller */
  /* interpolate chi and gt from U (CHI .. GZZ are contiguous, 7 fields), E and B from EB (12) */
  double *v1 = malloc(sizeof(double) * 7 * n), *v2 = malloc(sizeof(double) * 12 * n);
  nr_interp(U, 7, park, n, xs, ys, zs, v1);
  nr_interp(EB, 12, park + 21, n, xs, ys, zs, v2);
  for (long q = 0; q < n; q++) {
    double chi = v1[q * 7]; if (chi < CHI_FLOOR) chi = CHI_FLOOR;
    double gam[3][3], E[3][3], B[3][3];
    for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) {
      gam[i][j] = v1[q * 7 + 1 + S2[i][j]] / chi;
      E[i][j] = v2[q * 12 + S2[i][j]]; B[i][j] = v2[q * 12 + 6 + S2[i][j]];
    }
    double x = xs[q], y = ys[q], z = zs[q];
    double vr[3] = {x, y, z}, vp[3] = {-y, x, 0.0}, vt[3];
    double gu[3][3], d6[6] = {gam[0][0], gam[0][1], gam[0][2], gam[1][1], gam[1][2], gam[2][2]}, det;
    invert_sym(d6, gu, &det);
    double sg = sqrt(det);
    /* vt^i = gamma^ia eps_abc vp^b vr^c */
    double cr[3] = {vp[1] * vr[2] - vp[2] * vr[1], vp[2] * vr[0] - vp[0] * vr[2], vp[0] * vr[1] - vp[1] * vr[0]};
    for (int i = 0; i < 3; i++) { vt[i] = 0.0; for (int a = 0; a < 3; a++) vt[i] += sg * gu[i][a] * cr[a]; }
#define DOT(u, w) ({ double _s = 0.0; for (int _i = 0; _i < 3; _i++) for (int _j = 0; _j < 3; _j++) _s += gam[_i][_j] * (u)[_i] * (w)[_j]; _s; })
    double nr = sqrt(DOT(vr, vr)); for (int i = 0; i < 3; i++) vr[i] /= nr;
    double a1 = DOT(vp, vr); for (int i = 0; i < 3; i++) vp[i] -= a1 * vr[i];
    double np = sqrt(DOT(vp, vp)); for (int i = 0; i < 3; i++) vp[i] /= np;
    double b1 = DOT(vt, vr), b2 = DOT(vt, vp); for (int i = 0; i < 3; i++) vt[i] -= b1 * vr[i] + b2 * vp[i];
    double nt = sqrt(DOT(vt, vt)); for (int i = 0; i < 3; i++) vt[i] /= nt;
#undef DOT
    double Ett = 0, Epp = 0, Etp = 0, Btt = 0, Bpp = 0, Btp = 0;
    for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) {
      Ett += E[i][j] * vt[i] * vt[j]; Epp += E[i][j] * vp[i] * vp[j]; Etp += E[i][j] * vt[i] * vp[j];
      Btt += B[i][j] * vt[i] * vt[j]; Bpp += B[i][j] * vp[i] * vp[j]; Btp += B[i][j] * vt[i] * vp[j];
    }
    /* E(mbar, mbar) = (Ett - Epp)/2 - i Etp, the same for B; Psi4 = E(mbar,mbar) - i B(mbar,mbar) */
    out[2 * q] = 0.5 * (Ett - Epp) - Btp;
    out[2 * q + 1] = -Etp - 0.5 * (Btt - Bpp);
  }
  free(v1); free(v2);
}

/* At n points: gamma_ij (6), gamma^ij (6), Gamma^k_ij (18, k major then the pair), K_ij (6), K (1): 37 values, from
   the tricubic interpolants of chi, gt, At, K and their analytic derivatives (the derivative of the Lagrange basis,
   with d index / dx from the cubic inverse of the coordinate). For the apparent-horizon finder. Reflections map a
   point into the evolved region; the parities of chi, gt (even, by component count) apply, and a derivative along a
   reflected axis takes one more sign. In an axisymmetric run the points lie on the meridian y = 0 with x >= 0, where
   the planes y != 0 filled by rotation give the y derivatives. */
void nr_horizon_data(const double *U, const int *par, long n, const double *xs, const double *ys, const double *zs, double *out) {
  #pragma omp parallel for schedule(static)
  for (long q = 0; q < n; q++) {
    double x[3] = {xs[q], ys[q], zs[q]};
    int refl[3] = {0, 0, 0};
    for (int a = 0; a < 3; a++) if (SYM[a] && !(CARTOON && a == 1) && x[a] < 0) { x[a] = -x[a]; refl[a] = 1; }
    int base[3]; double w[3][4], dw[3][4];
    for (int a = 0; a < 3; a++) {
      double fi = frac_index(a, x[a]);
      double fip = frac_index(a, x[a] + 1e-6), fim = frac_index(a, x[a] - 1e-6);
      double dfi = (fip - fim) / 2e-6;
      int b = (int)floor(fi) - 1; if (b < 0) b = 0; if (b > NX[a] - 4) b = NX[a] - 4;
      base[a] = b;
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
    /* values and gradients of the 14 fields chi, gt(6), At(6), K */
    int fld[14] = {CHI, GXX, GXY, GXZ, GYY, GYZ, GZZ, AXX, AXY, AXZ, AYY, AYZ, AZZ, TRK};
    double val[14], grad[14][3];
    for (int f = 0; f < 14; f++) {
      const double *g = U + (long)fld[f] * NPT;
      double s = 0, sx = 0, sy = 0, sz = 0;
      for (int k = 0; k < 4; k++) for (int j = 0; j < 4; j++) {
        long row = (long)(base[2] + k) * STR[2] + (long)(base[1] + j) * STR[1] + base[0];
        for (int i = 0; i < 4; i++) {
          double v = g[row + i];
          s += w[0][i] * w[1][j] * w[2][k] * v;
          sx += dw[0][i] * w[1][j] * w[2][k] * v;
          sy += w[0][i] * dw[1][j] * w[2][k] * v;
          sz += w[0][i] * w[1][j] * dw[2][k] * v;
        }
      }
      int sign = 1;
      for (int a = 0; a < 3; a++) if (refl[a]) sign *= par[fld[f] * 3 + a];
      double gr[3] = {sx, sy, sz};
      for (int a = 0; a < 3; a++) if (refl[a]) gr[a] = -gr[a];
      val[f] = sign * s;
      for (int a = 0; a < 3; a++) grad[f][a] = sign * gr[a];
    }
    double chi = val[0] < CHI_FLOOR ? CHI_FLOOR : val[0];
    double gt[3][3], At[3][3], dgt[3][3][3];
    for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) {
      gt[i][j] = val[1 + S2[i][j]]; At[i][j] = val[7 + S2[i][j]];
      for (int k = 0; k < 3; k++) dgt[i][j][k] = grad[1 + S2[i][j]][k];
    }
    double gam[3][3], gamu[3][3], d6[6];
    for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) gam[i][j] = gt[i][j] / chi;
    for (int a = 0; a < 6; a++) { int I[6] = {0,0,0,1,1,2}, J[6] = {0,1,2,1,2,2}; d6[a] = gam[I[a]][J[a]]; }
    double det; invert_sym(d6, gamu, &det);
    double dgam[3][3][3];
    for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) for (int k = 0; k < 3; k++)
      dgam[i][j][k] = dgt[i][j][k] / chi - gt[i][j] * grad[0][k] / (chi * chi);
    double *o = out + q * 37;
    for (int a = 0; a < 6; a++) { int I[6] = {0,0,0,1,1,2}, J[6] = {0,1,2,1,2,2}; o[a] = gam[I[a]][J[a]]; o[6 + a] = gamu[I[a]][J[a]]; }
    for (int k = 0; k < 3; k++) for (int a = 0; a < 6; a++) {
      int I[6] = {0,0,0,1,1,2}, J[6] = {0,1,2,1,2,2}, i = I[a], j = J[a];
      double s = 0;
      for (int l = 0; l < 3; l++) s += 0.5 * gamu[k][l] * (dgam[l][i][j] + dgam[l][j][i] - dgam[i][j][l]);
      o[12 + 6 * k + a] = s;
    }
    double trK = val[13];
    for (int a = 0; a < 6; a++) { int I[6] = {0,0,0,1,1,2}, J[6] = {0,1,2,1,2,2}; o[30 + a] = (At[I[a]][J[a]] + gt[I[a]][J[a]] * trK / 3.0) / chi; }
    o[36] = trK;
  }
}

/* per variable over the evolved points: the largest magnitude (infinity for a value that is not a number) and the
   point that holds it, out[2 v] and out[2 v + 1] */
void nr_scan(const double *U, double *out) {
  #pragma omp parallel for schedule(static)
  for (int v = 0; v < NVAR; v++) {
    double mx = -1.0; long at = 0;
    for (long p = 0; p < NPT; p++) {
      int ix[3]; index_of(p, ix);
      if (!is_interior(ix) || (CARTOON && ix[1] != NX[1] / 2)) continue;
      double a = fabs(U[(long)v * NPT + p]);
      if (!(a <= 1e300)) a = INFINITY;
      if (a > mx) { mx = a; at = p; }
    }
    out[2 * v] = mx; out[2 * v + 1] = (double)at;
  }
}
