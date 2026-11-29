"""Tier 18c's optical depth to Thomson scattering, and the redshift where it reaches one: last scattering, a labelled
estimate (A18.6).

    tau(z) = integral from 0 to z of n_e sigma_T c / ((1 + z') H(z')) dz'

with n_e = x_e n_H from Saha's equilibrium (recombination.py), sigma_T = 8 pi r_e^2 / 3 (Tier 17b), and
H(z) = H_0 sqrt(Omega_r (1 + z)^4 + Omega_m (1 + z)^3 + Omega_Lambda), flat. The integral is taken in s = ln(1 + z),
where dz / (1 + z) = ds, by Simpson's rule on PANELS panels; the error is estimated by Richardson's rule, the difference
between PANELS and 2 PANELS divided by 15.

Labelled estimate: the redshift where tau = 1 is a visibility threshold, not Planck's z_*, which is the peak of the
visibility function (Planck 2018 VI, Section 3). The range covers the three inputs of recombination.py over their 3
sigma boxes, H_0 and Omega_m over theirs (Planck 2018 Table 2, the column of z_*), and the quadrature error. tau falls
as H rises, and H rises with H_0 and with Omega_m at every z, so over those two inputs the redshift of tau = 1 is least at
(low H_0, low Omega_m) and greatest at (high H_0, high Omega_m); the range takes those two corners at each corner of the
other three. They are taken as independent, which widens the range (Planck's H_0 and Omega_m are anti-correlated).
"""

TIER = (18, "c")  # the tier that introduced this module

import math

from physics.electromagnetism.charge.units import SPEED_OF_LIGHT
from physics.fields.qed.klein_nishina import thomson_cross_section
from physics.cosmology.expansion.units import MEGAPARSEC_M
from physics.cosmology.recombination.recombination import (
    BOX_SIGMAS,
    OMEGA_B_H2,
    T0_FIRAS,
    Y_P,
    free_electron_fraction,
    hydrogen_density,
)

H0_KM_PER_S_PER_MPC = 67.36  # Planck 2018 Table 2 (record PLANCK_H0), central value
H0_SIGMA_KM_PER_S_PER_MPC = 0.54  # its standard uncertainty, the same record
OMEGA_M = 0.3153  # Planck 2018 Table 2 (record PLANCK_OMEGA_M), central value
OMEGA_M_SIGMA = 0.0073  # its standard uncertainty, the same record
OMEGA_R = 9.1e-5  # photons and three massless neutrinos (docs/notes/tier_notes/tier18a.md)
SIGMA_T = thomson_cross_section()  # m^2
LIGHT_SPEED = SPEED_OF_LIGHT.value  # m/s, exact
TAU_TARGET = 1.0
TAU_BRACKET = (300.0, 2000.0)  # tau is below 1 at the low end and above it at the high end (A18.6 refuses otherwise)
BISECTION_STEPS = 60
PANELS = 400  # Simpson's panels in s = ln(1 + z)


def _check_flat(omega_m):
    """A18.6: the optical depth takes a flat universe with Omega_Lambda = 1 - Omega_m - Omega_r at least zero."""
    omega_lambda = 1.0 - omega_m - OMEGA_R
    if not (0.0 < omega_m < 1.0 and omega_lambda >= 0.0):
        raise ValueError(f"A18.6: the optical depth takes flat LambdaCDM with Omega_Lambda >= 0, not {omega_lambda}")
    return omega_lambda


def hubble_rate(z, h0_si, omega_m=OMEGA_M):
    """H(z) in s^-1 for flat LambdaCDM with radiation: H_0 sqrt(Omega_r (1+z)^4 + Omega_m (1+z)^3 + Omega_Lambda)."""
    omega_lambda = _check_flat(omega_m)
    one_plus = 1.0 + z
    return h0_si * math.sqrt(OMEGA_R * one_plus**4 + omega_m * one_plus**3 + omega_lambda)


def electron_density(z, omega_b_h2, t0, x_hydrogen):
    """n_e = x_e n_H in m^-3: the free electrons of hydrogen alone (A18.6; helium's electrons are left out)."""
    return free_electron_fraction(z, omega_b_h2, t0, x_hydrogen) * hydrogen_density(z, omega_b_h2, x_hydrogen)


def optical_depth(z, omega_b_h2=OMEGA_B_H2[0], t0=T0_FIRAS[0], x_hydrogen=1.0 - Y_P[0], h0_km=H0_KM_PER_S_PER_MPC,
                  panels=PANELS, omega_m=OMEGA_M):
    """tau(z): Simpson's rule in s = ln(1 + z) on `panels` panels (panels even), the integrand n_e sigma_T c / H, with the
    electrons of hydrogen alone in flat LambdaCDM (A18.6)."""
    if panels % 2 != 0 or panels < 2:
        raise ValueError(f"Simpson's rule takes an even number of panels, not {panels}")
    if not z > 0.0:
        raise ValueError(f"the optical depth runs from z = 0 to z > 0, not {z}")
    h0_si = h0_km * 1.0e3 / MEGAPARSEC_M
    s_max = math.log1p(z)
    step = s_max / panels
    total = 0.0
    for i in range(panels + 1):
        zz = math.expm1(i * step)
        integrand = electron_density(zz, omega_b_h2, t0, x_hydrogen) * SIGMA_T * LIGHT_SPEED / hubble_rate(zz, h0_si, omega_m)
        if i == 0 or i == panels:
            weight = 1.0
        elif i % 2 == 1:
            weight = 4.0
        else:
            weight = 2.0
        total += weight * integrand
    return total * step / 3.0


def optical_depth_error(z, omega_b_h2=OMEGA_B_H2[0], t0=T0_FIRAS[0], x_hydrogen=1.0 - Y_P[0]):
    """Richardson's estimate of the quadrature error at z: (tau_2N - tau_N) / 15 for Simpson's rule (order 4)."""
    coarse = optical_depth(z, omega_b_h2, t0, x_hydrogen, panels=PANELS)
    fine = optical_depth(z, omega_b_h2, t0, x_hydrogen, panels=2 * PANELS)
    return abs(fine - coarse) / 15.0


def redshift_tau_one(omega_b_h2=OMEGA_B_H2[0], t0=T0_FIRAS[0], x_hydrogen=1.0 - Y_P[0], h0_km=H0_KM_PER_S_PER_MPC,
                     omega_m=OMEGA_M):
    """The bracket (lo, hi) in z where tau = 1, by bisection. tau rises with z, so f = tau - 1 is negative at the low
    end of TAU_BRACKET and positive at the high end; A18.6 refuses a bracket with no sign change."""

    def f(z):
        return optical_depth(z, omega_b_h2, t0, x_hydrogen, h0_km, PANELS, omega_m) - TAU_TARGET

    lo, hi = TAU_BRACKET
    if not (f(lo) < 0.0 < f(hi)):
        raise ValueError(f"A18.6: tau = 1 is not in {TAU_BRACKET}: the bracket has no sign change")
    for _ in range(BISECTION_STEPS):
        mid = 0.5 * (lo + hi)
        if f(mid) < 0.0:
            lo = mid
        else:
            hi = mid
    return lo, hi


def last_scattering_range():
    """The redshift where tau = 1 over the 3 sigma boxes of Omega_b h^2, T0 and Y_p (corners, as A18.5) and of H_0 and
    Omega_m (the two corners of the module docstring), with the quadrature error at the centre added to both ends.
    Returns (lo, hi, centre_error)."""
    lows, highs = [], []
    for omega_sign in (-1.0, 1.0):
        for t0_sign in (-1.0, 1.0):
            for y_sign in (-1.0, 1.0):
                omega = OMEGA_B_H2[0] + omega_sign * BOX_SIGMAS * OMEGA_B_H2[1]
                t0 = T0_FIRAS[0] + t0_sign * BOX_SIGMAS * T0_FIRAS[1]
                y_p = Y_P[0] + y_sign * BOX_SIGMAS * Y_P[1]
                lo, _ = redshift_tau_one(omega, t0, 1.0 - y_p, H0_KM_PER_S_PER_MPC - BOX_SIGMAS * H0_SIGMA_KM_PER_S_PER_MPC,
                                         OMEGA_M - BOX_SIGMAS * OMEGA_M_SIGMA)
                _, hi = redshift_tau_one(omega, t0, 1.0 - y_p, H0_KM_PER_S_PER_MPC + BOX_SIGMAS * H0_SIGMA_KM_PER_S_PER_MPC,
                                         OMEGA_M + BOX_SIGMAS * OMEGA_M_SIGMA)
                lows.append(lo)
                highs.append(hi)
    centre_lo, centre_hi = redshift_tau_one()
    centre_error = optical_depth_error(0.5 * (centre_lo + centre_hi))
    # a quadrature error of delta in tau moves z by delta / (d tau / dz), at the root
    slope = (optical_depth(centre_hi + 1.0) - optical_depth(centre_hi - 1.0)) / 2.0
    dz = centre_error / slope
    return min(lows) - dz, max(highs) + dz, centre_error


def cosmic_time(z, h0_km=H0_KM_PER_S_PER_MPC, panels=2000):
    """t(z) = integral from z to infinity of dz' / ((1 + z') H(z')), in s, from the central H_0 and Omega_m: the time
    since the big bang when the universe was at redshift z. In s = ln(1 + z) the tail beyond z = 10^6 is 5e8 s,
    below 1e-7 of t(z) at z of 1000, and is left out."""
    h0_si = h0_km * 1.0e3 / MEGAPARSEC_M
    s_low = math.log1p(z)
    s_high = math.log1p(1.0e6)
    step = (s_high - s_low) / panels
    total = 0.0
    for i in range(panels + 1):
        zz = math.expm1(s_low + i * step)
        weight = 1.0 if i in (0, panels) else (4.0 if i % 2 == 1 else 2.0)
        total += weight / hubble_rate(zz, h0_si)
    return total * step / 3.0
