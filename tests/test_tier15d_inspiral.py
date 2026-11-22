"""The trigger to leave Tier 5, in Tier 5's vocabulary: the orbit of the Hulse-Taylor binary pulsar
PSR B1913+16 shrinks, and Newton's two-body problem cannot shrink it.

Tier 5's two-body orbit conserves its energy -G M m / (2a), so its semi-major axis a is constant,
and by Kepler's third law P = 2π sqrt(a³ / G M) its period is constant: a Tier 5 run predicts
dP/dt = 0 exactly. Weisberg and Huang (ApJ 829, 55, 2016; arXiv:1606.02744, read 2026-10-12)
measure the intrinsic period derivative, after removing the Galactic acceleration, as
(-2.398 ± 0.004) × 10⁻¹² (their Section 4.1, eq. 15). That is 600σ from zero.

Tier 15d passes the trigger: the Peters-Mathews quadrupole prediction, with the pulsar's masses,
period and eccentricity, agrees with the measurement within 3σ. The Tier 5 premise stays in the
test as its own case.
"""

import math


SIGMAS = 3  # a range is three standard uncertainties either side (A0.40, as Tier 5's units)
# Weisberg and Huang (2016), Section 4.1, eq. 15: P_b^intr = P_b^obs - P_b^gal,
# = (-2.398 ± 0.004) e-12.
# Verified: arXiv:1606.02744, read 2026-10-12.
OBSERVED_INTRINSIC, OBSERVED_SIGMA = -2.398e-12, 0.004e-12
# Weisberg and Huang (2016), Section 5, eq. 22 and the text after it:
# P_b^GR = (-2.40263 ± 0.00005) e-12
# (their propagation with the masses' correlations, from the measured ω̇, γ, P_b and e).
# Verified: arXiv:1606.02744, read 2026-10-12. The journal volume ApJ 829, 55 is confirmed by
# Crossref, doi:10.3847/0004-637X/829/1/55.
PRINTED_PREDICTION, PRINTED_SIGMA = -2.40263e-12, 0.00005e-12
# Their ratio of observed to predicted: 0.9983 ± 0.0016 (abstract; Section 5). Verified.
PRINTED_RATIO, PRINTED_RATIO_SIGMA = 0.9983, 0.0016


def test_a_newtonian_two_body_orbit_keeps_its_period_so_tier_5_predicts_no_decay():
    """Tier 5: energy conservation fixes a, and Kepler's third law fixes P from a, so dP/dt = 0.

    The observed decay lies far outside that prediction (A0.40: 3σ either side)."""
    tier5_prediction = 0.0  # a constant semi-major axis gives a constant period, exactly
    assert abs(OBSERVED_INTRINSIC - tier5_prediction) > SIGMAS * OBSERVED_SIGMA


def test_the_hulse_taylor_period_decay_agrees_with_the_quadrupole_formula_within_3_sigma():
    """Tier 15d: the Peters-Mathews period derivative, from the masses that the measured ω̇ and γ
    give, with the period and eccentricity, agrees with the measured intrinsic decay within 3σ (A0.40, A15d.1, A15d.2)."""
    from simulation.datasets.hulse_taylor import ADVANCE, EINSTEIN_DELAY, PERIOD, ECCENTRICITY
    from physics.relativity.general.inspiral import timing_period_derivative

    prediction = timing_period_derivative(ADVANCE, EINSTEIN_DELAY, PERIOD, ECCENTRICITY)
    sigma_prediction = prediction.radius / SIGMAS
    sigma = math.hypot(sigma_prediction, OBSERVED_SIGMA)
    assert abs(prediction.value - OBSERVED_INTRINSIC) < SIGMAS * sigma


def test_the_prediction_reproduces_the_printed_value_and_its_uncertainty():
    """From ω̇, γ, P_b and e, as the paper's eq. 22 and its footnote 6 do, the prediction is the
    printed -2.40263e-12 to its last digit, and its standard uncertainty is the printed 0.00005e-12
    to within a fifth (the paper's covariances are unprinted and left out: an estimate)."""
    from simulation.datasets.hulse_taylor import ADVANCE, EINSTEIN_DELAY, PERIOD, ECCENTRICITY
    from physics.relativity.general.inspiral import timing_period_derivative

    prediction = timing_period_derivative(ADVANCE, EINSTEIN_DELAY, PERIOD, ECCENTRICITY)
    sigma_prediction = prediction.radius / SIGMAS
    assert abs(prediction.value - PRINTED_PREDICTION) < 0.000005e-12
    assert abs(sigma_prediction - PRINTED_SIGMA) < 0.2 * PRINTED_SIGMA


def test_the_observed_over_predicted_ratio_is_the_printed_0_9983():
    """The ratio of the measured intrinsic decay to the quadrupole prediction, Weisberg and
    Huang's 0.9983 ± 0.0016, within 3σ of its own range."""
    from simulation.datasets.hulse_taylor import ADVANCE, EINSTEIN_DELAY, PERIOD, ECCENTRICITY
    from physics.relativity.general.inspiral import timing_period_derivative

    prediction = timing_period_derivative(ADVANCE, EINSTEIN_DELAY, PERIOD, ECCENTRICITY)
    ratio = OBSERVED_INTRINSIC / prediction.value
    rel_observed = OBSERVED_SIGMA / OBSERVED_INTRINSIC
    rel_predicted = prediction.radius / SIGMAS / prediction.value
    sigma_ratio = abs(ratio) * math.hypot(rel_observed, rel_predicted)
    assert abs(ratio - PRINTED_RATIO) < SIGMAS * math.hypot(sigma_ratio, PRINTED_RATIO_SIGMA)
