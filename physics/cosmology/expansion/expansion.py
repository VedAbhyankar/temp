"""Tier 18a - the expansion in time: the scale factor a(t) of a flat universe, comoving galaxies and their light.

The cosmic time from the big bang to scale factor a is t(a) = (1/H0) integral_0^a da'/(a' E(a')), with
E(a) = sqrt(Omega_r a^-4 + Omega_m a^-3 + Omega_Lambda) (flat: Omega_k = 0, assumption A18.1). With a = u^2 the
integrand becomes 2u^3 / sqrt(Omega_r + Omega_m u^2 + Omega_Lambda u^8), the age's integrand of friedmann.age, so
t(1) is the age itself and one quadrature serves both. The scale factor is the inverse, found by bisection in u.

A galaxy at comoving distance chi (Mpc) has proper distance a chi, and its recession speed a H chi = H (a chi).
Light emitted at redshift z_e covers the comoving distance (c/H0) [I(z_e) - I(z_r)] before it arrives at z_r, with
I(z) = integral_0^z dz'/E(z'), so its arrival is the root of I(z_r) = I(z_e) - chi H0 / c (bisection in z_r).
"""

TIER = (18, "a")  # the tier that introduced this module

import math

from physics.cosmology.expansion.friedmann import C_KM_S, _comoving_integral, densities
from mathematics.analysis.quadrature import integrate
from physics.cosmology.expansion.units import GYR_PER_INVERSE_HUBBLE, MEGAPARSEC_M

BISECTIONS = 200  # each bisection stops at its tolerance well before this


def flat(Omega_m, Omega_Lambda, Omega_r=0.0):
    """The matter and Lambda densities with the flat curvature; the four must sum to one (A18.1)."""
    # A18.1: the expansion is flat unless curvature is stated; densities() checks that the sum is one
    _, Om, _, OL = densities(Omega_m, Omega_Lambda, Omega_r, 0.0)
    return Om, OL


def _age_integrand(u, Or, Om, OL):
    if u <= 0.0:
        return 0.0
    return 2.0 * u**3 / math.sqrt(Or + Om * u * u + OL * u**8)


def cosmic_time(a, H0, Omega_m, Omega_Lambda, Omega_r=0.0):
    """t(a) in Gyr: the time from the big bang to scale factor a (a = 1 is today; a > 1 is the future)."""
    Om, OL = flat(Omega_m, Omega_Lambda, Omega_r)
    if a <= 0.0:
        return 0.0
    value, _ = integrate(lambda u: _age_integrand(u, Omega_r, Om, OL), 0.0, math.sqrt(a))
    return value * GYR_PER_INVERSE_HUBBLE / H0


def scale_factor(t, H0, Omega_m, Omega_Lambda, Omega_r=0.0):
    """a(t) for a cosmic time t in Gyr: the inverse of cosmic_time, by bisection in u = sqrt(a) to 1e-15."""
    if t < 0.0:
        raise ValueError("A18.1: the cosmic time from the big bang is not negative")
    if t == 0.0:
        return 0.0
    lo, hi = 0.0, 1.0
    while cosmic_time(hi * hi, H0, Omega_m, Omega_Lambda, Omega_r) < t:  # the bracket reaches past today
        hi *= 2.0
    for _ in range(BISECTIONS):
        mid = 0.5 * (lo + hi)
        if cosmic_time(mid * mid, H0, Omega_m, Omega_Lambda, Omega_r) < t:
            lo = mid
        else:
            hi = mid
        if hi - lo <= 1e-15 * hi:
            break
    return (0.5 * (lo + hi)) ** 2


def hubble_at(a, H0, Omega_m, Omega_Lambda, Omega_r=0.0):
    """H(a) in km/s/Mpc: the Friedmann step H = H0 E(a), with the squared rate checked positive (A18.1)."""
    Om, OL = flat(Omega_m, Omega_Lambda, Omega_r)
    if a <= 0.0:
        raise ValueError("A18.1: the scale factor is positive")
    e2 = Omega_r * a**-4 + Om * a**-3 + OL
    # A18.1: the Friedmann step's check, H^2 positive at every scale factor computed
    if e2 <= 0.0:
        raise ValueError("A18.1: H^2 is not positive at this scale factor")
    return H0 * math.sqrt(e2)


def deceleration(a, H0, Omega_m, Omega_Lambda, Omega_r=0.0):
    """q = -a'' a / a'^2 at scale factor a: (Omega_m (1+z)^3 / 2 + Omega_r (1+z)^4 - Omega_Lambda) / E^2."""
    Om, OL = flat(Omega_m, Omega_Lambda, Omega_r)
    e2 = Omega_r * a**-4 + Om * a**-3 + OL
    return (0.5 * Om * a**-3 + Omega_r * a**-4 - OL) / e2


def acceleration_onset_redshift(Omega_m, Omega_Lambda, Omega_r=0.0):
    """The redshift z where q = 0, i.e. the root of 0.5 Om (1+z)^3 + Or (1+z)^4 = OL (bisection in z)."""
    Om, OL = flat(Omega_m, Omega_Lambda, Omega_r)

    def numerator(z):
        return 0.5 * Om * (1 + z) ** 3 + Omega_r * (1 + z) ** 4 - OL

    if numerator(0.0) >= 0.0:
        raise ValueError("the expansion does not accelerate today: q(0) is not negative")
    lo, hi = 0.0, 1.0
    while numerator(hi) < 0.0:
        hi *= 2.0
    for _ in range(BISECTIONS):
        mid = 0.5 * (lo + hi)
        if numerator(mid) < 0.0:
            lo = mid
        else:
            hi = mid
        if hi - lo <= 1e-15 * hi:
            break
    return 0.5 * (lo + hi)


def _line_integral(z, Om, OL, Or):
    return _comoving_integral(z, Om, OL, Or, 0.0)[0]


def arrival_redshift(chi, z_emit, H0, Omega_m, Omega_Lambda, Omega_r=0.0):
    """The redshift z_r at which light emitted at z_emit has covered the comoving distance chi (Mpc).

    I(z_r) = I(z_emit) - chi H0 / c. A z_r below zero is light that arrives after today. Raises if the root is
    not in the bracket (-0.99, z_emit]: a comoving distance that light cannot reach at a = 100.
    """
    Om, OL = flat(Omega_m, Omega_Lambda, Omega_r)
    goal = _line_integral(z_emit, Om, OL, Omega_r) - chi * H0 / C_KM_S
    lo, hi = -0.99, z_emit
    if _line_integral(lo, Om, OL, Omega_r) > goal:
        raise ValueError("the light has not arrived by a = 100: the comoving distance is too large")
    for _ in range(BISECTIONS):
        mid = 0.5 * (lo + hi)
        if _line_integral(mid, Om, OL, Omega_r) < goal:
            lo = mid
        else:
            hi = mid
        if hi - lo <= 1e-13:
            break
    return 0.5 * (lo + hi)


def light_travel_time(chi, z_emit, H0, Omega_m, Omega_Lambda, Omega_r=0.0):
    """(light-travel time in Gyr, arrival redshift) for light emitted at z_emit from comoving distance chi (Mpc):
    the cosmic time between emission and arrival, t(a_r) - t(a_e), with a = 1/(1+z)."""
    z_r = arrival_redshift(chi, z_emit, H0, Omega_m, Omega_Lambda, Omega_r)
    args = (H0, Omega_m, Omega_Lambda, Omega_r)
    return cosmic_time(1.0 / (1.0 + z_r), *args) - cosmic_time(1.0 / (1.0 + z_emit), *args), z_r


def comoving_state(t, H0, Omega_m, Omega_Lambda, Omega_r=0.0):
    """(a, da/dt, d2a/dt2) at cosmic time t in Gyr, with the rates in 1/s (flat, A18.1).

    From the Friedmann step and the Raychaudhuri equation for a flat universe: da/dt = a H, and
    d2a/dt2 = -q a H^2, with H in s^-1 (H0 km/s/Mpc converted by the exact megaparsec).
    """
    a = scale_factor(t, H0, Omega_m, Omega_Lambda, Omega_r)
    H_per_second = hubble_at(a, H0, Omega_m, Omega_Lambda, Omega_r) * 1000.0 / MEGAPARSEC_M
    q = deceleration(a, H0, Omega_m, Omega_Lambda, Omega_r)
    return a, a * H_per_second, -q * a * H_per_second * H_per_second
