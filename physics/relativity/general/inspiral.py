"""Tier 15d's orbit-averaged period derivative: a binary's inspiral by quadrupole radiation.

    dP_b/dt = -(192π/5) (G𝓜/c³ · 2π/P_b)^(5/3) f(e)
    f(e)    = (1 + 73/24 e² + 37/96 e⁴) (1 - e²)^(-7/2)
    𝓜       = (m_p m_c)^(3/5) / (m_p + m_c)^(1/5), the chirp mass, in solar masses

Peters and Mathews (1963) for the radiated power, and Peters (1964) for its orbit average f(e)
(Crossref-confirmed citations; the texts of both were not read). The masses enter through 𝓜 in solar masses, so G𝓜/c³ = T_⊙ 𝓜 with
T_⊙ = G M_⊙ / c³: the Sun's gravitational parameter G M_⊙ is Tier 5's SUN_GM, known far better than
G or M_⊙ apart, and c is Tier 13b's C. G itself is never needed.

period_derivative's range comes from first-order propagation: each input's standard uncertainty
(the masses, the period, the eccentricity, the Sun's G M) times its partial derivative of
ln|dP_b/dt|, summed in quadrature, with the inputs independent. The range is SIGMAS such standard
uncertainties (A0.40). A pulsar's two masses are not independent: both come from the measured
periastron advance ω̇ and Einstein delay γ, ω̇ fixes their sum far better than either, and their
errors are anticorrelated. timing_period_derivative therefore starts from ω̇, γ, P_b and e (A15d.2)
and propagates their standard uncertainties; G M_⊙ cancels from it.

Assumptions A15d.1 (weak field, slow motion, point masses, orbit-averaged) and A15d.2 (the masses
from general relativity's ω̇ and γ) are enforced where the checks below cite them. Derivation: docs/notes/tier_notes/tier15d.md.
"""

TIER = (15, "d")  # the tier that introduced this module

import math

from mathematics.core.quantity import DIMENSIONLESS, SECOND, Quantity
from physics.gravitation.units import SIGMAS, SUN_GM
from mathematics.geometry.spacetime import C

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


def cumulative_periastron_shift(period_rate, period, elapsed):
    """The shift of the periastron times after `elapsed` seconds, in s, with its range.

    With a constant rate Ṗ = dP_b/dt (dimensionless) and P(t) = P_0 + Ṗ t, the N-th periastron comes
    at T_N = T_0 + N P_0 + (1/2) Ṗ P_0 N² (to first order in Ṗ). The Keplerian time since the
    epoch is t = N P_0, so the shift is δt = (1/2) Ṗ t² / P_0: a parabola in t. Negative for a
    decaying orbit (the periastron comes early). The range is SIGMAS times the propagated
    standard uncertainty of Ṗ and P_0 (the elapsed time is exact).
    """
    if not elapsed.value >= 0.0:  # A15d.1: the shift is taken from the epoch forward
        raise ValueError(f"the shift is taken forward from its epoch; {elapsed!r} s lies before it")
    p0 = period.value
    shift = 0.5 * period_rate.value * elapsed.value * elapsed.value / p0
    relative = math.hypot(
        period_rate.radius / SIGMAS / period_rate.value,
        period.radius / SIGMAS / p0,
    )
    return Quantity(shift, SECOND, radius=SIGMAS * abs(shift) * relative)


def masses_from_timing(advance, delay, period, eccentricity):
    """The two masses, in solar masses, from the periastron advance and the Einstein delay (A15d.2).

    advance: ω̇ in rad/s; delay: γ in s; period: P_b in s; eccentricity: e. General relativity's
    first post-Keplerian terms (Weisberg and Huang 2016, eqs. 16 and 17; Damour and Deruelle 1986):

        ω̇ = 3 (2π/P_b)^(5/3) (T_⊙ M)^(2/3) / (1 - e²)    gives T_⊙ M,
        γ = e (P_b/2π)^(1/3) T_⊙^(2/3) m_c (m_p + 2 m_c) M^(-4/3)    gives m_c (M + m_c),

    then m_c is the positive root of the quadratic and m_p = M - m_c. Returns (m_p, m_c) as floats.
    """
    w, g, p, e = advance, delay, period, eccentricity
    if not (w > 0.0 and g > 0.0):  # A15d.2: an advancing periastron and a positive delay
        raise ValueError(f"ω̇ = {w!r} rad/s and γ = {g!r} s must both be positive (A15d.2)")
    if not (p > 0.0 and 0.0 < e < 1.0):  # A15d.2: γ needs a bound, eccentric orbit, 0 < e < 1
        raise ValueError(f"γ fixes the masses only on a bound eccentric orbit, 0 < e < 1; e = {e!r} (A15d.2)")
    t_sun = SUN_GM.value / C.value**3  # T_⊙ = G M_⊙ / c³, s
    turn = p / (2.0 * math.pi)  # P_b / 2π, s
    total = (w * (1.0 - e * e) / 3.0) ** 1.5 * turn**2.5 / t_sun  # M in solar masses
    product = g * total ** (4.0 / 3.0) / (e * turn ** (1.0 / 3.0) * t_sun ** (2.0 / 3.0))
    m_c = 0.5 * (math.sqrt(total * total + 4.0 * product) - total)  # m_c (M + m_c) = product
    return total - m_c, m_c


def timing_period_derivative(advance, delay, period, eccentricity):
    """dP_b/dt from the four timing measurables ω̇, γ, P_b and e, with its range (A15d.1, A15d.2).

    Each is a Quantity (ω̇ in rad/s, γ and P_b in s, e a number). The masses come from
    masses_from_timing, so their anticorrelation is carried through. The standard uncertainty is
    the quadrature of each measurable's central-difference slope times its standard uncertainty:
    the four are taken as independent, since the paper prints no covariances (an estimate; its
    Monte Carlo over the covariance matrix gives the same 0.00005 × 10⁻¹²). The range is SIGMAS
    standard uncertainties (A0.40).
    """
    inputs = [advance.value, delay.value, period.value, eccentricity.value]
    sigmas = [q.radius / SIGMAS for q in (advance, delay, period, eccentricity)]

    def rate(values):
        m_p, m_c = masses_from_timing(*values)
        x = SUN_GM.value / C.value**3 * chirp_mass(m_p, m_c) * 2.0 * math.pi / values[2]
        return -PREFACTOR * x ** (5.0 / 3.0) * enhancement(values[3])

    m_p, m_c = masses_from_timing(*inputs)
    pulsar, companion = Quantity(m_p, DIMENSIONLESS), Quantity(m_c, DIMENSIONLESS)
    value = period_derivative(pulsar, companion, period, eccentricity).value  # A15d.1's checks
    variance = 0.0
    for k, sigma in enumerate(sigmas):
        up, down = list(inputs), list(inputs)
        up[k] += sigma
        down[k] -= sigma
        variance += ((rate(up) - rate(down)) / 2.0) ** 2
    return Quantity(value, DIMENSIONLESS, radius=SIGMAS * math.sqrt(variance))
