"""Tier 18a's fit of a distance table: chi-square with the absolute magnitude marginalised analytically.

Each supernova gives an observed distance modulus mu_i, with a diagonal standard uncertainty sigma_i, and a
model's mu_model_i. The absolute magnitude M and the Hubble constant enter the observed modulus only as one
additive offset Delta, common to every supernova: mu_i = mu_model_i(Omega_m) + Delta. With residuals
r_i = mu_i - mu_model_i and weights w_i = 1 / sigma_i^2, the chi-square is

  chi^2(Delta) = sum_i w_i (r_i - Delta)^2.

Marginalising over Delta with a flat prior: the integral of exp(-chi^2 / 2) over Delta is a Gaussian, with the
exponent's minimum at Delta_hat = sum w r / sum w. Completing the square gives

  chi^2_marg = sum w r^2 - (sum w r)^2 / sum w,

plus a constant, sqrt(2 pi / sum w), that does not depend on Omega_m (the weights do not). So the scan's chi^2
is chi^2_marg, and the Delta-profile minimum is the same expression.

Assumption A18.2: the covariance is diagonal (the release's statistical and systematic errors are taken as
independent per supernova); the release's full covariance matrix is not used, so correlated errors are left out.
"""

TIER = (18, "a")  # the tier that introduced this module

from physics.cosmology.expansion.friedmann import distance_modulus


def marginal_chi2(observed, sigmas, model):
    """chi^2 with the offset marginalised: observed and model are sequences of moduli, sigmas the diagonal errors."""
    # A18.2: diagonal errors only; the off-diagonal covariance is not in this sum
    sum_w = sum_wr = sum_wr2 = 0.0
    for mu, s, m in zip(observed, sigmas, model):
        w = 1.0 / (s * s)
        r = mu - m
        sum_w += w
        sum_wr += w * r
        sum_wr2 += w * r * r
    return sum_wr2 - sum_wr * sum_wr / sum_w


def scan_flat_lcdm(zs, observed, sigmas, omega_grid, H0=70.0):
    """chi^2 for flat LambdaCDM (Omega_Lambda = 1 - Omega_m, radiation neglected) at each Omega_m in the grid."""
    out = []
    for om in omega_grid:
        model = [distance_modulus(z, H0=H0, Om=om) for z in zs]
        out.append((om, marginal_chi2(observed, sigmas, model)))
    return out


def chi2_at(zs, observed, sigmas, Om, OL, H0=70.0):
    """chi^2 for a fixed model, given by Omega_m and Omega_Lambda (the curvature is 1 - Om - OL)."""
    model = [distance_modulus(z, H0=H0, Om=Om, OL=OL) for z in zs]
    return marginal_chi2(observed, sigmas, model)
