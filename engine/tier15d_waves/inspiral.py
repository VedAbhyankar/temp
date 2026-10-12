"""Tier 15d's orbit-averaged period derivative: a binary's inspiral by quadrupole radiation.

    dP_b/dt = -(192π/5) (G𝓜/c³ · 2π/P_b)^(5/3) f(e)
    f(e)    = (1 + 73/24 e² + 37/96 e⁴) (1 - e²)^(-7/2)
    𝓜       = (m_p m_c)^(3/5) / (m_p + m_c)^(1/5), the chirp mass, in solar masses

Peters and Mathews (1963). The masses enter through 𝓜 in solar masses, so G𝓜/c³ = T_⊙ 𝓜 with
T_⊙ = G M_⊙ / c³: the Sun's gravitational parameter G M_⊙ is Tier 5's SUN_GM, known far better than
G or M_⊙ apart, and c is Tier 13b's C. G itself is never needed.

The prediction's range comes from first-order propagation: each input's standard uncertainty
(the masses, the period, the eccentricity, the Sun's G M) times its partial derivative of
ln|dP_b/dt|,
summed in quadrature. The second-order terms are below 10⁻⁵ relative at the pulsar's uncertainties.
The range is SIGMAS such standard uncertainties (A0.40).

Assumption A15d.1 (weak field, slow motion, point masses, orbit-averaged) is enforced where the
checks below cite it. Derivation: docs/tier_notes/tier15d.md.
"""

import math

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Quantity
from engine.tier5_gravitation.units import SIGMAS, SUN_GM
from engine.tier13b_relativity.spacetime import C

PREFACTOR = 192.0 * math.pi / 5.0  # 192π/5, Peters and Mathews (1963)
MAX_COMPACTNESS = 0.1  # A15d.1: the pair's G M / (a c²) must stay below this (weak field)


def enhancement(e):
    """f(e) = (1 + 73/24 e² + 37/96 e⁴)(1 - e²)^(-7/2): the eccentricity factor of the rate.

    A bound orbit has 0 <= e < 1 (A15d.1); at e = 1 the factor diverges, and beyond it the orbit
    is unbound and the average over one period does not exist.
    """
    if not 0.0 <= e < 1.0:  # A15d.1: a bound orbit, 0 <= e < 1
        raise ValueError(f"a bound orbit has 0 <= e < 1; e = {e!r} is outside it (A15d.1)")
    g = 1.0 + 73.0 / 24.0 * e * e + 37.0 / 96.0 * e**4
    return g * (1.0 - e * e) ** -3.5


def _enhancement_log_slope(e):
    """d ln f / de, from f = g (1 - e²)^(-7/2): g'/g + 7e/(1 - e²)."""
    g = 1.0 + 73.0 / 24.0 * e * e + 37.0 / 96.0 * e**4
    dg = 73.0 / 12.0 * e + 37.0 / 24.0 * e**3
    return dg / g + 7.0 * e / (1.0 - e * e)


def chirp_mass(m_p, m_c):
    """𝓜 = (m_p m_c)^(3/5) / (m_p + m_c)^(1/5), in the units of the masses (solar masses here)."""
    return (m_p * m_c) ** 0.6 / (m_p + m_c) ** 0.2


def period_derivative(mass_pulsar, mass_companion, period, eccentricity):
    """dP_b/dt of a binary, a dimensionless s/s, as a Quantity with its range (A15d.1).

    The masses are Quantities in solar masses, the period a time, the eccentricity a number. The
    range is SIGMAS standard uncertainties of the propagated prediction.
    """
    m_p, m_c = mass_pulsar.value, mass_companion.value
    p, e = period.value, eccentricity.value
    if not (m_p > 0.0 and m_c > 0.0):  # A15d.1: point masses, each positive
        raise ValueError(f"point masses are positive, not {m_p!r} and {m_c!r} (A15d.1)")
    if not p > 0.0:  # A15d.1: an orbit has a period
        raise ValueError(f"an orbit has a positive period, not {p!r} s (A15d.1)")
    total = m_p + m_c
    gm = SUN_GM.value * total  # G M of the pair, m³/s²
    # Kepler's third law: a³ = G M (P / 2π)², the pair's semi-major axis, m (Tier 5)
    a = (gm * (p / (2.0 * math.pi)) ** 2) ** (1.0 / 3.0)
    compactness = gm / (a * C.value**2)
    if compactness >= MAX_COMPACTNESS:  # A15d.1: the weak field, G M / (a c²) well below one
        raise ValueError(f"G M / (a c²) = {compactness!r} is not in the weak field (A15d.1)")
    t_sun = SUN_GM.value / C.value**3  # T_⊙ = G M_⊙ / c³, s
    x = t_sun * chirp_mass(m_p, m_c) * 2.0 * math.pi / p  # G 𝓜 / c³ times 2π / P_b, dimensionless
    value = -PREFACTOR * x ** (5.0 / 3.0) * enhancement(e)

    # First-order propagation: the partials of ln|dP_b/dt| times each standard uncertainty.
    total_terms = (
        ((5.0 / 3.0) * (SUN_GM.radius / SIGMAS) / SUN_GM.value) ** 2  # G M_⊙, relative
        + ((1.0 / m_p - 1.0 / (3.0 * total)) * (mass_pulsar.radius / SIGMAS)) ** 2
        + ((1.0 / m_c - 1.0 / (3.0 * total)) * (mass_companion.radius / SIGMAS)) ** 2
        + ((-5.0 / 3.0) / p * (period.radius / SIGMAS)) ** 2
        + (_enhancement_log_slope(e) * (eccentricity.radius / SIGMAS)) ** 2
    )
    sigma = abs(value) * math.sqrt(total_terms)
    return Quantity(value, DIMENSIONLESS, radius=SIGMAS * sigma)
