"""Tier 15c: the Shapiro delay, the extra round-trip time of a radar signal passing the Sun.

The null geodesic of Schwarzschild's metric, with impact parameter b (the asymptotic L/c), has the first
integral of deflection.py, (du/dφ)² = 1/b² − u² + r_s u³, whose turning point r0 solves r0³ − b² r0 + b² r_s = 0
(r0 ≈ b − r_s/2). Along it the Schwarzschild coordinate time obeys

    c dt/dr = 1 / [ (1 − r_s/r) sqrt(1 − b²(1 − r_s/r)/r²) ],

which the flat straight line, c dt/dr = 1/sqrt(1 − b²/r²), gives as sqrt(R² − b²) for the same b and R. The
one-way excess of one leg, from the turning point out to radius R, is the integral less that length. The
integral is taken by Simpson's rule after r = r0 + X² t², which removes the root at r0 (the factor r − r0 is
exact in the polynomial, so the integrand is smooth on [0, 1]; no subtraction of nearly equal numbers).

Per leg, the integrator agrees with r_s [ln((R + sqrt(R² − b²))/b) + 1/2] to under 0.1 m at 1 AU. The round trip
is then (2/c) Σ legs. The closed form of the first-order literature, (1 + γ)(2GM/c³) ln(4 r_E r_P/b²), is the
integral without its 1/2 per leg: the constant 2 r_s/c is left out. The constant is the reference
convention, stated in docs/tier_notes/tier15c.md.

Floats in SI units throughout. Derivation and assumptions: docs/tier_notes/tier15c.md.
"""

import math

from engine.tier15b_geodesics import orbit

C_SPEED = orbit.C_SPEED
GM_SUN = 1.32712440018e20  # m³/s², IAU 2015 nominal (the value the 15c notes use)
R_SUN = 6.957e8  # m, IAU 2015 nominal (Prsa et al. 2016)
AU = 149597870700.0  # m, exact (IAU 2012 B2)
SIMPSON_INTERVALS = 4000  # Simpson's rule on [0, 1] in t; the integral converges to 1e-6 m by 2000
DECLARED_ROUND_TRIP_ERROR = 1e-9  # s: the integrator's residual against the analytic per-leg form


def closed_form_round_trip(gm, r_e, r_p, b, c=C_SPEED, gamma=1.0):
    """(1 + γ)(2GM/c³) ln(4 r_E r_P / b²), seconds: the first-order Shapiro delay (Shapiro 1964)."""
    if min(gm, r_e, r_p, b, c) <= 0.0:
        raise ValueError("GM, r_E, r_P, b and c are above zero")
    return (1.0 + gamma) * 2.0 * gm / (c * c * c) * math.log(4.0 * r_e * r_p / (b * b))


def schwarzschild_constant_round_trip(gm, c=C_SPEED):
    """2 r_s / c = 4GM/c³ × 1/2 per leg, seconds: the constant the integral carries beyond the first-order log."""
    return 2.0 * (2.0 * gm / (c * c)) / c


def turning_radius(gm, b, c=C_SPEED):
    """The closest approach r0 of a null ray with impact parameter b: the root of r0³ − b² r0 + b² r_s = 0
    between b − r_s and b, by bisection (r0 ≈ b − r_s/2; the sign changes there, as the cubic is increasing)."""
    rs = 2.0 * gm / (c * c)
    if b <= rs:
        raise ValueError("the ray is captured: b is above r_s (the photon sphere is at 1.5 r_s)")
    lo, hi = b - rs, b

    def g(r):
        return r * r * r - b * b * r + b * b * rs

    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if g(mid) > 0.0:
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


def leg_excess(gm, b, r, c=C_SPEED, intervals=SIMPSON_INTERVALS):
    """The one-way excess of a null leg from the closest approach to radius r, metres: the Schwarzschild
    coordinate distance c·t less the flat straight line sqrt(r² − b²)."""
    if r <= b or intervals < 2 or intervals % 2:
        raise ValueError("r exceeds b and the Simpson count is even and at least 2")
    rs = 2.0 * gm / (c * c)
    r0 = turning_radius(gm, b, c)
    span = r - r0
    x_squared = span  # r = r0 + X² t², t in [0, 1]

    def integrand(t):
        rr = r0 + x_squared * t * t
        q = rr * rr + rr * r0 + r0 * r0 - b * b  # (r³ − r0³ − b²(r − r0))/(r − r0)
        return 2.0 * math.sqrt(x_squared) * rr ** 1.5 / ((1.0 - rs / rr) * math.sqrt(q))

    h = 1.0 / intervals
    total = integrand(0.0) + integrand(1.0)
    for k in range(1, intervals):
        total += (4.0 if k % 2 else 2.0) * integrand(k * h)
    return total * h / 3.0 - math.sqrt(r * r - b * b)


def analytic_leg_excess(gm, b, r, c=C_SPEED):
    """r_s [ln((r + sqrt(r² − b²))/b) + 1/2], metres: the per-leg form the integral agrees with."""
    rs = 2.0 * gm / (c * c)
    return rs * (math.log((r + math.sqrt(r * r - b * b)) / b) + 0.5)


def integrated_round_trip(gm, r_e, r_p, b, c=C_SPEED, intervals=SIMPSON_INTERVALS):
    """The round-trip coordinate-time excess of a radar signal, seconds: (2/c)(leg_E + leg_P).
    The planet is at superior conjunction, the signal's path through the Sun's field twice."""
    excess = leg_excess(gm, b, r_e, c, intervals) + leg_excess(gm, b, r_p, c, intervals)
    return 2.0 * excess / c


def analytic_round_trip(gm, r_e, r_p, b, c=C_SPEED):
    """The per-leg analytic form summed: (2/c)(r_s [ln(…) + 1/2] for each leg), seconds. Equal to
    (1 + γ)(2GM/c³)[ln(4 r_E r_P/b²) + 1] with γ = 1 up to the O(r_s b²/R²) residual of the leg."""
    return 2.0 * (analytic_leg_excess(gm, b, r_e, c) + analytic_leg_excess(gm, b, r_p, c)) / c


def gamma_from_delay(delay, gm, r_e, r_p, b, c=C_SPEED, with_constant=True):
    """The PPN γ a round-trip delay implies. With the constant (the integral's convention), the model is
    (1 + γ)(2GM/c³)(ln(4 r_E r_P/b²) + 1); without it, the first-order closed form (1 + γ)(2GM/c³) ln(…).
    The two differ in γ by about 0.15 here: the constant decides the value, so both are reported."""
    log = math.log(4.0 * r_e * r_p / (b * b))
    unit = 2.0 * gm / (c * c * c)
    if with_constant:
        return delay / (unit * (log + 1.0)) - 1.0
    return delay / (unit * log) - 1.0


CASSINI_GAMMA_MINUS_ONE = 2.1e-5  # Bertotti, Iess and Tortora (2003), Nature 425, 374: (2.1 ± 2.3) × 10⁻⁵
CASSINI_GAMMA_SIGMA = 2.3e-5  # from the brief; the paper's text was not read (see tier15c notes)

SHAPIRO_DELAY_CASSINI = {
    "name": "SHAPIRO_DELAY_CASSINI",
    "b_over_r_sun": 1.6,  # the ray grazes the Sun at about 1.6 R_sun (from the brief; unverified)
    "r_e_au": 1.0,  # Earth's distance from the Sun at conjunction
    "r_p_au": 6.0,  # the probe's distance from the Sun at conjunction (from the brief; unverified)
    "gm": GM_SUN,
    "b": 1.6 * R_SUN,
    "r_e": AU,
    "r_p": 6.0 * AU,
    "gamma_reference": CASSINI_GAMMA_MINUS_ONE,  # γ − 1 from Cassini, compared with the run's γ − 1 in σ
    "gamma_reference_sigma": CASSINI_GAMMA_SIGMA,
}


def cassini_evidence():
    """The run's delay and γ against Cassini, both conventions, the γ comparison in σ."""
    p = SHAPIRO_DELAY_CASSINI
    delay = integrated_round_trip(p["gm"], p["r_e"], p["r_p"], p["b"])
    gamma_const = gamma_from_delay(delay, p["gm"], p["r_e"], p["r_p"], p["b"], with_constant=True)
    gamma_first = gamma_from_delay(delay, p["gm"], p["r_e"], p["r_p"], p["b"], with_constant=False)
    sigma_const = (gamma_const - 1.0 - p["gamma_reference"]) / p["gamma_reference_sigma"]  # γ − 1 against γ − 1
    sigma_first = (gamma_first - 1.0 - p["gamma_reference"]) / p["gamma_reference_sigma"]
    return {
        "delay_seconds": delay,
        "closed_form_first_order_seconds": closed_form_round_trip(p["gm"], p["r_e"], p["r_p"], p["b"]),
        "constant_seconds": schwarzschild_constant_round_trip(p["gm"]),
        "gamma_minus_one_with_constant": gamma_const - 1.0,
        "gamma_minus_one_first_order": gamma_first - 1.0,
        "sigma_vs_cassini_with_constant": sigma_const,
        "sigma_vs_cassini_first_order": sigma_first,
    }


__all__ = [
    "closed_form_round_trip",
    "schwarzschild_constant_round_trip",
    "turning_radius",
    "leg_excess",
    "analytic_leg_excess",
    "integrated_round_trip",
    "analytic_round_trip",
    "gamma_from_delay",
    "cassini_evidence",
    "SHAPIRO_DELAY_CASSINI",
]
