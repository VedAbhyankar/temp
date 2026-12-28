"""Gravity from the Einstein-Hilbert action, in the 3+1 split, as the evolution equations the engine steps.

1. The action. S = (1/16 pi) int R sqrt(-g) d^4x + S_matter (G = c = 1). Varying g gives G_mu_nu = 8 pi T_mu_nu,
   with T from S_matter (action.py, rule 4).

2. ADM (Arnowitt, Deser & Misner 1962). With the metric in lapse alpha, shift beta^i and spatial metric gamma_ij,
   the Gauss-Codazzi relations write sqrt(-g) R = alpha sqrt(gamma) (R^(3) + K_ij K^ij - K^2) plus a total
   derivative, K_ij = -(1/2 alpha)(d_t gamma_ij - D_i beta_j - D_j beta_i) the extrinsic curvature. The momentum of
   gamma_ij is pi^ij = -sqrt(gamma)(K^ij - gamma^ij K)/16 pi; alpha and beta^i carry no momentum and are Lagrange
   multipliers, whose equations are the constraints
       H = R^(3) + K^2 - K_ij K^ij - 16 pi rho = 0,     M_i = D_j (K^j_i - delta^j_i K) - 8 pi S_i = 0,
   and Hamilton's equations are
       d_t gamma_ij = -2 alpha K_ij + D_i beta_j + D_j beta_i,
       d_t K_ij = -D_i D_j alpha + alpha (R_ij - 2 K_ik K^k_j + K K_ij) + L_beta K_ij - 8 pi alpha (S_ij - gamma_ij (S - rho)/2).
   The same equations follow from the engine's FieldTheory route; they are written out here because the next step
   is not mechanical.

3. BSSN (Shibata & Nakamura 1995; Baumgarte & Shapiro 1999). ADM as written is weakly hyperbolic and its numerical
   solutions grow without bound. The cure is a change of variables and the addition of the constraints:
       chi = gamma^(-1/3),  gt_ij = chi gamma_ij (det gt = 1),  K = gamma^ij K_ij,  At_ij = chi (K_ij - gamma_ij K/3),
       Gt^i = gt^jk Gt^i_jk = -d_j gt^ij (an evolved variable; its definition is a constraint),
   and the momentum constraint added to the evolution of Gt^i. The equations (bssn_core.c implements these terms one
   for one; advection beta^k d_k by lopsided stencils):
       d_t chi = beta^k d_k chi + (2/3) chi (alpha K - d_k beta^k)
       d_t gt_ij = beta^k d_k gt_ij - 2 alpha At_ij + gt_ik d_j beta^k + gt_jk d_i beta^k - (2/3) gt_ij d_k beta^k
       d_t K = beta^k d_k K - D^i D_i alpha + alpha (At_ij At^ij + K^2/3) + 4 pi alpha (rho + S)
       d_t At_ij = beta^k d_k At_ij + chi [-D_i D_j alpha + alpha (R_ij - 8 pi S_ij)]^TF + alpha (K At_ij - 2 At_ik At^k_j)
                   + At_ik d_j beta^k + At_jk d_i beta^k - (2/3) At_ij d_k beta^k
       d_t Gt^i = beta^k d_k Gt^i - Gt^k d_k beta^i + (2/3) Gt^i d_k beta^k + gt^jk d_j d_k beta^i + (1/3) gt^ij d_j d_k beta^k
                  - 2 At^ij d_j alpha + 2 alpha (Gt^i_jk At^jk - (3/2) At^ij d_j chi / chi - (2/3) gt^ij d_j K) - 16 pi alpha gt^ij S_j
   with R_ij = Rt_ij + R^chi_ij: the conformal Ricci tensor (with Gt^i in its derivative term) and the conformal
   factor's part in phi = -ln(chi)/4,
       R^phi_ij = -2 Dt_i Dt_j phi - 2 gt_ij Dt^k Dt_k phi + 4 Dt_i phi Dt_j phi - 4 gt_ij Dt^k phi Dt_k phi.
   The choice of chi (Campanelli et al. 2006) keeps the variables finite at a puncture, where gamma diverges.

4. The gauge: the coordinates are free, and a choice that avoids the singularity and keeps the grid steady is part
   of the method. 1+log slicing d_t alpha = beta^k d_k alpha - 2 alpha K (Bona et al. 1995) lets the lapse collapse
   inside a horizon; the Gamma-driver d_t beta^i = beta^k d_k beta^i + (3/4) B^i, d_t B^i = beta^k d_k B^i + d_t Gt^i
   - beta^k d_k Gt^i - eta B^i (Alcubierre et al. 2003; van Meter et al. 2006) drives Gt^i to rest and lets the
   punctures move with the shift (Baker et al. 2006; Campanelli et al. 2006). eta has units of inverse mass.

5. Numerics: fourth-order finite differences, sixth-order Kreiss-Oliger dissipation, RK4 in time (method of lines),
   Sommerfeld's outgoing condition at the outer faces, det gt = 1 and tr At = 0 imposed after each stage. The
   constraints are monitored during the run without being imposed: their size is the run's own error estimate.

The named functions below are the pointwise laws the kernels use, in floats, for checks and readings.
"""

TIER = (15, "d")  # the tier that introduced this module

import math

PI = math.pi


def hamiltonian_constraint(ricci_scalar, trK, AtAt, rho):
    """H = R + (2/3) K^2 - At_ij At^ij - 16 pi rho (the BSSN form of R + K^2 - K_ij K^ij - 16 pi rho)."""
    return ricci_scalar + 2.0 / 3.0 * trK * trK - AtAt - 16 * PI * rho


def one_plus_log(alpha, trK, advection=0.0):
    """d_t alpha for 1+log slicing."""
    return advection - 2.0 * alpha * trK


def gamma_driver(B, advection=0.0):
    """d_t beta^i = (3/4) B^i (+ advection)."""
    return advection + 0.75 * B


def chi_of(gamma_det):
    """chi = det(gamma)^(-1/3)."""
    return gamma_det ** (-1.0 / 3.0)
