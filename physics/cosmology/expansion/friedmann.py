"""Tier 18a - the Friedmann rate H(z), the distances, the distance modulus and the age of the universe.

H(z) = H0 sqrt(Omega_r (1+z)^4 + Omega_m (1+z)^3 + Omega_k (1+z)^2 + Omega_Lambda), with the four
densities summing to one at z = 0 (the Friedmann equation there). Distances are in Mpc, H0 in km/s/Mpc,
the age in Gyr. Assumption A18.1 (homogeneous, isotropic FLRW; flat unless stated) is enforced in
densities(), the one place the densities are fixed.
"""

TIER = (18, "a")  # the tier that introduced this module

import math

from mathematics.analysis.quadrature import integrate
from physics.cosmology.expansion.units import GYR_PER_INVERSE_HUBBLE

C_KM_S = 299792.458  # the metre and the second are exact (SI), so c is exact in km/s


def densities(Om, OL=None, Or=0.0, Ok=None):
    """Return (Or, Om, Ok, OL) under A18.1: flat unless stated, the four densities summing to one."""
    # A18.1: the densities of matter and radiation are not negative
    if Om < 0 or Or < 0:
        raise ValueError("A18.1: the matter and radiation densities are not negative")
    if OL is None and Ok is None:
        Ok, OL = 0.0, 1.0 - Om - Or  # A18.1: flat unless stated
    elif OL is None:
        OL = 1.0 - Om - Or - Ok
    elif Ok is None:
        Ok = 1.0 - Om - Or - OL
    # A18.1: the Friedmann equation at z = 0 fixes the total density to one
    elif abs(Om + Or + OL + Ok - 1.0) > 1e-12:
        raise ValueError("A18.1: the four densities must sum to one (the Friedmann equation at z = 0)")
    return Or, Om, Ok, OL


def _e_squared(z, Om, OL, Or, Ok):
    return Or * (1 + z) ** 4 + Om * (1 + z) ** 3 + Ok * (1 + z) ** 2 + OL


def hubble(z, H0, Om, OL=None, Or=0.0, Ok=None):
    """H(z) in km/s/Mpc; the squared rate must stay positive (A18.1, the expansion does not stall)."""
    Or, Om, Ok, OL = densities(Om, OL, Or, Ok)
    e2 = _e_squared(z, Om, OL, Or, Ok)
    if e2 <= 0:
        raise ValueError("A18.1: H(z)^2 is not positive at this redshift")
    return H0 * math.sqrt(e2)


def _comoving_integral(z, Om, OL, Or, Ok):
    # the dimensionless integral of 1/E(z') from 0 to z, with E = H/H0; its error from quadrature
    return integrate(lambda x: 1.0 / math.sqrt(_e_squared(x, Om, OL, Or, Ok)), 0.0, z)


def _transverse(I, Ok):
    """S_k(I) and its derivative: the transverse comoving distance in units of c/H0."""
    if Ok == 0:
        return I, 1.0
    # A18.1: Omega_k > 0 is open space (negative curvature), whose transverse distance is a sinh;
    # Omega_k < 0 is closed space, whose transverse distance is a sin.
    if Ok > 0:
        s = math.sqrt(Ok)
        return math.sinh(s * I) / s, math.cosh(s * I)
    s = math.sqrt(-Ok)
    return math.sin(s * I) / s, math.cos(s * I)


def luminosity_distance_with_error(z, H0, Om, OL=None, Or=0.0, Ok=None):
    """(d_L in Mpc, its quadrature error in Mpc): d_L = (1+z) (c/H0) S_k(integral of dz/E)."""
    Or, Om, Ok, OL = densities(Om, OL, Or, Ok)
    I, err = _comoving_integral(z, Om, OL, Or, Ok)
    S, dS = _transverse(I, Ok)
    scale = (1 + z) * C_KM_S / H0
    return scale * S, scale * abs(dS) * err


def luminosity_distance(z, H0, Om, OL=None, Or=0.0, Ok=None):
    """Luminosity distance d_L(z) in Mpc for an FLRW universe with Hubble constant H0 in km/s/Mpc (A18.1)."""
    return luminosity_distance_with_error(z, H0, Om, OL, Or, Ok)[0]


def distance_modulus(z, H0, Om, OL=None, Or=0.0, Ok=None):
    """mu = 5 log10(d_L / Mpc) + 25, the apparent minus absolute magnitude of a standard candle."""
    return 5.0 * math.log10(luminosity_distance(z, H0, Om, OL, Or, Ok)) + 25.0


def age(H0, Om, OL=None, Or=0.0, Ok=None):
    """t0 = integral of dz / ((1+z) H(z)) in Gyr, from a = 1/(1+z) = u^2 on [0, 1].

    The integrand becomes 2 u^3 / (H0 sqrt(Or + Om u^2 + Ok u^4 + OL u^8)), which is finite at u = 0
    (the value 0), so the quadrature needs no endpoint treatment.
    """
    Or, Om, Ok, OL = densities(Om, OL, Or, Ok)

    def integrand(u):
        if u <= 0.0:
            return 0.0
        return 2.0 * u**3 / math.sqrt(Or + Om * u * u + Ok * u**4 + OL * u**8)

    value, err = integrate(integrand, 0.0, 1.0)
    return value * GYR_PER_INVERSE_HUBBLE / H0


def deceleration_parameter(Om, OL=None, Or=0.0, Ok=None):
    """q = -a'' a / a'^2 = (Omega_m + 2 Omega_r)/2 - Omega_Lambda: the pull of the matter (Tier 5's gravity)."""
    Or, Om, Ok, OL = densities(Om, OL, Or, Ok)
    return 0.5 * (Om + 2 * Or) - OL
