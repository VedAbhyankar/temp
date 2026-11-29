"""Tier 15c: the Shapiro delay, the extra round-trip time of a radar signal passing the Sun.

The ray is a test body (A15b.1) in the field of a static, spherical Sun (A15b.2): Schwarzschild's metric. Its
null geodesic, with impact parameter b (the asymptotic L/c), has the first integral (du/dφ)² = 1/b² − u² + r_s u³
of deflection.py; the turning point r0 solves r0³ − b² r0 + b² r_s = 0 (r0 ≈ b − r_s/2). Along it

    c dt/dr = 1 / [ (1 − r_s/r) sqrt(1 − b²(1 − r_s/r)/r²) ],     dφ/dr = (b/r²) / sqrt(1 − b²(1 − r_s/r)/r²),

in Schwarzschild's areal radius r. Both are taken by Simpson's rule after r = r0 + X² t², which removes the root
at r0 (the factor r − r0 is exact in the polynomial, so the integrands are smooth on [0, 1]).

The delay is the coordinate time less the light time of a baseline, and the baseline decides a constant:

- against the Euclidean distance |EP| between the endpoints in isotropic coordinates (ρ, with
  r = ρ(1 + r_s/4ρ)²; harmonic coordinates agree with them to this order), the ranging baseline of the
  ephemerides, the round trip is (1 + γ)(2GM/c³) ln(4 r_E r_P/b²) with no constant (Will 2014, §4.4.1), plus the
  second-order term 2 × 8(GM/c²)² r_E r_P/(b²(r_E + r_P))/c;
- against the two areal straight lines sqrt(r² − b²), it is the same plus 2 r_s/c: each endpoint's r exceeds its
  ρ by r_s/2, and the chord |EP| exceeds Σ sqrt(ρ² − b²) by bδ = 2 r_s, the ray's deflection δ = 2 r_s/b
  tilting the chord, so |EP| − Σ sqrt(r² − b²) = r_s one way.

γ is set beside Cassini through the metric (metric_gamma); no γ is fitted from a delay. Floats in SI units throughout.
Derivation and assumptions: docs/notes/tier_notes/tier15c.md.
"""

TIER = (15, "c")  # the tier that introduced this module

import math

from physics.relativity.general import orbit

C_SPEED = orbit.C_SPEED
# m³/s²: the Sun's GM of JPL's DE405, as the branch took it, mislabelled there as IAU 2015's nominal (which is
# 1.3271244 × 10²⁰ exactly); Tier 5's SUN_GM is 1.32712440041 × 10²⁰ (audit D7, open: read it from the record)
GM_SUN = 1.32712440018e20
R_SUN = 6.957e8  # m, IAU 2015 nominal (Prsa et al. 2016)
AU = 149597870700.0  # m, exact (IAU 2012 B2)
SIMPSON_INTERVALS = 4000  # Simpson's rule on [0, 1] in t
# s, a labelled estimate with no derivation of a bound (audit D5): |integrated − (first order + enhanced term)| is 1.1 × 10⁻¹⁰ s at Cassini's geometry, the size of
# the unenhanced second-order terms, (15π/4)(GM/c²)²/b ≈ 2 cm one way; Simpson's floor is 2 × 10⁻¹¹ s
DECLARED_ROUND_TRIP_ERROR = 3e-10


def _rs(gm, c):
    if gm <= 0.0 or c <= 0.0:
        raise ValueError("GM and c are above zero (A15c.1)")  # A15c.1: a static, spherical mass
    return 2.0 * gm / (c * c)


def closed_form_round_trip(gm, r_e, r_p, b, c=C_SPEED, gamma=1.0):
    """(1 + γ)(2GM/c³) ln(4 r_E r_P / b²), seconds: the first-order round trip against the isotropic chord."""
    if min(gm, r_e, r_p, b, c) <= 0.0:  # A15c.3: the straight-line (chord) baseline of the first order
        raise ValueError("GM, r_E, r_P, b and c are above zero (A15c.3)")
    return (1.0 + gamma) * 2.0 * gm / (c * c * c) * math.log(4.0 * r_e * r_p / (b * b))


def second_order_round_trip(gm, r_e, r_p, b, c=C_SPEED):
    """2 × 8 (GM/c²)² r_E r_P / (b² (r_E + r_P)) / c, seconds, γ = 1: the round trip's second-order term against the
    first-order closed form at b, the run's difference from that form. It is not Klioner and Zschocke's enhanced term:
    their eq. (72), arXiv:1001.2133, has the opposite sign in the chord's distance d, −0.012058 μs, and their first-order
    log at d exceeds the one at b by 0.024093 μs (docs/notes/tier_notes/tier15c.md, Klioner and Zschocke)."""
    m = gm / (c * c)
    return 2.0 * 8.0 * m * m * r_e * r_p / (b * b * (r_e + r_p)) / c


def schwarzschild_constant_round_trip(gm, c=C_SPEED):
    """2 r_s / c, seconds: the round-trip difference of the areal baseline from the isotropic chord."""
    return 2.0 * _rs(gm, c) / c


def turning_bracket(gm, b, c=C_SPEED):
    """The bracket (lo, hi) that holds the closest approach r0 of a null ray with impact parameter b,
    the largest root of r0³ − b² r0 + b² r_s = 0 (A15b.1), its width the range.

    g(r) = r³ − b² r + b² r_s has its minimum at r = b/√3, where g(b/√3) = b²(r_s − 2b/(3√3)) is
    negative exactly when b > (3√3/2) r_s (above capture), and g(b) = b² r_s is positive. So g is
    negative at lo = b/√3 and positive at hi = b, and increasing on [lo, hi]: the root lies between
    them. The bracket is halved 200 times, to adjacent floats."""
    rs = _rs(gm, c)
    if b <= 1.5 * math.sqrt(3.0) * rs:  # A15c.2: below b = (3√3/2) r_s the exact field has no turning point
        raise ValueError("the ray is captured: b is at most (3√3/2) r_s (A15c.2)")

    def g(r):
        return r * r * r - b * b * r + b * b * rs

    lo, hi = b / math.sqrt(3.0), b
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if g(mid) > 0.0:
            hi = mid
        else:
            lo = mid
    return lo, hi


def turning_radius(gm, b, c=C_SPEED):
    """The closest approach r0 of a null ray with impact parameter b: the midpoint of turning_bracket."""
    lo, hi = turning_bracket(gm, b, c)
    return 0.5 * (lo + hi)


def _simpson_from_turning_point(gm, b, r, c, intervals, kernel):
    """∫ from r0 to r of kernel(r', r0) / sqrt(Q(r')) dr', with r' = r0 + X² t² and Q = r'² + r' r0 + r0² − b²."""
    if r <= b or intervals < 2 or intervals % 2:  # A15c.4: an observer at rest beyond the closest approach
        raise ValueError("r exceeds b and the Simpson count is even and at least 2 (A15c.4)")
    r0 = turning_radius(gm, b, c)
    x_squared = r - r0

    def integrand(t):
        rr = r0 + x_squared * t * t
        q = rr * rr + rr * r0 + r0 * r0 - b * b  # (r³ − r0³ − b²(r − r0))/(r − r0)
        return 2.0 * math.sqrt(x_squared) * kernel(rr) / math.sqrt(q)

    h = 1.0 / intervals
    total = integrand(0.0) + integrand(1.0)
    for k in range(1, intervals):
        total += (4.0 if k % 2 else 2.0) * integrand(k * h)
    return total * h / 3.0


def leg_light_distance(gm, b, r, c=C_SPEED, intervals=SIMPSON_INTERVALS):
    """c t of one leg, from the closest approach out to areal radius r, metres."""
    rs = _rs(gm, c)
    return _simpson_from_turning_point(gm, b, r, c, intervals, lambda rr: rr ** 1.5 / (1.0 - rs / rr))


def leg_swept_angle(gm, b, r, c=C_SPEED, intervals=SIMPSON_INTERVALS):
    """The polar angle the ray sweeps from the closest approach out to areal radius r, radians."""
    return _simpson_from_turning_point(gm, b, r, c, intervals, lambda rr: b / math.sqrt(rr))


def isotropic_radius(gm, r, c=C_SPEED):
    """ρ for areal r: the inverse of r = ρ(1 + r_s/4ρ)², ρ = (sqrt(r) + sqrt(r − r_s))² / 4."""
    rs = _rs(gm, c)
    return (math.sqrt(r) + math.sqrt(r - rs)) ** 2 / 4.0


def leg_excess(gm, b, r, c=C_SPEED, intervals=SIMPSON_INTERVALS):
    """The one-way excess of a leg over the areal straight line sqrt(r² − b²), metres."""
    return leg_light_distance(gm, b, r, c, intervals) - math.sqrt(r * r - b * b)


def analytic_leg_excess(gm, b, r, c=C_SPEED):
    """r_s [ln((r + sqrt(r² − b²))/b) + 1/2], metres: the first-order areal leg (Weinberg 1972, §8.7)."""
    rs = _rs(gm, c)
    return rs * (math.log((r + math.sqrt(r * r - b * b)) / b) + 0.5)


def integrated_round_trip(gm, r_e, r_p, b, c=C_SPEED, intervals=SIMPSON_INTERVALS):
    """The round-trip delay at superior conjunction, seconds: 2(c t_E + c t_P − |EP|)/c, with |EP| the chord
    between the endpoints in isotropic coordinates, from their ρ and the swept angle φ_E + φ_P."""
    light = leg_light_distance(gm, b, r_e, c, intervals) + leg_light_distance(gm, b, r_p, c, intervals)
    psi = leg_swept_angle(gm, b, r_e, c, intervals) + leg_swept_angle(gm, b, r_p, c, intervals)
    rho_e, rho_p = isotropic_radius(gm, r_e, c), isotropic_radius(gm, r_p, c)
    # |EP|² = (ρ_E + ρ_P)² − 2ρ_Eρ_P(1 + cos ψ), with 1 + cos ψ = 2 cos²(ψ/2) kept from cancellation
    chord = math.sqrt((rho_e + rho_p) ** 2 - 4.0 * rho_e * rho_p * math.cos(0.5 * psi) ** 2)
    return 2.0 * (light - chord) / c


def areal_round_trip(gm, r_e, r_p, b, c=C_SPEED, intervals=SIMPSON_INTERVALS):
    """The round trip against the areal straight lines, seconds: (2/c)(leg_E + leg_P), the chord's value plus
    2 r_s/c."""
    return 2.0 * (leg_excess(gm, b, r_e, c, intervals) + leg_excess(gm, b, r_p, c, intervals)) / c


def metric_gamma(gm, rho, c=C_SPEED):
    """(g_ρρ − 1)/(2GM/(c² ρ)) of Schwarzschild's metric in isotropic coordinates, g_ρρ = (1 + r_s/4ρ)⁴.

    The PPN form is g_ρρ = 1 + 2γ GM/(c² ρ) + O(ρ⁻²) (Will 2014, §4.1); here the ratio is
    1 + (3/8)(r_s/ρ) + (1/16)(r_s/ρ)² + (1/256)(r_s/ρ)³, whose limit as ρ grows is γ = 1 exactly."""
    x = _rs(gm, c) / rho
    return math.expm1(4.0 * math.log1p(0.25 * x)) / x  # (1 + x/4)⁴ − 1 without the cancellation near 1


CASSINI_GAMMA_MINUS_ONE = 2.1e-5  # Bertotti, Iess and Tortora (2003), Nature 425, 374: (2.1 ± 2.3) × 10⁻⁵
CASSINI_GAMMA_SIGMA = 2.3e-5  # the abstract's value, confirmed; the paper's body is closed (see tier15c notes)

SHAPIRO_DELAY_CASSINI = {
    "name": "SHAPIRO_DELAY_CASSINI",
    "b_over_r_sun": 1.6,  # the ray grazes the Sun at about 1.6 R_sun (from the brief; unverified)
    "r_e_au": 1.0,  # Earth's distance from the Sun at conjunction
    "r_p_au": 6.0,  # the probe's distance from the Sun at conjunction (from the brief; unverified)
    "gm": GM_SUN,
    "b": 1.6 * R_SUN,
    "r_e": AU,
    "r_p": 6.0 * AU,
    "gamma_reference": CASSINI_GAMMA_MINUS_ONE,  # γ − 1 from Cassini, set beside the metric's γ − 1 in σ
    "gamma_reference_sigma": CASSINI_GAMMA_SIGMA,
}


def cassini_evidence():
    """The run's delay at Cassini's geometry, its parts, and the metric's γ − 1 = 0 against Cassini in σ."""
    p = SHAPIRO_DELAY_CASSINI
    gm, r_e, r_p, b = p["gm"], p["r_e"], p["r_p"], p["b"]
    gamma_minus_one = 0.0  # the limit of metric_gamma − 1, derived (its docstring); no fit
    return {
        "delay_seconds": integrated_round_trip(gm, r_e, r_p, b),
        "closed_form_first_order_seconds": closed_form_round_trip(gm, r_e, r_p, b),
        "second_order_seconds": second_order_round_trip(gm, r_e, r_p, b),
        "areal_delay_seconds": areal_round_trip(gm, r_e, r_p, b),
        "constant_seconds": schwarzschild_constant_round_trip(gm),
        "metric_gamma_at_r_sun": metric_gamma(gm, R_SUN),
        "gamma_minus_one": gamma_minus_one,
        "sigma_vs_cassini": (gamma_minus_one - p["gamma_reference"]) / p["gamma_reference_sigma"],
    }


__all__ = [
    "closed_form_round_trip",
    "second_order_round_trip",
    "schwarzschild_constant_round_trip",
    "turning_radius",
    "leg_light_distance",
    "leg_swept_angle",
    "isotropic_radius",
    "leg_excess",
    "analytic_leg_excess",
    "integrated_round_trip",
    "areal_round_trip",
    "metric_gamma",
    "cassini_evidence",
    "SHAPIRO_DELAY_CASSINI",
]
